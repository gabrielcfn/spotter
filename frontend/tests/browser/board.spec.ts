import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  const response = await page.request.post("/api/login", {
    data: { username: "user", password: "password" },
  });
  expect(response.ok()).toBe(true);
});

test.afterEach(async ({ page }) => {
  await page.request.post("/api/logout");
});

test("quadro, expansão, navegação e assets reais pelo FastAPI", async ({ page, request }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const failedAssets: string[] = [];
  page.on("response", (response) => {
    if (response.url().includes("/_next/") && !response.ok()) {
      failedAssets.push(response.url());
    }
  });
  await page.clock.install({ time: new Date("2026-12-10T15:00:00Z") });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Sua semana, seu ritmo." })).toBeVisible();
  await expect(page.locator(".day-column")).toHaveCount(7);
  await expect(page.getByRole("article")).toHaveCount(4);
  await expect(page.locator('time[aria-current="date"]')).toHaveAttribute("datetime", "2026-12-10");
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);

  await page.locator("summary").first().click();
  await expect(page.getByRole("table", { name: "Séries de Supino reto" })).toBeVisible();
  // Captions acessíveis não podem escapar da área rolável ao expandir.
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.getByRole("button", { name: "Próxima semana" }).click();
  await expect(page.getByRole("article")).toHaveCount(0);
  await expect(page.getByText("Sem treino agendado")).toHaveCount(7);
  await page.getByRole("button", { name: "Semana anterior" }).click();
  await expect(page.getByRole("article")).toHaveCount(4);
  await page.getByRole("button", { name: "Semana anterior" }).click();
  await expect(page.getByRole("article")).toHaveCount(0);
  await page.getByRole("button", { name: "Hoje", exact: true }).click();
  await expect(page.getByRole("article")).toHaveCount(4);
  await expect(page.getByRole("button", { name: "Hoje", exact: true })).toBeDisabled();
  expect(errors).toEqual([]);
  expect(failedAssets).toEqual([]);
  expect(await (await request.get("/api/health")).json()).toEqual({ status: "ok" });
  const missing = await request.get("/api/missing");
  expect(missing.status()).toBe(404);
  expect(await missing.json()).toEqual({ detail: "Not Found" });
});

test("usa a data local, não a data UTC da exportação", async ({ browser, baseURL }) => {
  for (const [timezoneId, expected] of [
    ["America/Los_Angeles", "2026-12-10"],
    ["Pacific/Auckland", "2026-12-11"],
  ]) {
    const context = await browser.newContext({ timezoneId, baseURL });
    const page = await context.newPage();
    await context.request.post("/api/login", {
      data: { username: "user", password: "password" },
    });
    await page.clock.install({ time: new Date("2026-12-11T01:00:00Z") });
    await page.goto("/");
    await expect(page.locator('time[aria-current="date"]')).toHaveAttribute("datetime", expected);
    await context.request.post("/api/logout");
    await context.close();
  }
});

test("oferece salto para o conteúdo por teclado", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Quadro semanal" })).toBeVisible();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Pular para o conteúdo" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#main$/);
});
