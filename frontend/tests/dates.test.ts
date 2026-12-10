import { describe, expect, it } from "vitest";
import { addDays, dateKey, weekDays, weekLabel } from "../lib/dates";
import { demoProgram, demoSchedule } from "../lib/demo";

describe("datas locais e semana", () => {
  it("começa na segunda-feira, inclusive quando a referência é domingo", () => {
    const days = weekDays(new Date(2026, 11, 13, 23));
    expect(days.map(dateKey)).toEqual([
      "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10",
      "2026-12-11", "2026-12-12", "2026-12-13",
    ]);
    expect(days[0].getDay()).toBe(1);
  });

  it("atravessa mês e ano sem converter para UTC", () => {
    expect(dateKey(addDays(new Date(2026, 11, 31, 23), 1))).toBe("2027-01-01");
    const days = weekDays(new Date(2027, 0, 1));
    expect(dateKey(days[0])).toBe("2026-12-28");
    expect(weekLabel(days)).toContain("2027");
  });

  it("não altera a data recebida", () => {
    const date = new Date(2026, 11, 10, 23);
    const original = date.getTime();
    weekDays(date);
    addDays(date, 1);
    expect(date.getTime()).toBe(original);
  });

  it("mantém os dias locais ao atravessar uma mudança de horário de verão", () => {
    const date = new Date(2027, 2, 13, 12);
    expect(dateKey(addDays(date, 1))).toBe("2027-03-14");
    expect(dateKey(addDays(date, 2))).toBe("2027-03-15");
    expect(addDays(date, 1).getHours()).toBe(12);
  });
});

describe("programa e agendamentos demonstrativos", () => {
  it("tem A–D ativos e séries com kg inteiros incluindo zero", () => {
    expect(demoProgram.isActive).toBe(true);
    expect(demoProgram.workouts.map((workout) => workout.name)).toEqual(["A", "B", "C", "D"]);
    const sets = demoProgram.workouts.flatMap((workout) => workout.exercises.flatMap((exercise) => exercise.sets));
    expect(sets.every((set) => Number.isInteger(set.reps) && set.reps > 0 && Number.isInteger(set.weightKg) && set.weightKg >= 0)).toBe(true);
    expect(sets.some((set) => set.weightKg === 0)).toBe(true);
  });

  it.each([7, 8, 9, 10, 11, 12, 13])("agenda quatro treinos de hoje em diante na mesma semana: dia %i", (day) => {
    const today = new Date(2026, 11, day);
    const schedule = demoSchedule(today);
    expect(schedule).toHaveLength(4);
    expect(new Set(schedule.map((entry) => `${entry.date}:${entry.sourceWorkoutId}`)).size).toBe(4);
    expect(schedule.every((entry) => entry.date >= dateKey(today) && entry.date <= "2026-12-13")).toBe(true);
    expect(schedule.every((entry) => entry.userId === 1)).toBe(true);
  });

  it("mantém os valores das ocorrências separados do modelo", () => {
    const schedule = demoSchedule(new Date(2026, 11, 10));
    schedule[0].workout.exercises[0].sets[0].weightKg = 99;
    expect(demoProgram.workouts[0].exercises[0].sets[0].weightKg).toBe(20);
  });
});
