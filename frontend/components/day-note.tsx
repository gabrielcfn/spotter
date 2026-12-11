import type { DailyNote } from "../lib/training";
import type { Mutate } from "./workout-editor";

export function DayNote({ note, date, today, busy, mutate }: { note: DailyNote; date: string; today: string; busy: boolean; mutate: Mutate }) {
  const past = date < today;
  const field = past ? "later_text" : "original_text";
  return <details className="day-note">
    <summary>Anotações do dia</summary>
    {past && <label className="locked-note">Anotação original (bloqueada)<textarea readOnly value={note.original_text} /></label>}
    <form className="note-form" onSubmit={(event) => {
      event.preventDefault();
      const text = String(new FormData(event.currentTarget).get("text"));
      if (text !== note[field]) void mutate(`/notes/${date}`, "PATCH", { [field]: text });
    }}>
      <label>{past ? "Anotações posteriores" : "Anotação diária"}<textarea name="text" defaultValue={note[field]} key={`${date}-${field}-${note[field]}`} disabled={busy} /></label>
      <button disabled={busy}>Salvar anotação</button>
    </form>
  </details>;
}
