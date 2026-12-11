import type { FormEvent } from "react";
import type { Workout } from "../lib/training";

export type Mutate = (path: string, method: string, body?: unknown) => Promise<boolean>;

export function NameForm({ name, label, disabled, save }: { name: string; label: string; disabled: boolean; save: (name: string) => Promise<boolean> }) {
  return <form className="inline-form" onSubmit={(event) => {
    event.preventDefault();
    const value = String(new FormData(event.currentTarget).get("name")).trim();
    if (value && value !== name) void save(value);
  }}>
    <label>{label}<input name="name" defaultValue={name} key={name} required disabled={disabled} /></label>
    <button disabled={disabled}>Salvar nome</button>
  </form>;
}

export function WorkoutEditor({ workout, scheduled, mutate, busy, readOnly = false }: {
  workout: Workout; scheduled: boolean; mutate: Mutate; busy: boolean; readOnly?: boolean;
}) {
  const workouts = scheduled ? "/scheduled-workouts" : "/workouts";
  const exercises = scheduled ? "/scheduled-exercises" : "/exercises";
  const sets = scheduled ? "/scheduled-sets" : "/sets";
  const disabled = busy || readOnly;

  async function addExercise(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const name = String(new FormData(form).get("name")).trim();
    if (name && await mutate(`${workouts}/${workout.id}/exercises`, "POST", { name })) form.reset();
  }

  return <div className="workout-editor">
    {!readOnly && <NameForm name={workout.name} label="Nome do treino" disabled={busy} save={(name) => mutate(`${workouts}/${workout.id}`, "PATCH", { name })} />}
    {!workout.exercises.length && <p>Sem exercícios.</p>}
    {workout.exercises.map((exercise) => <section className="exercise" key={exercise.id} aria-label={exercise.name}>
      <h5>{exercise.name}</h5>
      {!readOnly && <NameForm name={exercise.name} label="Nome do exercício" disabled={busy} save={(name) => mutate(`${exercises}/${exercise.id}`, "PATCH", { name })} />}
      {exercise.sets.map((set, index) => <form className="set-form" key={`${set.id}-${set.reps}-${set.weight_kg}`} aria-label={`Série ${index + 1} de ${exercise.name}`} onSubmit={(event) => {
        event.preventDefault();
        const values = new FormData(event.currentTarget);
        const reps = Number(values.get("reps"));
        const weight = Number(values.get("weight"));
        const changes: Record<string, number> = {};
        if (reps !== set.reps) changes.reps = reps;
        if (weight !== set.weight_kg) changes.weight_kg = weight;
        if (Object.keys(changes).length) void mutate(`${sets}/${set.id}`, "PATCH", changes);
      }}>
        <span>Série {index + 1}</span>
        <label>Reps<input type="number" name="reps" min="1" step="1" required defaultValue={set.reps} disabled={disabled} /></label>
        <label>Kg<input type="number" name="weight" min="0" step="1" required defaultValue={set.weight_kg} disabled={disabled} /></label>
        {!readOnly && <><button disabled={busy}>Salvar série</button><button type="button" disabled={busy} onClick={() => void mutate(`${sets}/${set.id}`, "DELETE")}>Remover série</button></>}
      </form>)}
      {!readOnly && <div className="editor-actions">
        <button disabled={busy} onClick={() => void mutate(`${exercises}/${exercise.id}/sets`, "POST", { reps: 10, weight_kg: 0 })}>Adicionar série</button>
        <button className="danger" disabled={busy} onClick={() => void mutate(`${exercises}/${exercise.id}`, "DELETE")}>Remover exercício</button>
      </div>}
    </section>)}
    {!readOnly && <form className="inline-form" onSubmit={addExercise}>
      <label>Novo exercício<input name="name" required disabled={busy} /></label><button disabled={busy}>Adicionar exercício</button>
    </form>}
  </div>;
}
