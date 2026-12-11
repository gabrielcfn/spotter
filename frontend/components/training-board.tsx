"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { addDays, dateKey, weekLabel } from "../lib/dates";
import { localDate, SessionExpired, training, type Program, type Week } from "../lib/training";
import { WorkoutCard } from "./workout-card";
import { WorkoutEditor, type Mutate } from "./workout-editor";
import { ProgramEditor } from "./program-editor";
import { MoveWorkout } from "./move-workout";
import { DayNote } from "./day-note";

type Props = {
  username: string;
  onLogout: () => void;
  loggingOut: boolean;
  logoutError?: string;
  onSessionExpired?: () => void;
};

export function TrainingBoard({ username, onLogout, loggingOut, logoutError, onSessionExpired }: Props) {
  const [anchor, setAnchor] = useState("");
  const [revision, setRevision] = useState(0);
  const [data, setData] = useState<{ program: Program; week: Week } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [mutationError, setMutationError] = useState("");
  const [saved, setSaved] = useState("");
  const mutationLock = useRef(false);
  const boardRef = useRef<HTMLDivElement>(null);
  const todayRef = useRef<HTMLElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    Promise.all([
      training<Program>("/program", "GET", undefined, controller.signal),
      training<Week>(`/week${anchor ? `?date=${anchor}` : ""}`, "GET", undefined, controller.signal),
    ]).then(([program, week]) => {
      if (!controller.signal.aborted) { setData({ program, week }); setLoading(false); }
    }).catch((error) => {
      if (controller.signal.aborted) return;
      if (error instanceof SessionExpired) { onSessionExpired?.(); return; }
      setError(error.message); setLoading(false);
    });
    return () => controller.abort();
  }, [anchor, revision, onSessionExpired]);

  useEffect(() => {
    if (boardRef.current && todayRef.current) {
      boardRef.current.scrollLeft = todayRef.current.offsetLeft - boardRef.current.offsetLeft;
    }
  }, [data?.week.start]);

  function navigate(value: string) {
    setLoading(true); setError(""); setAnchor(value); setRevision((value) => value + 1);
  }

  const mutate: Mutate = async (path, method, body) => {
    if (mutationLock.current) return false;
    mutationLock.current = true;
    setBusy(true); setMutationError(""); setSaved("");
    try {
      await training(path, method, body);
      setSaved("Alteração salva.");
      try {
        const [program, week] = await Promise.all([
          training<Program>("/program"),
          training<Week>(`/week${anchor ? `?date=${anchor}` : ""}`),
        ]);
        setData({ program, week });
      } catch (error) {
        if (error instanceof SessionExpired) throw error;
        setError("Alteração salva, mas não foi possível atualizar a tela. Recarregue os dados.");
      }
      return true;
    } catch (error) {
      if (error instanceof SessionExpired) onSessionExpired?.();
      else setMutationError(error instanceof Error ? error.message : "Não foi possível salvar.");
      return false;
    } finally {
      mutationLock.current = false;
      setBusy(false);
    }
  };

  return <>
    <a className="skip-link" href="#main">Pular para o conteúdo</a>
    <header className="app-header">
      <Link className="brand" href="/">spotter.</Link>
      <span className="header-label">Seu espaço de treino</span>
      <div className="header-actions"><span className="user-name">{username}</span>
        <button className="logout-button" onClick={onLogout} disabled={loggingOut}>{loggingOut ? "Saindo…" : "Sair"}</button>
      </div>
    </header>
    <main id="main">
      {logoutError && <p className="form-error" role="alert">{logoutError}</p>}
      {mutationError && <p className="form-error" role="alert">{mutationError}</p>}
      {saved && <p role="status">{saved}</p>}
      <div className="intro"><div><p className="eyebrow">UM DIA DE CADA VEZ</p>
        <h1>Sua semana, <span>seu ritmo.</span></h1>
        <p className="intro-description">Organize seus treinos e registre cada série.</p>
      </div>
        {data && <div className="program-card"><div><p className="program-label">PROGRAMA ATIVO</p><h2>{data.program.name}</h2><p>{data.program.workouts.length} treinos</p></div></div>}
      </div>
      {data && <ProgramEditor program={data.program} busy={busy || loading} mutate={mutate} />}
      <section className="calendar" aria-labelledby="calendar-heading">
        <div className="calendar-toolbar"><div className="calendar-title"><h2 id="calendar-heading">Quadro semanal</h2>
          <p aria-live="polite">{data ? weekLabel(data.week.days.map((day) => localDate(day.date))) : "Preparando sua semana…"}</p>
        </div>
          <div className="week-controls">
            <button onClick={() => navigate("")} disabled={busy || loading}>Hoje</button>
            <button aria-label="Semana anterior" disabled={busy || loading || !data} onClick={() => navigate(dateKey(addDays(localDate(data!.week.start), -7)))}>←</button>
            <button aria-label="Próxima semana" disabled={busy || loading || !data} onClick={() => navigate(dateKey(addDays(localDate(data!.week.start), 7)))}>→</button>
          </div>
        </div>
        {error && <div className="form-error" role="alert">{error} <button onClick={() => navigate(anchor)}>Tentar novamente</button></div>}
        {loading ? <p className="loading" role="status">Carregando sua semana…</p> : data && !error && <>
          <div className="calendar-info"><span>{data.week.days.reduce((count, day) => count + day.workouts.length, 0)} treinos nesta semana</span><span className="scroll-hint">Deslize para ver os dias.</span></div>
          <div className="board-scroll" role="region" aria-label="Dias da semana, rolagem horizontal" tabIndex={0} ref={boardRef}>
            <div className="week-grid">{data.week.days.map((day) => {
              const isToday = day.date === data.week.today;
              const date = localDate(day.date);
              return <section key={day.date} className={`day-column${isToday ? " is-today" : ""}`} aria-label={date.toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long" })} ref={isToday ? todayRef : undefined}
                onDragOver={(event) => { if (!busy && day.date >= data.week.today && event.dataTransfer.types.includes("application/x-spotter-workout")) { event.preventDefault(); event.dataTransfer.dropEffect = "move"; } }}
                onDrop={(event) => {
                  event.preventDefault();
                  if (busy || day.date < data.week.today) return;
                  const id = Number(event.dataTransfer.getData("application/x-spotter-workout"));
                  const source = data.week.days.flatMap((day) => day.workouts).find((workout) => workout.id === id);
                  if (source && source.date >= data.week.today && source.date !== day.date) void mutate(`/scheduled-workouts/${id}`, "PATCH", { date: day.date });
                }}>
                <div className="day-heading"><h3><span>{date.toLocaleDateString("pt-BR", { weekday: "short" })}</span><time dateTime={day.date} aria-current={isToday ? "date" : undefined}>{date.getDate()}</time></h3>{isToday && <span className="today-label">Hoje</span>}</div>
                <div className="day-content">
                  {day.date >= data.week.today && <form className="schedule-form" onSubmit={(event) => {
                    event.preventDefault();
                    const id = Number(new FormData(event.currentTarget).get("workout"));
                    if (id) void mutate("/scheduled-workouts", "POST", { workout_id: id, date: day.date });
                  }}><label>Treino para {date.toLocaleDateString("pt-BR")}<select name="workout" required disabled={busy}>
                    <option value="">Escolha um treino</option>
                    {data.program.workouts.filter((workout) => !day.workouts.some((entry) => entry.source_workout_id === workout.id)).map((workout) => <option key={workout.id} value={workout.id}>{workout.name}</option>)}
                  </select></label><button disabled={busy || !data.program.workouts.some((workout) => !day.workouts.some((entry) => entry.source_workout_id === workout.id))}>Agendar treino</button></form>}
                  {day.workouts.length ? day.workouts.map((workout, index) => <div key={workout.id} data-scheduled-id={workout.id}>
                    {day.date >= data.week.today && data.program.workouts.some((item) => item.id === workout.source_workout_id) && <div className="drag-handle" draggable={!busy} onDragStart={(event) => {
                      event.dataTransfer.setData("application/x-spotter-workout", String(workout.id));
                      event.dataTransfer.effectAllowed = "move";
                    }}>Arraste para outro dia</div>}
                    <WorkoutCard workout={workout} />
                    <details className="daily-editor"><summary>{day.date < data.week.today ? "Consultar registro" : "Editar registro do dia"}</summary>
                      <WorkoutEditor workout={workout} scheduled mutate={mutate} busy={busy} readOnly={day.date < data.week.today} />
                    </details>
                    {day.date >= data.week.today && <div className="editor-actions">
                      <button disabled={busy || index === 0} onClick={() => void mutate(`/scheduled-workouts/${workout.id}`, "PATCH", { position: index - 1 })}>Subir treino</button>
                      <button disabled={busy || index === day.workouts.length - 1} onClick={() => void mutate(`/scheduled-workouts/${workout.id}`, "PATCH", { position: index + 1 })}>Descer treino</button>
                      <button className="danger" disabled={busy} onClick={() => void mutate(`/scheduled-workouts/${workout.id}`, "DELETE")}>Remover do dia</button>
                    </div>}
                    {day.date >= data.week.today && data.program.workouts.some((item) => item.id === workout.source_workout_id) && <MoveWorkout key={`${workout.id}-${workout.date}`} workout={workout} today={data.week.today} busy={busy} mutate={mutate} />}
                  </div>) : <div className="empty-day"><p>Sem treino agendado</p></div>}
                  <DayNote note={day.note} date={day.date} today={data.week.today} busy={busy} mutate={mutate} />
                </div>
              </section>;
            })}</div>
          </div>
        </>}
      </section>
      <aside className="demo-notice"><p>Os exercícios iniciais são exemplos, não uma prescrição profissional. Seus registros são salvos neste computador.</p></aside>
    </main>
  </>;
}
