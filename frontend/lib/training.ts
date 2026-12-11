export type ExerciseSet = { id: number; position: number; reps: number; weight_kg: number };
export type Exercise = { id: number; name: string; position: number; sets: ExerciseSet[] };
export type Workout = { id: number; name: string; position: number; exercises: Exercise[] };
export type ScheduledWorkout = Workout & { date: string; source_workout_id: number };
export type Program = { id: number; name: string; workouts: Workout[]; next_workout_name: string | null };
export type DailyNote = { date: string; original_text: string; later_text: string };
export type CalendarDay = { date: string; workouts: ScheduledWorkout[]; note: DailyNote };
export type Week = { start: string; end: string; today: string; days: CalendarDay[] };

export class SessionExpired extends Error {}

export async function training<T>(path: string, method = "GET", body?: unknown, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    credentials: "same-origin",
    cache: "no-store",
    signal,
    headers: {
      "X-Timezone": Intl.DateTimeFormat().resolvedOptions().timeZone,
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
  if (response.status === 401) throw new SessionExpired("Sua sessão expirou.");
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(typeof error?.detail === "string" ? error.detail : "Não foi possível concluir. Confira os dados e tente novamente.");
  }
  return response.status === 204 ? undefined as T : response.json();
}

export function localDate(value: string): Date {
  const [year, month, day] = value.split("-").map(Number);
  return new Date(year, month - 1, day, 12);
}
