import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { DayNote } from "../components/day-note";

it("preserva original passada e salva apenas o campo posterior, inclusive vazio", () => {
  const mutate = vi.fn().mockResolvedValue(true);
  render(<DayNote date="2026-12-09" today="2026-12-10" note={{ date: "2026-12-09", original_text: "Original", later_text: "Depois" }} busy={false} mutate={mutate} />);
  fireEvent.click(screen.getByText("Anotações do dia"));
  expect(screen.getByLabelText("Anotação original (bloqueada)")).toHaveAttribute("readonly");
  fireEvent.change(screen.getByLabelText("Anotações posteriores"), { target: { value: "" } });
  fireEvent.click(screen.getByRole("button", { name: "Salvar anotação" }));
  expect(mutate).toHaveBeenCalledExactlyOnceWith("/notes/2026-12-09", "PATCH", { later_text: "" });
});
