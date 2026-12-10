import { expect, test } from "@playwright/test";

test("login inválido, login válido, recarga e logout com revogação", async ({ page }) => {
  const unauthenticated = await page.request.get("/api/session");
  expect(unauthenticated.status()).toBe(401);
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Bem-vindo ao Spotter" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Quadro semanal" })).toHaveCount(0);
  await page.getByLabel("Usuário").fill("user");
  await page.getByLabel("Senha", { exact: true }).fill("wrong");
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Usuário ou senha inválidos." })).toBeVisible();
  await page.getByLabel("Senha", { exact: true }).fill("password");
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Quadro semanal" })).toBeVisible();
  const cookies = await page.context().cookies();
  const session = cookies.find((cookie) => cookie.name === "spotter_session")!;
  expect(session.httpOnly).toBe(true);
  expect(session.sameSite).toBe("Lax");
  expect(await page.evaluate(() => document.cookie)).not.toContain("spotter_session");
  expect(await page.evaluate(() => localStorage.length)).toBe(0);
  await page.reload();
  await expect(page.getByRole("heading", { name: "Quadro semanal" })).toBeVisible();
  await page.getByRole("button", { name: "Sair", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Bem-vindo ao Spotter" })).toBeVisible();
  expect((await page.request.get("/api/session")).status()).toBe(401);
  const replay = await page.request.get("/api/session", {
    headers: { Cookie: `spotter_session=${session.value}` },
  });
  expect(replay.status()).toBe(401);
  await page.reload();
  await expect(page.getByLabel("Usuário")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test("uma sessão revogada não reaparece ao recarregar", async ({ page }) => {
  await page.request.post("/api/login", {
    data: { username: "user", password: "password" },
  });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Quadro semanal" })).toBeVisible();
  await page.request.post("/api/logout");
  await page.reload();
  await expect(page.getByLabel("Usuário")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Quadro semanal" })).toHaveCount(0);
});
