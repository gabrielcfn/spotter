import { fireEvent, render, screen, within } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { WorkoutEditor } from "../components/workout-editor";

const workout = { id: 42, name: "A", position: 0, exercises: [{ id: 51, name: "Supino", position: 0, sets: [{ id: 63, position: 0, reps: 10, weight_kg: 20 }] }] };

it("usa identidade da ocorrência e envia apenas o campo realmente alterado", () => {
  const mutate = vi.fn().mockResolvedValue(true);
  render(<WorkoutEditor workout={workout} scheduled mutate={mutate} busy={false} />);
  const form = screen.getByRole("form", { name: "Série 1 de Supino" });
  fireEvent.change(within(form).getByLabelText("Kg"), { target: { value: "0" } });
  fireEvent.submit(form);
  expect(mutate).toHaveBeenCalledWith("/scheduled-sets/63", "PATCH", { weight_kg: 0 });
  fireEvent.click(screen.getByRole("button", { name: "Adicionar série" }));
  expect(mutate).toHaveBeenCalledWith("/scheduled-exercises/51/sets", "POST", { reps: 10, weight_kg: 0 });
});

it("não oferece mutações em registros passados", () => {
  render(<WorkoutEditor workout={workout} scheduled mutate={vi.fn()} busy={false} readOnly />);
  expect(screen.queryByRole("button")).not.toBeInTheDocument();
  expect(screen.getByLabelText("Kg")).toBeDisabled();
});
