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
  await expect(page.getByLabel("Your question in English")).toBeEnabled();
  await expect(page.getByLabel("Your question in English")).toHaveValue("");
  if (!deployed) {
    await page.getByRole("button", { name: "Read evidence E1" }).click();
    const evidence = page.locator("#evidence-E1");
    await expect(evidence).toHaveAttribute("open", "");
    await expect(evidence.getByText("1967-10-17", { exact: true })).toBeVisible();
    await expect(evidence.getByText("2001-08-08", { exact: true })).toBeVisible();
    await expect(evidence.getByRole("link", { name: "Open original source" })).toHaveAttribute("href", "https://history.state.gov/historicaldocuments/frus1964-68v26/d285");
    await expect(page.getByText("[unverified reference]", { exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "Read evidence E999" })).toHaveCount(0);
    await expect(page.getByRole("link")).toHaveCount(1);
  }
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

test("current chat sends completed exchanges and refresh clears context", async ({ page }) => {
  test.skip(deployed, "Deterministic multi-turn fixture; live follow-up is inspected separately.");
  await page.goto("/");
  const sent: { question: string; history: { question: string; answer: string }[] }[] = [];
  page.on("request", request => {
    if (request.url().endsWith("/api/chat")) sent.push(request.postDataJSON());
  });
  const ask = async (question: string) => {
    await page.getByLabel("Your question in English").fill(question);
    await page.getByRole("button", { name: "Ask question" }).click();
    await expect(page.getByRole("status")).toHaveText(/^Complete/, { timeout: 55_000 });
  };
  await ask("Why was withdrawal worrying?");
  await ask("Would that work in Indonesia?");
  expect(sent[0].history).toEqual([]);
  expect(sent[1].history).toHaveLength(1);
  expect(sent[1].history[0].question).toBe("Why was withdrawal worrying?");
  expect(sent[1].history[0].answer).toContain("withdrawal");
  await page.getByText("Earlier in this chat", { exact: true }).click();
  await expect(page.getByText("Why was withdrawal worrying?", { exact: true })).toBeVisible();
  const previous = page.locator("article").first();
  await previous.getByRole("button", { name: "Read evidence E1", exact: true }).click();
  await expect(previous.locator("#previous-0-evidence-E1")).toHaveAttribute("open", "");
  await previous.locator("#previous-0-evidence-E1 summary").click();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  await page.screenshot({ path: process.env.SMOKE_MOBILE ? "test-results/current-chat-mobile.png" : "test-results/current-chat-desktop.png", fullPage: true });
  await ask("Explain education policy.");
  expect(sent[2].history).toHaveLength(2);
  for (let round = 0; round < 5; round++) await ask(`What did Lee say about schools? Round ${round}.`);
  expect(sent[7].history).toHaveLength(6);
  expect(sent[7].history[0].question).toBe("Would that work in Indonesia?");
  expect(new TextEncoder().encode(JSON.stringify(sent[7].history)).length).toBeLessThanOrEqual(6000);
  await page.reload();
  await expect(page.locator(".answer")).toHaveCount(0);
  await ask("What did Lee say about schools?");
  expect(sent[8].history).toEqual([]);
});

test("earlier answers retain their output-limit notice", async ({ page }) => {
  test.skip(deployed, "Local output-limit fixture is not deployed.");
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("Trigger output limit");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toHaveText("Complete · Output limit reached");
  await page.getByLabel("Your question in English").fill("What did Lee say about schools?");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toHaveText("Complete");
  await page.getByText("Earlier in this chat", { exact: true }).click();
  await expect(page.locator("article").getByText("Complete · Output limit reached", { exact: true })).toBeVisible();
});
