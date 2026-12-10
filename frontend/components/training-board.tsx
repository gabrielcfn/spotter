"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { addDays, dateKey, weekDays, weekLabel } from "../lib/dates";
import { demoProgram, demoSchedule } from "../lib/demo";
import { WorkoutCard } from "./workout-card";

const weekdayNames = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"];

function Arrow({ direction }: { direction: "left" | "right" }) {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path d={direction === "left" ? "m14 6-6 6 6 6" : "m10 6 6 6-6 6"} stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

type Props = {
  username: string;
  onLogout: () => void;
  loggingOut: boolean;
  logoutError?: string;
};

export function TrainingBoard({ username, onLogout, loggingOut, logoutError }: Props) {
  const [today, setToday] = useState<Date | null>(null);
  const [weekOffset, setWeekOffset] = useState(0);
  const boardRef = useRef<HTMLDivElement>(null);
  const todayRef = useRef<HTMLElement>(null);

  useEffect(() => {
    // A data local só é conhecida no navegador, não durante a exportação estática.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setToday(new Date());
  }, []);

  useEffect(() => {
    const board = boardRef.current;
    if (board && board.scrollWidth > board.clientWidth) {
      const todayColumn = todayRef.current;
      if (weekOffset === 0 && todayColumn) {
        board.scrollLeft += todayColumn.getBoundingClientRect().left - board.getBoundingClientRect().left;
      } else {
        board.scrollLeft = 0;
      }
    }
  }, [today, weekOffset]);

  const days = today ? weekDays(addDays(today, weekOffset * 7)) : [];
  const schedule = today ? demoSchedule(today) : [];
  const visibleCount = schedule.filter((entry) => days.some((day) => dateKey(day) === entry.date)).length;

  return (
    <>
      <a className="skip-link" href="#main">Pular para o conteúdo</a>
      <header className="app-header">
        <Link className="brand" href="/" aria-label="Spotter, início">
          <span className="brand-mark" aria-hidden="true">s<span>.</span></span>
          spotter<span className="brand-dot">.</span>
        </Link>
        <span className="header-label">Seu espaço de treino</span>
        <div className="header-actions">
          <span className="demo-badge"><span aria-hidden="true" />Demonstração</span>
          <span className="user-name">{username}</span>
          <button className="logout-button" onClick={onLogout} disabled={loggingOut}>{loggingOut ? "Saindo…" : "Sair"}</button>
        </div>
      </header>

      <main id="main">
        {logoutError && <p className="form-error" role="alert">{logoutError}</p>}
        <div className="intro">
          <div>
            <p className="eyebrow">UM DIA DE CADA VEZ</p>
            <h1>Sua semana, <span>seu ritmo.</span></h1>
            <p className="intro-description">Um espaço para organizar seus treinos e acompanhar cada série.</p>
          </div>
          <div className="program-card">
            <span className="program-icon" aria-hidden="true">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M7 4v16M4 8v8M17 4v16M20 8v8M7 12h10" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
              </svg>
            </span>
            <div><p className="program-label">PROGRAMA ATIVO</p><h2>{demoProgram.name}</h2><p>4 treinos · A, B, C e D</p></div>
            <span className="active-dot" aria-label="Ativo" />
          </div>
        </div>

        <section className="calendar" aria-labelledby="calendar-heading">
          <div className="calendar-toolbar">
            <div className="calendar-title">
              <h2 id="calendar-heading">Quadro semanal</h2>
              <p aria-live="polite">{today ? weekLabel(days) : "Preparando sua semana…"}</p>
            </div>
            <div className="week-controls">
              <button className="today-button" onClick={() => setWeekOffset(0)} disabled={!today || weekOffset === 0}>Hoje</button>
              <div className="arrow-buttons">
                <button aria-label="Semana anterior" onClick={() => setWeekOffset((value) => value - 1)} disabled={!today}><Arrow direction="left" /></button>
                <button aria-label="Próxima semana" onClick={() => setWeekOffset((value) => value + 1)} disabled={!today}><Arrow direction="right" /></button>
              </div>
            </div>
          </div>

          <div className="calendar-info">
            <span><span className="legend-dot" aria-hidden="true" />{visibleCount} treinos de exemplo nesta semana</span>
            <span className="scroll-hint">Em telas pequenas, deslize para ver os dias.</span>
          </div>

          {!today ? <p className="loading" role="status">Carregando as datas locais…</p> : (
            <div className="board-scroll" role="region" aria-label="Dias da semana, rolagem horizontal" tabIndex={0} ref={boardRef}>
              <div className="week-grid">
                {days.map((day, index) => {
                  const key = dateKey(day);
                  const isToday = key === dateKey(today);
                  const entries = schedule.filter((entry) => entry.date === key);
                  return (
                    <section className={`day-column${isToday ? " is-today" : ""}`} aria-label={day.toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long" })} key={key} ref={isToday ? todayRef : undefined}>
                      <div className="day-heading">
                        <h3><span>{weekdayNames[index]}</span><time dateTime={key} aria-current={isToday ? "date" : undefined}>{day.getDate()}</time></h3>
                        {isToday && <span className="today-label">Hoje</span>}
                      </div>
                      <div className="day-content">
                        {entries.length ? entries.map((entry) => <WorkoutCard workout={entry.workout} key={entry.id} />) : (
                          <div className="empty-day"><span aria-hidden="true">—</span><p>Sem treino agendado</p><small>Espaço para o seu ritmo.</small></div>
                        )}
                      </div>
                    </section>
                  );
                })}
              </div>
            </div>
          )}
        </section>

        <aside className="demo-notice">
          <span className="notice-symbol" aria-hidden="true">i</span>
          <p><strong>Conheça seu novo espaço de treino.</strong> Estes dados são demonstrativos, não uma prescrição. Edição e registro dos valores realizados chegam nas próximas etapas. Os treinos de exemplo não são salvos.</p>
        </aside>
        <footer><span>Spotter</span><p>Consistência se constrói um treino de cada vez.</p><span>Feito para o seu ritmo.</span></footer>
      </main>
    </>
  );
}
