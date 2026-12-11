import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  expect((await page.request.post("/api/login", { data: { username: "user", password: "password" } })).ok()).toBe(true);
});
test.afterEach(async ({ page }) => { await page.request.post("/api/logout"); });

test("quadro persistente, navegação, assets e layout", async ({ page, request }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const failedAssets: string[] = [];
  page.on("response", (response) => { if (response.url().includes("/_next/") && !response.ok()) failedAssets.push(response.url()); });
  const week = await (await page.request.get("/api/week", { headers: { "X-Timezone": "America/Sao_Paulo" } })).json();
  await page.goto("/");
  await expect(page.locator(".day-column")).toHaveCount(7);
  await expect(page.locator('time[aria-current="date"]')).toHaveAttribute("datetime", week.today);
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.getByRole("button", { name: "Próxima semana" }).click();
  await expect(page.locator("time").first()).not.toHaveAttribute("datetime", week.start);
  await page.getByRole("button", { name: "Hoje", exact: true }).click();
  await expect(page.locator("time").first()).toHaveAttribute("datetime", week.start);
  expect(errors).toEqual([]);
  expect(failedAssets).toEqual([]);
  expect(await (await request.get("/api/health")).json()).toEqual({ status: "ok" });
  expect((await request.get("/api/missing")).status()).toBe(404);
});

test("fuso enviado determina hoje conforme o servidor, não o relógio da página", async ({ browser, baseURL }) => {
  for (const timezoneId of ["America/Los_Angeles", "Pacific/Auckland"]) {
    const context = await browser.newContext({ timezoneId, baseURL });
    try {
      await context.request.post("/api/login", { data: { username: "user", password: "password" } });
      const week = await (await context.request.get("/api/week", { headers: { "X-Timezone": timezoneId } })).json();
      const page = await context.newPage();
      await page.clock.install({ time: new Date("2000-01-01T01:00:00Z") });
      await page.goto("/");
      await expect(page.locator('time[aria-current="date"]')).toHaveAttribute("datetime", week.today);
    } finally { await context.request.post("/api/logout"); await context.close(); }
  }
});

test("oferece salto para o conteúdo por teclado", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator(".day-column")).toHaveCount(7);
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Pular para o conteúdo" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#main$/);
});
