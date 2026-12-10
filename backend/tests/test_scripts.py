import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.skipif(sys.platform == "win32", reason="Scripts POSIX")
@pytest.mark.parametrize("script", ["start.sh", "stop.sh"])
@pytest.mark.parametrize("exit_code", [0, 1])
def test_shell_scripts(tmp_path, script, exit_code):
    # Copiar para um caminho com espaços também verifica as aspas dos scripts.
    project = tmp_path / "project with spaces"
    scripts = project / "scripts"
    scripts.mkdir(parents=True)
    target = scripts / script
    target.write_text((ROOT / "scripts" / script).read_text())
    docker = tmp_path / "docker"
    docker.write_text(
        f"#!{sys.executable}\n"
        "import json, os, pathlib, sys\n"
        "pathlib.Path(os.environ['DOCKER_LOG']).write_text(json.dumps(sys.argv[1:]))\n"
        "sys.exit(int(os.environ['DOCKER_EXIT']))\n"
    )
    docker.chmod(0o755)
    log = tmp_path / "docker.json"
    env = {
        **os.environ,
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "DOCKER_LOG": str(log),
        "DOCKER_EXIT": str(exit_code),
    }

    result = subprocess.run(
        ["sh", str(target)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == exit_code
    args = json.loads(log.read_text())
    assert args[:5] == [
        "compose",
        "--project-directory",
        str(project),
        "-f",
        str(project / "compose.yaml"),
    ]
    if script == "start.sh":
        assert args[5:] == ["up", "--build", "--detach", "--wait"]
    else:
        assert args[5:] == ["down"]
    if exit_code:
        assert result.stdout == ""
    else:
        assert result.stdout


@pytest.mark.parametrize("script", ["start.ps1", "stop.ps1"])
@pytest.mark.parametrize("exit_code", [0, 1])
def test_powershell_scripts(tmp_path, script, exit_code):
    powershell = shutil.which("pwsh") or shutil.which("powershell.exe")
    if not powershell:
        pytest.skip("PowerShell indisponível")

    project = tmp_path / "project with spaces"
    scripts = project / "scripts"
    scripts.mkdir(parents=True)
    target = scripts / script
    target.write_text((ROOT / "scripts" / script).read_text())
    path = str(target)
    root = str(project)
    if sys.platform != "win32" and powershell.endswith(".exe"):
        path = subprocess.check_output(["wslpath", "-w", path], text=True).strip()
        root = subprocess.check_output(["wslpath", "-w", root], text=True).strip()
    command = (
        "function global:docker { "
        "ConvertTo-Json -InputObject @($args) -Compress; "
        f"$global:LASTEXITCODE = {exit_code}"
        " }; "
        f"& '{path.replace(chr(39), chr(39) * 2)}'"
    )

    result = subprocess.run(
        [
            powershell,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            command,
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == exit_code, result.stderr
    lines = result.stdout.strip().splitlines()
    args = json.loads(lines[0])
    assert args[:5] == [
        "compose",
        "--project-directory",
        root,
        "-f",
        root + "/compose.yaml",
    ]
    if script == "start.ps1":
        assert args[5:] == ["up", "--build", "--detach", "--wait"]
    else:
        assert args[5:] == ["down"]
    assert len(lines) == (1 if exit_code else 2)
