export type SessionUser = { id: number; username: string };

export async function fetchSession(signal?: AbortSignal): Promise<SessionUser | null> {
  const response = await fetch("/api/session", {
    credentials: "same-origin",
    cache: "no-store",
    signal,
  });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error("Não foi possível verificar sua sessão.");
  return response.json();
}

export async function signIn(username: string, password: string): Promise<SessionUser> {
  const response = await fetch("/api/login", {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (response.status === 401) throw new Error("Usuário ou senha inválidos.");
  if (!response.ok) throw new Error("Não foi possível entrar. Tente novamente.");
  return response.json();
}

export async function signOut(): Promise<void> {
  const response = await fetch("/api/logout", {
    method: "POST",
    credentials: "same-origin",
  });
  if (!response.ok) throw new Error("Não foi possível sair. Tente novamente.");
}
