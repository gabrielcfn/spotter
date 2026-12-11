"use client";

import { useCallback, useEffect, useState } from "react";
import { fetchSession, signOut, type SessionUser } from "../lib/auth";
import { LoginForm } from "./login-form";
import { TrainingBoard } from "./training-board";

type View = "loading" | "anonymous" | "authenticated" | "error";

export function AuthGate() {
  const [view, setView] = useState<View>("loading");
  const [user, setUser] = useState<SessionUser | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [loggingOut, setLoggingOut] = useState(false);
  const [logoutError, setLogoutError] = useState("");
  const sessionExpired = useCallback(() => {
    setUser(null);
    setView("anonymous");
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    fetchSession(controller.signal).then((user) => {
      if (controller.signal.aborted) return;
      setUser(user);
      setView(user ? "authenticated" : "anonymous");
    }).catch(() => {
      if (!controller.signal.aborted) setView("error");
    });
    return () => controller.abort();
  }, [attempt]);

  async function logout() {
    setLoggingOut(true);
    setLogoutError("");
    try {
      await signOut();
      setUser(null);
      setView("anonymous");
    } catch {
      setLogoutError("Não foi possível sair. Tente novamente.");
    } finally {
      setLoggingOut(false);
    }
  }

  if (view === "loading") {
    return <main className="session-state"><p role="status">Verificando sua sessão…</p></main>;
  }
  if (view === "error") {
    return (
      <main className="session-state">
        <h1>Não foi possível conectar.</h1>
        <p role="alert">Não foi possível verificar sua sessão. Confira se o servidor está disponível.</p>
        <button className="primary-button" onClick={() => { setView("loading"); setAttempt((value) => value + 1); }}>Tentar novamente</button>
      </main>
    );
  }
  if (view === "anonymous") {
    return <LoginForm onSuccess={(user) => { setUser(user); setView("authenticated"); }} />;
  }
  return user && <TrainingBoard username={user.username} onLogout={logout} loggingOut={loggingOut} logoutError={logoutError} onSessionExpired={sessionExpired} />;
}
