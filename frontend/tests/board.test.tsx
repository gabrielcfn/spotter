import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { TrainingBoard } from "../components/training-board";

export const program = { id: 1, name: "Programa inicial", workouts: [], next_workout_name: "A" };
export const week = {
  start: "2026-12-07", end: "2026-12-13", today: "2026-12-10",
  days: Array.from({ length: 7 }, (_, index) => ({
    date: `2026-12-${String(7 + index).padStart(2, "0")}`, workouts: [],
    note: { date: `2026-12-${String(7 + index).padStart(2, "0")}`, original_text: "", later_text: "" },
  })),
};
afterEach(() => vi.unstubAllGlobals());

it("carrega dados persistentes com fuso, semana vazia e navegação", async () => {
  const fetch = vi.fn().mockImplementation((url: string) => Promise.resolve(Response.json(url === "/api/program" ? program : week)));
  vi.stubGlobal("fetch", fetch);
  render(<TrainingBoard username="user" onLogout={vi.fn()} loggingOut={false} />);
  expect(screen.getByRole("status")).toHaveTextContent("Carregando");
  expect(await screen.findByRole("heading", { name: "Programa inicial" })).toBeInTheDocument();
  expect(screen.getAllByText("Sem treino agendado")).toHaveLength(7);
  expect(fetch).toHaveBeenCalledWith("/api/week", expect.objectContaining({ headers: { "X-Timezone": expect.any(String) } }));
  fireEvent.click(screen.getByRole("button", { name: "Próxima semana" }));
  await waitFor(() => expect(fetch).toHaveBeenCalledWith("/api/week?date=2026-12-14", expect.anything()));
});

it("permite repetir falhas e encerra a visualização na expiração da sessão", async () => {
  const expired = vi.fn();
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("Sem conexão")));
  render(<TrainingBoard username="user" onLogout={vi.fn()} loggingOut={false} onSessionExpired={expired} />);
  expect(await screen.findByRole("alert")).toHaveTextContent("Sem conexão");
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json({}, { status: 401 })));
  fireEvent.click(screen.getByRole("button", { name: "Tentar novamente" }));
  await waitFor(() => expect(expired).toHaveBeenCalled());
});
