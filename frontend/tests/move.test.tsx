import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { MoveWorkout } from "../components/move-workout";

it("move a mesma ocorrência entre semanas sem copiar e bloqueia o passado", () => {
  const mutate = vi.fn().mockResolvedValue(true);
  render(<MoveWorkout workout={{ id: 42, source_workout_id: 7, name: "A", date: "2026-12-10", position: 0, exercises: [] }} today="2026-12-10" busy={false} mutate={mutate} />);
  fireEvent.change(screen.getByLabelText("Mover para outra data"), { target: { value: "2026-12-09" } });
  expect(screen.getByRole("button", { name: "Mover treino" })).toBeDisabled();
  fireEvent.change(screen.getByLabelText("Mover para outra data"), { target: { value: "2026-12-21" } });
  fireEvent.click(screen.getByRole("button", { name: "Mover treino" }));
  expect(mutate).toHaveBeenCalledExactlyOnceWith("/scheduled-workouts/42", "PATCH", { date: "2026-12-21" });
});
