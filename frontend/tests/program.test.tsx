import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { ProgramEditor } from "../components/program-editor";

const workout = { id: 7, name: "A", position: 0, exercises: [] };

it("cancelar exclusão não envia alterações; confirmar usa confirmação explícita", async () => {
  const mutate = vi.fn().mockResolvedValue(true);
  render(<ProgramEditor program={{ id: 1, name: "Inicial", next_workout_name: "B", workouts: [workout] }} busy={false} mutate={mutate} />);
  fireEvent.click(screen.getByText("Editar programa e sugestões"));
  fireEvent.click(screen.getByText("Treino A — sugestões"));
  fireEvent.click(screen.getByRole("button", { name: "Excluir treino do programa" }));
  fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
  expect(mutate).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole("button", { name: "Excluir treino do programa" }));
  fireEvent.click(screen.getByRole("button", { name: "Confirmar exclusão" }));
  await waitFor(() => expect(mutate).toHaveBeenCalledWith("/workouts/7?confirm=true", "DELETE"));
});

it("bloqueia criação no limite de 26", () => {
  render(<ProgramEditor program={{ id: 1, name: "Inicial", next_workout_name: null, workouts: Array.from({ length: 26 }, (_, id) => ({ ...workout, id })) }} busy={false} mutate={vi.fn()} />);
  fireEvent.click(screen.getByText("Editar programa e sugestões"));
  expect(screen.getByRole("button", { name: "Criar treino" })).toBeDisabled();
});
