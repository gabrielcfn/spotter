import { dateKey, weekDays } from "./dates";

export type ExerciseSet = {
  id: number;
  position: number;
  reps: number;
  weightKg: number;
};

export type Exercise = {
  id: number;
  name: string;
  sets: ExerciseSet[];
};

export type Workout = {
  id: number;
  name: string;
  focus: string;
  exercises: Exercise[];
};

export type ScheduledWorkout = {
  id: number;
  userId: number;
  sourceWorkoutId: number;
  date: string;
  position: number;
  workout: Workout;
};

function exercise(id: number, name: string, reps: number, weightKg: number): Exercise {
  return {
    id,
    name,
    sets: Array.from({ length: 3 }, (_, position) => ({
      id: id * 10 + position,
      position,
      reps,
      weightKg,
    })),
  };
}

export const demoProgram = {
  id: 1,
  userId: 1,
  name: "Programa inicial",
  isActive: true,
  workouts: [
    {
      id: 1,
      name: "A",
      focus: "Peito e tríceps",
      exercises: [
        exercise(1, "Supino reto", 10, 20),
        exercise(2, "Crucifixo com halteres", 12, 8),
        exercise(3, "Tríceps na polia", 12, 15),
      ],
    },
    {
      id: 2,
      name: "B",
      focus: "Costas e bíceps",
      exercises: [
        exercise(4, "Puxada frontal", 10, 25),
        exercise(5, "Remada baixa", 12, 20),
        exercise(6, "Rosca direta", 12, 10),
      ],
    },
    {
      id: 3,
      name: "C",
      focus: "Pernas",
      exercises: [
        exercise(7, "Agachamento livre", 10, 20),
        exercise(8, "Leg press", 12, 40),
        exercise(9, "Mesa flexora", 12, 15),
      ],
    },
    {
      id: 4,
      name: "D",
      focus: "Ombros e abdômen",
      exercises: [
        exercise(10, "Desenvolvimento", 10, 8),
        exercise(11, "Elevação lateral", 12, 4),
        exercise(12, "Abdominal no solo", 15, 0),
      ],
    },
  ] satisfies Workout[],
};

export function demoSchedule(today: Date): ScheduledWorkout[] {
  const days = weekDays(today);
  const todayIndex = (today.getDay() + 6) % 7;
  // Somente hoje/futuro da semana atual. No fim da semana há vários treinos no dia.
  return demoProgram.workouts.map((workout, index) => ({
    id: index + 1,
    userId: demoProgram.userId,
    sourceWorkoutId: workout.id,
    date: dateKey(days[Math.min(todayIndex + index, 6)]),
    position: index,
    workout: structuredClone(workout),
  }));
}
