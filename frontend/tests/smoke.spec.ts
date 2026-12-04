import { test, expect } from "@playwright/test";

const deployed = Boolean(process.env.SMOKE_BASE_URL);

test("visitor receives streamed interpretation and explicit completion through the real API", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("This persona is an interpretation", { exact: false })).toBeVisible();
  await page.getByLabel("Your question in English").fill("What makes a country resilient? Answer in two sentences.");
  const answerResponse = page.waitForResponse((response) => response.url().endsWith("/api/chat"));
  await page.getByRole("button", { name: "Ask question" }).click();
  expect((await answerResponse).headers()["x-api-request-id"]).toBeTruthy();
  await expect(page.locator(".answer")).not.toBeEmpty({ timeout: 55_000 });
  if (!deployed) {
    await expect(page.getByRole("status")).toHaveText("Receiving answer…");
    await expect(page.locator(".answer")).toHaveText("An interpretation: ");
  }
  await expect(page.getByRole("status")).toHaveText(/^Complete/, { timeout: 55_000 });
  await expect(page.getByRole("button", { name: "Ask question" })).toBeEnabled();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  await page.screenshot({ path: process.env.SMOKE_MOBILE ? "test-results/chat-mobile.png" : "test-results/chat-desktop.png", fullPage: true });
  await page.reload();
  await expect(page.locator(".answer")).toHaveCount(0);
});

test("a provider failure is shown as incomplete and the visitor can ask again", async ({ page }) => {
  test.skip(deployed, "Local provider failure fixture is not deployed.");
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("Trigger provider failure");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "could not finish" })).toBeVisible();
  await expect(page.getByRole("status")).toContainText("Incomplete");
  await expect(page.getByRole("button", { name: "Ask question" })).toBeEnabled();
});

test("stopping a partial answer leaves it incomplete", async ({ page }) => {
  test.skip(deployed, "Avoid an additional paid generation on the deployment.");
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("Explain resilience");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.locator(".answer")).not.toBeEmpty();
  await page.getByRole("button", { name: "Stop", exact: true }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Generation stopped" })).toBeVisible();
  await expect(page.getByRole("status")).toContainText("Incomplete");
});

test("frontend and API routes require demo access", async ({ playwright, baseURL }) => {
  const anonymous = await playwright.request.newContext({ httpCredentials: undefined });
  try {
    expect((await anonymous.get(baseURL!)).status()).toBe(401);
    expect((await anonymous.post(`${baseURL}/api/chat`, { data: { question: "Hello" } })).status()).toBe(401);
  } finally {
    await anonymous.dispose();
  }
});

test("the frontend rejects cross-origin and non-JSON generation requests", async ({ request }) => {
  const crossOrigin = await request.post("/api/chat", {
    headers: { Origin: "https://untrusted.example", "Content-Type": "application/json" },
    data: { question: "Should not generate" },
  });
  expect(crossOrigin.status()).toBe(403);
  const form = await request.post("/api/chat", {
    headers: { "Content-Type": "text/plain" },
    data: '{"question":"=Should not generate"}',
  });
  expect(form.status()).toBe(415);
});
