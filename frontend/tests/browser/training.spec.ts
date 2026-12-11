import { expect, test } from "@playwright/test";

// Criação/edição de sugestões e notas só em uma base explicitamente isolada.
test.skip(process.env.SPOTTER_TEST_ISOLATED !== "1", "Requer base de teste isolada; nunca modificar dados reais.");
test.describe.configure({ mode: "serial" });

test("fluxo completo de agendamento, edição, propagação, movimento, notas e exclusão", async ({ page }) => {
  const headers = { "X-Timezone": "America/Sao_Paulo" };
  await page.request.post("/api/login", { data: { username: "user", password: "password" } });
  const week = await (await page.request.get("/api/week", { headers })).json();
  const today = week.today as string;
  function plus(days: number) {
    const date = new Date(`${today}T12:00:00`);
    date.setDate(date.getDate() + days);
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
  }
  const name = `Teste ${test.info().project.name}`;
  let id: number | undefined;
  const occurrences: number[] = [];
  try {
    await page.goto("/");
    await expect(page.locator(".day-column")).toHaveCount(7);
    await page.getByText("Editar programa e sugestões", { exact: true }).click();
    const program = page.locator(".program-editor");
    const creation = page.waitForResponse((r) => r.url().endsWith("/api/workouts") && r.request().method() === "POST");
    await program.getByRole("button", { name: /^Criar treino/ }).click();
    const created = await (await creation).json();
    id = created.id;
    await program.getByText(`Treino ${created.name} — sugestões`, { exact: true }).click();
    const template = program.locator("details").last();
    await template.getByLabel("Nome do treino", { exact: true }).fill(name);
    await template.getByRole("button", { name: "Salvar nome", exact: true }).click();
    await expect(program.getByText(`Treino ${name} — sugestões`, { exact: true })).toBeVisible();
    await template.getByLabel("Novo exercício").fill("Exercício teste");
    await template.getByRole("button", { name: "Adicionar exercício" }).click();
    await expect(template.getByRole("heading", { name: "Exercício teste" })).toBeVisible();
    await template.getByRole("button", { name: "Adicionar série" }).click();
    await expect(template.getByRole("form", { name: "Série 1 de Exercício teste" })).toBeVisible();
    const day = page.locator(".day-column").filter({ has: page.locator(`time[datetime="${today}"]`) });
    await day.locator("select").selectOption(String(id));
    const scheduled = page.waitForResponse((r) => r.url().endsWith("/api/scheduled-workouts") && r.request().method() === "POST");
    await day.getByRole("button", { name: "Agendar treino" }).click();
    occurrences.push((await (await scheduled).json()).id);
    const card = day.locator(".day-content > div").filter({ has: page.getByRole("article", { name: `Treino ${name}`, exact: true }) });
    await card.getByText("Editar registro do dia", { exact: true }).click();
    const series = card.getByRole("form", { name: "Série 1 de Exercício teste" });
    await series.getByLabel("Kg", { exact: true }).fill("25");
    await series.getByRole("button", { name: "Salvar série", exact: true }).click();
    await expect(series.getByRole("button", { name: "Salvar série", exact: true })).toBeEnabled();
    await expect(series.getByLabel("Kg", { exact: true })).toHaveValue("25");
    // Outro treino distinto no mesmo dia, com ordenação.
    const other = await (await page.request.get("/api/program", { headers })).json();
    const otherId = other.workouts.find((w: { id: number }) => w.id !== id).id;
    await day.locator("select").selectOption(String(otherId));
    const second = page.waitForResponse((r) => r.url().endsWith("/api/scheduled-workouts") && r.request().method() === "POST");
    await day.getByRole("button", { name: "Agendar treino" }).click();
    occurrences.push((await (await second).json()).id);
    await expect(day.getByRole("article")).toHaveCount(2);
    await card.getByRole("button", { name: "Descer treino" }).click();
    await expect(day.getByRole("article").last()).toHaveAttribute("aria-label", `Treino ${name}`);
    // Cópia futura recebe só alterações posteriores dos campos do modelo.
    const future = await (await page.request.post("/api/scheduled-workouts", { headers, data: { workout_id: id, date: plus(1) } })).json();
    occurrences.push(future.id);
    await page.request.patch(`/api/scheduled-sets/${future.exercises[0].sets[0].id}`, { headers, data: { weight_kg: 35 } });
    await template.getByRole("form", { name: "Série 1 de Exercício teste" }).getByLabel("Reps").fill("12");
    await template.getByRole("button", { name: "Salvar série", exact: true }).click();
    await expect(template.getByRole("button", { name: "Salvar série", exact: true })).toBeEnabled();
    await expect(template.getByLabel("Reps")).toHaveValue("12");
    const updated = await (await page.request.get(`/api/scheduled-workouts/${future.id}`, { headers })).json();
    expect(updated.exercises[0].sets[0]).toMatchObject({ reps: 12, weight_kg: 35 });
    const unchanged = await (await page.request.get(`/api/scheduled-workouts/${occurrences[0]}`, { headers })).json();
    expect(unchanged.exercises[0].sets[0]).toMatchObject({ reps: 10, weight_kg: 25 });
    // Conflito não perde valores.
    await card.getByLabel("Mover para outra data").fill(plus(1));
    await card.getByRole("button", { name: "Mover treino", exact: true }).click();
    await expect(page.getByRole("alert").filter({ hasText: "Conflito com um registro existente." })).toBeVisible();
    await expect(series.getByLabel("Kg", { exact: true })).toHaveValue("25");
    // Drag and drop para um dia futuro visível; fallback por data entre semanas.
    const target = page.locator(".day-column").filter({ has: page.locator(`time[datetime="${plus(2)}"]`) });
    if (await target.count() && test.info().project.name === "desktop") {
      await card.locator(".drag-handle").dragTo(target);
      await expect(target.getByRole("article", { name: `Treino ${name}`, exact: true })).toBeVisible();
    }
    const movedCard = page.locator(`[data-scheduled-id="${occurrences[0]}"]`);
    await movedCard.getByLabel("Mover para outra data").fill(plus(8));
    await movedCard.getByRole("button", { name: "Mover treino", exact: true }).click();
    await expect(movedCard).toHaveCount(0);
    await day.getByText("Anotações do dia", { exact: true }).click();
    await day.getByLabel("Anotação diária").fill(name);
    await day.getByRole("button", { name: "Salvar anotação" }).click();
    await expect(day.getByLabel("Anotação diária")).toHaveValue(name);
    await page.reload();
    await expect(page.locator(".day-column")).toHaveCount(7);
    const todayNotes = day.locator(".day-note");
    await todayNotes.getByText("Anotações do dia", { exact: true }).click();
    await expect(day.getByLabel("Anotação diária")).toHaveValue(name);
    // Dia vazio passado: original bloqueada, posterior persistente.
    await page.getByRole("button", { name: "Semana anterior" }).click();
    const past = page.locator(".day-column").first();
    await past.getByText("Anotações do dia", { exact: true }).click();
    await expect(past.getByLabel("Anotação original (bloqueada)")).toHaveAttribute("readonly", "");
    await past.getByLabel("Anotações posteriores").fill(name);
    await past.getByRole("button", { name: "Salvar anotação" }).click();
    await expect(past.getByLabel("Anotações posteriores")).toHaveValue(name);
    expect(await past.getByRole("button", { name: "Agendar treino" }).count()).toBe(0);
    await page.getByRole("button", { name: "Hoje", exact: true }).click();
    await expect(page.locator('time[aria-current="date"]')).toHaveAttribute("datetime", today);
    // Uma ocorrência de hoje deve sobreviver à exclusão do modelo e seguir editável.
    await day.locator("select").selectOption(String(id));
    const preservedResponse = page.waitForResponse((r) => r.url().endsWith("/api/scheduled-workouts") && r.request().method() === "POST");
    await day.getByRole("button", { name: "Agendar treino" }).click();
    const preserved = await (await preservedResponse).json();
    occurrences.push(preserved.id);
    await expect(day.getByRole("article", { name: `Treino ${name}`, exact: true })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.getByText("Editar programa e sugestões", { exact: true }).click();
    await program.getByText(`Treino ${name} — sugestões`, { exact: true }).click();
    const renamed = program.locator("details").filter({ has: page.getByText(`Treino ${name} — sugestões`, { exact: true }) });
    await renamed.getByRole("button", { name: "Excluir treino do programa" }).click();
    await renamed.getByRole("button", { name: "Cancelar", exact: true }).click();
    expect((await page.request.get(`/api/workouts/${id}`, { headers })).status()).toBe(200);
    await renamed.getByRole("button", { name: "Excluir treino do programa" }).click();
    await renamed.getByRole("button", { name: "Confirmar exclusão" }).click();
    await expect(program.getByText(`Treino ${name} — sugestões`, { exact: true })).toHaveCount(0);
    expect((await page.request.get(`/api/scheduled-workouts/${future.id}`, { headers })).status()).toBe(404);
    const todayCard = page.locator(`[data-scheduled-id="${preserved.id}"]`);
    await expect(todayCard.getByRole("article")).toBeVisible();
    await todayCard.getByText("Editar registro do dia", { exact: true }).click();
    await todayCard.getByLabel("Kg", { exact: true }).fill("50");
    await todayCard.getByRole("button", { name: "Salvar série", exact: true }).click();
    await expect(todayCard.getByRole("button", { name: "Salvar série", exact: true })).toBeEnabled();
    const todaySaved = await (await page.request.get(`/api/scheduled-workouts/${preserved.id}`, { headers })).json();
    expect(todaySaved.exercises[0].sets[0].weight_kg).toBe(50);
    await page.getByRole("button", { name: "Sair", exact: true }).click();
    await expect(page.getByLabel("Usuário")).toBeVisible();
  } finally {
    await page.request.post("/api/login", { data: { username: "user", password: "password" } });
    for (const occurrence of occurrences) await page.request.delete(`/api/scheduled-workouts/${occurrence}`, { headers });
    if (id) await page.request.delete(`/api/workouts/${id}?confirm=true`, { headers });
    await page.request.post("/api/logout");
  }
});

test("expiração em chamada do domínio remove o quadro privado sem recarga", async ({ page }) => {
  await page.request.post("/api/login", { data: { username: "user", password: "password" } });
  await page.goto("/");
  await expect(page.locator(".day-column")).toHaveCount(7);
  await page.request.post("/api/logout");
  await page.getByRole("button", { name: "Próxima semana" }).click();
  await expect(page.getByLabel("Usuário")).toBeVisible();
  await expect(page.locator(".day-column")).toHaveCount(0);
});

test("arrastar move a mesma ocorrência com seus valores em qualquer dia da semana", async ({ page }) => {
  test.skip(test.info().project.name !== "desktop", "Em telas móveis, usar o controle de data.");
  const headers = { "X-Timezone": "America/Sao_Paulo" };
  await page.request.post("/api/login", { data: { username: "user", password: "password" } });
  let id: number | undefined;
  try {
    const week = await (await page.request.get("/api/week", { headers })).json();
    const next = new Date(`${week.start}T12:00:00`);
    next.setDate(next.getDate() + 7);
    const date = `${next.getFullYear()}-${String(next.getMonth() + 1).padStart(2, "0")}-${String(next.getDate()).padStart(2, "0")}`;
    const program = await (await page.request.get("/api/program", { headers })).json();
    const response = await page.request.post("/api/scheduled-workouts", { headers, data: { workout_id: program.workouts[0].id, date } });
    expect(response.status()).toBe(201);
    const entry = await response.json();
    id = entry.id;
    const setId = entry.exercises[0].sets[0].id;
    expect((await page.request.patch(`/api/scheduled-sets/${setId}`, { headers, data: { weight_kg: 37 } })).ok()).toBe(true);
    await page.goto("/");
    await expect(page.locator(".day-column")).toHaveCount(7);
    await page.getByRole("button", { name: "Próxima semana" }).click();
    const source = page.locator(`[data-scheduled-id="${id}"]`);
    await expect(source).toBeVisible();
    const target = page.locator(".day-column").nth(1);
    const destination = await target.locator("time").getAttribute("datetime");
    await source.locator(".drag-handle").dragTo(target, { targetPosition: { x: 80, y: 30 } });
    await expect(target.locator(`[data-scheduled-id="${id}"]`)).toBeVisible();
    await expect(page.locator(`[data-scheduled-id="${id}"]`)).toHaveCount(1);
    const saved = await (await page.request.get(`/api/scheduled-workouts/${id}`, { headers })).json();
    expect(saved.date).toBe(destination);
    expect(saved.exercises[0].sets[0]).toMatchObject({ id: setId, weight_kg: 37 });
  } finally {
    if (id) await page.request.delete(`/api/scheduled-workouts/${id}`, { headers });
    await page.request.post("/api/logout");
  }
});
