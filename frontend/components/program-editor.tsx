import { useState } from "react";
import type { Program } from "../lib/training";
import { NameForm, WorkoutEditor, type Mutate } from "./workout-editor";

export function ProgramEditor({ program, busy, mutate }: { program: Program; busy: boolean; mutate: Mutate }) {
  const [deleting, setDeleting] = useState<number | null>(null);
  return <details className="program-editor">
    <summary>Editar programa e sugestões</summary>
    <p>Alterações dos treinos afetam somente amanhã em diante. Hoje e histórico são preservados. Nos campos alterados, a última edição prevalece; remover exercícios ou séries também os remove dos registros futuros personalizados.</p>
    <NameForm label="Nome do programa" name={program.name} disabled={busy} save={(name) => mutate("/program", "PATCH", { name })} />
    <button disabled={busy || program.workouts.length >= 26} onClick={() => void mutate("/workouts", "POST", {})}>Criar treino{program.next_workout_name ? ` ${program.next_workout_name}` : ""}</button>
    <p>{program.workouts.length}/26 treinos</p>
    {program.workouts.map((workout) => <details key={workout.id}>
      <summary>Treino {workout.name} — sugestões</summary>
      <WorkoutEditor workout={workout} scheduled={false} mutate={mutate} busy={busy} />
      {deleting === workout.id ? <div role="group" aria-label="Confirmar exclusão">
        <p>Excluir treino {workout.name} e seus agendamentos a partir de amanhã? Hoje e histórico serão preservados.</p>
        <button className="danger" disabled={busy} onClick={async () => {
          if (await mutate(`/workouts/${workout.id}?confirm=true`, "DELETE")) setDeleting(null);
        }}>Confirmar exclusão</button>
        <button disabled={busy} onClick={() => setDeleting(null)}>Cancelar</button>
      </div> : <button className="danger" disabled={busy} onClick={() => setDeleting(workout.id)}>Excluir treino do programa</button>}
    </details>)}
  </details>;
}
