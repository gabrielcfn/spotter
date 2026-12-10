# Scripts

- `start.sh` e `stop.sh`: Linux/macOS, shell POSIX.
- `start.ps1` e `stop.ps1`: Windows, PowerShell.
- Resolver caminhos a partir do próprio script, independentemente do diretório atual.
- Início: Docker Compose com build, execução em segundo plano e espera pelo healthcheck.
- Parada: `docker compose down`, nunca `down --volumes`; preservar o volume de dados.
- Propagar falhas do Docker e só anunciar sucesso quando o comando terminar com sucesso.
- Os scripts usam a mesma configuração `compose.yaml` da raiz; não abrir acesso pela rede local nesta etapa.
