import { act, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { TrainingBoard } from "../components/training-board";
import { WorkoutCard } from "../components/workout-card";
import { demoProgram } from "../lib/demo";

function Board() {
  return <TrainingBoard username="user" onLogout={vi.fn()} loggingOut={false} />;
}

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date(2026, 11, 10, 10));
});
afterEach(() => vi.useRealTimers());

describe("página demonstrativa", () => {
  it("mostra programa ativo, sete dias locais, hoje e quatro treinos", () => {
    render(<Board />);
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Sua semana, seu ritmo.");
    expect(screen.getByRole("heading", { name: "Programa inicial" })).toBeInTheDocument();
    const days = screen.getByRole("region", { name: /Dias da semana/ }).querySelectorAll(".day-column");
    expect(days).toHaveLength(7);
    expect(days[0]).toHaveAccessibleName("segunda-feira, 7 de dezembro");
    expect(days[3].querySelector("time")).toHaveAttribute("aria-current", "date");
    expect(screen.getAllByRole("article")).toHaveLength(4);
    expect(screen.getByText(/treinos de exemplo não são salvos/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /adicionar|editar|entrar/i })).not.toBeInTheDocument();
  });

  it("navega entre semanas e volta para hoje sem mover os dados de exemplo", () => {
    render(<Board />);
    fireEvent.click(screen.getByRole("button", { name: "Próxima semana" }));
    expect(screen.queryAllByRole("article")).toHaveLength(0);
    expect(screen.getAllByText("Sem treino agendado")).toHaveLength(7);
    expect(screen.getByText("0 treinos de exemplo nesta semana")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Semana anterior" }));
    expect(screen.getAllByRole("article")).toHaveLength(4);
    fireEvent.click(screen.getByRole("button", { name: "Semana anterior" }));
    expect(screen.queryAllByRole("article")).toHaveLength(0);
    fireEvent.click(screen.getByRole("button", { name: "Hoje" }));
    expect(screen.getAllByRole("article")).toHaveLength(4);
    expect(screen.getByRole("button", { name: "Hoje" })).toBeDisabled();
  });

  it("suporta vários treinos distintos no domingo", () => {
    vi.setSystemTime(new Date(2026, 11, 13, 10));
    act(() => { render(<Board />); });
    const sunday = screen.getByRole("region", { name: /domingo, 13 de dezembro/ });
    expect(within(sunday).getAllByRole("article")).toHaveLength(4);
  });
});

it("exibe exercícios e tabelas por série ao expandir um treino", () => {
  render(<WorkoutCard workout={demoProgram.workouts[0]} />);
  const summary = screen.getByText("Ver exercícios");
  const details = summary.closest("details")!;
  expect(details).not.toHaveAttribute("open");
  // JSDOM não implementa o toggle nativo de <details>; simular o estado aberto.
  details.open = true;
  expect(screen.getByRole("heading", { name: "Supino reto" })).toBeVisible();
  const table = screen.getByRole("table", { name: "Séries de Supino reto" });
  expect(within(table).getAllByRole("row")).toHaveLength(4);
  expect(within(table).getAllByRole("columnheader").map((cell) => cell.textContent)).toEqual(["Série", "Reps", "Kg"]);
  expect(within(table).getAllByRole("cell").map((cell) => cell.textContent)).toEqual(["10", "20", "10", "20", "10", "20"]);
});
