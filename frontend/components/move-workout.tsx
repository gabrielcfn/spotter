import { useState } from "react";
import type { ScheduledWorkout } from "../lib/training";
import type { Mutate } from "./workout-editor";

export function MoveWorkout({ workout, today, busy, mutate }: { workout: ScheduledWorkout; today: string; busy: boolean; mutate: Mutate }) {
  const [destination, setDestination] = useState(workout.date);
  return <form className="move-form" onSubmit={(event) => {
    event.preventDefault();
    if (destination >= today && destination !== workout.date) void mutate(`/scheduled-workouts/${workout.id}`, "PATCH", { date: destination });
  }}>
    <label>Mover para outra data<input type="date" min={today} value={destination} required disabled={busy} onChange={(event) => setDestination(event.target.value)} /></label>
    <button disabled={busy || destination === workout.date || destination < today}>Mover treino</button>
  </form>;
}
