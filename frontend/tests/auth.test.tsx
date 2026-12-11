import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import Home from "../app/page";

// Estes testes isolam autenticação; integração do quadro é coberta separadamente.
vi.mock("../components/training-board", () => ({
  TrainingBoard: ({ onLogout, loggingOut, logoutError }: { onLogout: () => void; loggingOut: boolean; logoutError?: string }) => <main>
    <h2>Quadro semanal</h2>
    <button disabled={loggingOut} onClick={onLogout}>Sair</button>
    {logoutError && <p role="alert">{logoutError}</p>}
  </main>,
}));

const user = { id: 1, username: "user" };

function response(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function fillLogin(password = "password") {
  fireEvent.change(screen.getByLabelText("Usuário"), { target: { value: "user" } });
  fireEvent.change(screen.getByLabelText("Senha"), { target: { value: password } });
  fireEvent.click(screen.getByRole("button", { name: "Entrar" }));
}

afterEach(() => vi.unstubAllGlobals());

describe("sessão e login", () => {
  it("não exibe o quadro enquanto consulta a sessão", () => {
    vi.stubGlobal("fetch", vi.fn().mockReturnValue(new Promise(() => {})));
    render(<Home />);
    expect(screen.getByRole("status")).toHaveTextContent("Verificando sua sessão");
    expect(screen.queryByRole("heading", { name: "Quadro semanal" })).not.toBeInTheDocument();
  });

  it("exibe login sem sessão e não exibe o quadro", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response({}, 401)));
    render(<Home />);
    expect(await screen.findByRole("heading", { name: "Bem-vindo ao Spotter" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Quadro semanal" })).not.toBeInTheDocument();
  });

  it("restaura uma sessão válida ao carregar", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response(user)));
    render(<Home />);
    expect(await screen.findByRole("heading", { name: "Quadro semanal" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Sair" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Entrar" })).not.toBeInTheDocument();
  });

  it("permite repetir uma verificação que falhou", async () => {
    vi.stubGlobal("fetch", vi.fn()
      .mockRejectedValueOnce(new TypeError("Network error"))
      .mockResolvedValueOnce(response({}, 401)));
    render(<Home />);
    expect(await screen.findByRole("alert")).toHaveTextContent("Não foi possível verificar");
    fireEvent.click(screen.getByRole("button", { name: "Tentar novamente" }));
    expect(await screen.findByLabelText("Usuário")).toBeInTheDocument();
  });

  it("mostra erro de credenciais sem liberar o quadro", async () => {
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(response({}, 401))
      .mockResolvedValueOnce(response({}, 401)));
    render(<Home />);
    await screen.findByLabelText("Usuário");
    fillLogin("wrong");
    expect(await screen.findByRole("alert")).toHaveTextContent("Usuário ou senha inválidos.");
    expect(screen.getByLabelText("Senha")).toHaveValue("");
    expect(screen.queryByRole("heading", { name: "Quadro semanal" })).not.toBeInTheDocument();
  });

  it("entra e sai usando cookies do navegador, sem localStorage", async () => {
    const fetch = vi.fn()
      .mockResolvedValueOnce(response({}, 401))
      .mockResolvedValueOnce(response(user))
      .mockResolvedValueOnce(response({ status: "ok" }));
    vi.stubGlobal("fetch", fetch);
    render(<Home />);
    await screen.findByLabelText("Usuário");
    fillLogin();
    expect(await screen.findByRole("heading", { name: "Quadro semanal" })).toBeInTheDocument();
    expect(fetch).toHaveBeenNthCalledWith(2, "/api/login", expect.objectContaining({
      credentials: "same-origin",
      method: "POST",
      body: JSON.stringify({ username: "user", password: "password" }),
    }));
    fireEvent.click(screen.getByRole("button", { name: "Sair" }));
    expect(await screen.findByLabelText("Usuário")).toBeInTheDocument();
    expect(fetch).toHaveBeenNthCalledWith(3, "/api/logout", expect.objectContaining({ method: "POST" }));
    expect(localStorage.length).toBe(0);
  });

  it("não anuncia saída quando o servidor rejeita o logout", async () => {
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(response(user))
      .mockResolvedValueOnce(response({}, 500))
      .mockResolvedValueOnce(response({ status: "ok" })));
    render(<Home />);
    fireEvent.click(await screen.findByRole("button", { name: "Sair" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Não foi possível sair");
    expect(screen.getByRole("heading", { name: "Quadro semanal" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Sair" }));
    expect(await screen.findByLabelText("Usuário")).toBeInTheDocument();
  });

  it("bloqueia envios durante o login", async () => {
    let resolveLogin!: (value: Response) => void;
    const pending = new Promise<Response>((resolve) => { resolveLogin = resolve; });
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(response({}, 401))
      .mockReturnValueOnce(pending));
    render(<Home />);
    await screen.findByLabelText("Usuário");
    fillLogin();
    expect(screen.getByRole("button", { name: "Entrando…" })).toBeDisabled();
    expect(screen.getByLabelText("Senha")).toBeDisabled();
    await act(async () => { resolveLogin(response(user)); });
    expect(screen.getByRole("heading", { name: "Quadro semanal" })).toBeInTheDocument();
  });
});
