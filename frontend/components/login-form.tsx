"use client";

import { type FormEvent, useState } from "react";
import { signIn, type SessionUser } from "../lib/auth";

export function LoginForm({ onSuccess }: { onSuccess: (user: SessionUser) => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPending(true);
    setError("");
    try {
      onSuccess(await signIn(username, password));
    } catch (error) {
      setError(error instanceof Error && error.message === "Usuário ou senha inválidos."
        ? error.message : "Não foi possível entrar. Tente novamente.");
      setPassword("");
    } finally {
      setPending(false);
    }
  }

  return (
    <main className="login-main">
      <div className="login-intro">
        <div className="brand" aria-label="Spotter"><span className="brand-mark" aria-hidden="true">s<span>.</span></span>spotter<span className="brand-dot">.</span></div>
        <p className="eyebrow">UM DIA DE CADA VEZ</p>
        <h1>Seu próximo treino <span>começa aqui.</span></h1>
        <p className="intro-description">Organize sua semana e encontre seu ritmo. Entre para conhecer seu espaço de treino.</p>
      </div>
      <section className="login-card" aria-labelledby="login-heading">
        <h2 id="login-heading">Bem-vindo ao Spotter</h2>
        <p>Entre com o acesso de demonstração.</p>
        <form onSubmit={submit}>
          <label htmlFor="username">Usuário</label>
          <input id="username" name="username" autoComplete="username" value={username} onChange={(event) => setUsername(event.target.value)} required maxLength={64} disabled={pending} />
          <label htmlFor="password">Senha</label>
          <input id="password" name="password" type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required maxLength={256} disabled={pending} aria-describedby={error ? "login-error" : undefined} />
          {error && <p id="login-error" className="form-error" role="alert">{error}</p>}
          <button className="primary-button" type="submit" disabled={pending}>{pending ? "Entrando…" : "Entrar"}</button>
        </form>
        <div className="login-demo"><strong>Acesso local de demonstração</strong><p>Usuário: <code>user</code> · Senha: <code>password</code></p><small>Os treinos ainda são exemplos. Não use estas credenciais para expor o serviço à internet.</small></div>
      </section>
    </main>
  );
}
