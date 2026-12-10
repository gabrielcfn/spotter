export function dateKey(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export function addDays(date: Date, days: number): Date {
  // Meio-dia local evita depender de UTC ou de dias com duração fixa durante DST.
  return new Date(date.getFullYear(), date.getMonth(), date.getDate() + days, 12);
}

export function weekDays(date: Date): Date[] {
  const monday = addDays(date, -((date.getDay() + 6) % 7));
  return Array.from({ length: 7 }, (_, index) => addDays(monday, index));
}

export function weekLabel(days: Date[]): string {
  const format = new Intl.DateTimeFormat("pt-BR", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
  return `${format.format(days[0])} — ${format.format(days[6])}`;
}
