import { test, expect } from "@playwright/test";

const deployed = Boolean(process.env.SMOKE_BASE_URL);
const viewportName = process.env.SMOKE_MOBILE ? "mobile" : "desktop";

test("suggested questions prepare an editable question and a completed uncited answer explains missing evidence", async ({ page }) => {
  test.skip(deployed, "Local missing-evidence fixture is not deployed.");
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("refreshing clears this chat");
  await page.screenshot({ path: `test-results/issue-7-${viewportName}-initial.png`, fullPage: true });
  const suggestion = page.getByRole("button", { name: "How did Lee approach education?", exact: true });
  await expect(suggestion).toBeVisible();
  await suggestion.click();
  const input = page.getByLabel("Your question in English");
  await expect(input).toBeFocused();
  await expect(input).toHaveValue("How did Lee approach education?");
  await expect(page.locator(".answer")).toHaveCount(0);
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toHaveText("Complete");
  await expect(page.getByText("No inspectable evidence passages were cited. This answer does not establish a documented view of Lee Kuan Yew.")).toBeVisible();
  await expect(page.getByRole("link")).toHaveCount(0);
});

test("the input limit explains how to continue without sending an oversized question", async ({ page }) => {
  test.skip(deployed, "Local input-limit smoke.");
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("a".repeat(2001));
  await expect(page.getByLabel("Your question in English")).toHaveValue("a".repeat(2000));
  await expect(page.locator("#question-help")).toContainText("Limit reached. Shorten your question to add more.");
  await page.getByLabel("Your question in English").fill("Explain education policy.");
  await expect(page.locator("#question-help")).not.toContainText("Limit reached");
  await expect(page.getByRole("button", { name: "Ask question" })).toBeEnabled();
});

test("source display requires explicit permission and valid metadata", async ({ page }) => {
  test.skip(deployed, "Malformed backend-wire fixture is local only.");
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("Trigger invalid evidence metadata");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toHaveText("Complete");
  await expect(page.locator(".evidence")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Read evidence E1" })).toHaveCount(0);
  await expect(page.locator("body")).not.toContainText("PRIVATE_PASSAGE");
  await expect(page.getByText("[unverified reference]", { exact: true })).toBeVisible();
});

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
    await page.getByRole("button", { name: "Read evidence E1" }).focus();
    await page.keyboard.press("Enter");
    const evidence = page.locator("#evidence-E1");
    await expect(evidence).toHaveAttribute("open", "");
    const summary = evidence.locator("summary");
    await expect(summary).toBeFocused();
    await page.keyboard.press("Space");
    await expect(evidence).not.toHaveAttribute("open", "");
    await page.keyboard.press("Enter");
    await expect(evidence).toHaveAttribute("open", "");
    await expect(evidence.locator("blockquote")).toContainText("barring catastrophe to the British pound");
    await expect(evidence.getByText("Lee Kuan Yew and Dean Rusk, as reported by Francis J. Galbraith", { exact: true })).toBeVisible();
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
  await page.screenshot({ path: `test-results/issue-7-${viewportName}-provider-error.png`, fullPage: true });
  await page.getByLabel("Your question in English").fill("Explain education policy.");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toHaveText("Complete");
});

for (const [status, message] of [
  [401, "Demo access is unavailable"],
  [413, "Request too large. Shorten your question."],
  [422, "Enter a question of at most 2,000 characters."],
  [429, "The demo is busy. Please try again later."],
  [503, "The answer service is unavailable"],
  [500, "The answer service could not be reached"],
] as const) {
  test(`HTTP ${status} gives safe recovery guidance`, async ({ page }) => {
    test.skip(deployed, "Backend HTTP fixtures are local only.");
    await page.goto("/");
    await page.getByLabel("Your question in English").fill(`Trigger HTTP ${status}`);
    await page.getByRole("button", { name: "Ask question" }).click();
    await expect(page.locator("p[role=alert]")).toContainText(message);
    await expect(page.locator("body")).not.toContainText("PRIVATE_DIAGNOSTIC");
    await expect(page.getByRole("status")).toContainText("Incomplete");
    await expect(page.getByRole("button", { name: "Ask question" })).toBeEnabled();
  });
}

test("EOF without completion preserves the partial answer and permits recovery", async ({ page }) => {
  test.skip(deployed, "Interrupted backend-wire fixture is local only.");
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("Trigger interrupted connection");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toContainText("Incomplete");
  await expect(page.locator(".answer")).toHaveText("Partial interpretation.");
  await expect(page.locator("p[role=alert]")).toContainText("The connection ended before the answer finished");
  await page.screenshot({ path: `test-results/issue-7-${viewportName}-interrupted.png`, fullPage: true });
  const nextRequest = page.waitForRequest(request => request.url().endsWith("/api/chat"));
  await page.getByLabel("Your question in English").fill("Explain education policy.");
  await page.getByRole("button", { name: "Ask question" }).click();
  expect((await nextRequest).postDataJSON().history).toEqual([]);
  await expect(page.getByRole("status")).toHaveText("Complete");
});

test("stream errors hide backend details and a new question excludes the failed exchange", async ({ page }) => {
  test.skip(deployed, "Unsafe backend-wire fixture is local only.");
  await page.goto("/");
  const sent: { history: unknown[] }[] = [];
  page.on("request", request => {
    if (request.url().endsWith("/api/chat")) sent.push(request.postDataJSON());
  });
  const input = page.getByLabel("Your question in English");
  await input.fill("Trigger unsafe stream error");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toContainText("Incomplete");
  await expect(page.locator(".answer")).toHaveText("Partial interpretation.");
  await expect(page.locator("p[role=alert]")).toHaveText("The answer could not finish. Please try again.");
  await expect(page.locator("body")).not.toContainText("PRIVATE_DIAGNOSTIC");
  await expect(input).toHaveValue("Trigger unsafe stream error");
  await input.fill("Explain education policy.");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toHaveText("Complete");
  expect(sent).toHaveLength(2);
  expect(sent[1].history).toEqual([]);
});

test("an empty terminal event cannot become a completed answer or conversation context", async ({ page }) => {
  test.skip(deployed, "Malformed backend-wire fixture is local only.");
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("Trigger empty completion");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toContainText("Incomplete");
  await expect(page.locator("p[role=alert]")).toContainText("No answer was received");
  const nextRequest = page.waitForRequest(request => request.url().endsWith("/api/chat"));
  await page.getByLabel("Your question in English").fill("Explain education policy.");
  await page.getByRole("button", { name: "Ask question" }).click();
  expect((await nextRequest).postDataJSON().history).toEqual([]);
  await expect(page.getByRole("status")).toHaveText("Complete");
});

test("rapid submissions send one in-flight request and Stop permits a fresh request without partial context", async ({ page }) => {
  test.skip(deployed, "Deterministic delayed-provider fixture is local only.");
  await page.goto("/");
  const sent: { history: unknown[] }[] = [];
  page.on("request", request => {
    if (request.url().endsWith("/api/chat")) sent.push(request.postDataJSON());
  });
  await page.getByLabel("Your question in English").fill("Explain resilience");
  await page.locator("form").evaluate((form: HTMLFormElement) => {
    form.requestSubmit();
    form.requestSubmit();
    form.requestSubmit();
  });
  await expect(page.locator(".answer")).not.toBeEmpty();
  expect(sent).toHaveLength(1);
  await expect(page.getByRole("button", { name: "Ask question" })).toHaveCount(0);
  await expect(page.getByLabel("Your question in English")).toBeDisabled();
  await page.getByRole("button", { name: "Stop", exact: true }).click();
  await expect(page.getByRole("status")).toContainText("Incomplete");
  await page.getByLabel("Your question in English").fill("Explain education policy.");
  await page.getByRole("button", { name: "Ask question" }).click();
  await expect(page.getByRole("status")).toHaveText("Complete");
  expect(sent).toHaveLength(2);
  expect(sent[1].history).toEqual([]);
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
  test.skip(Boolean(process.env.SMOKE_PUBLIC), "Public reviewer mode is checked separately.");
  const anonymous = await playwright.request.newContext({ httpCredentials: undefined });
  try {
    expect((await anonymous.get(baseURL!)).status()).toBe(401);
    expect((await anonymous.post(`${baseURL}/api/chat`, { data: { question: "Hello" } })).status()).toBe(401);
  } finally {
    await anonymous.dispose();
  }
});

test("a signed-out reviewer can open the public demo and gets recoverable limit guidance", async ({ playwright, baseURL }) => {
  test.skip(!process.env.SMOKE_PUBLIC || deployed, "Offline public-mode fixture.");
  const anonymous = await playwright.request.newContext();
  try {
    expect((await anonymous.get(baseURL!)).status()).toBe(200);
    const limited = await anonymous.post(`${baseURL}/api/chat`, { data: { question: "Trigger HTTP 429" } });
    expect(limited.status()).toBe(429);
    expect(await limited.json()).toEqual({ detail: "The demo is busy. Please try again later." });
    expect(limited.headers()["retry-after"]).toBe("60");
    const recovered = await anonymous.post(`${baseURL}/api/chat`, { data: { question: "How did Lee approach education?" } });
    expect(recovered.status()).toBe(200);
    expect(await recovered.text()).toContain('"type": "done"');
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

test("the real proxy and API reject oversized input with public guidance", async ({ request }) => {
  test.skip(deployed, "Deterministic local validation check.");
  const tooLong = await request.post("/api/chat", { data: { question: "a".repeat(2001) } });
  expect(tooLong.status()).toBe(422);
  expect(await tooLong.json()).toEqual({ detail: "Enter a question of at most 2,000 characters." });
  const tooLarge = await request.post("/api/chat", { data: { question: "a".repeat(48_001) } });
  expect(tooLarge.status()).toBe(413);
  expect(await tooLarge.json()).toEqual({ detail: "Request too large. Shorten your question." });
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


test("NAS evidence offers a pinned reviewed excerpt while preserving original provenance", async ({ page }) => {
  test.skip(deployed, "Deterministic source stream is local only.");
  await page.route("**/api/chat", route => route.fulfill({contentType: "application/x-ndjson", body: [
    {type: "delta", text: "An interpretation [E1]."},
    {type: "sources", sources: [{citation_id: "E1", passage_id: "nas-fixture", title: "Suzhou retrospective",
      url: "https://www.nas.gov.sg/archivesonline/speeches/record-details/784ae26c-115d-11e3-83d5-0050568939ad",
      author: "Lee Kuan Yew", speaker: "Lee Kuan Yew", type: "speech-text", event_date: "2004-06-10",
      publication_date: null, locators: ["HTML paragraph 16"], context: "June 2004 retrospective", text: "Reviewed fixture",
      permitted_use: {display: true, status: "Owner-reported permission"}}]},
    {type: "done", finish_reason: "stop"}
  ].map(item => JSON.stringify(item)).join("\n") + "\n"}));
  await page.goto("/");
  await page.getByLabel("Your question in English").fill("Explain the Suzhou retrospective.");
  await page.getByRole("button", {name: "Ask question"}).click();
  await expect(page.getByRole("status")).toHaveText("Complete");
  await page.locator(".evidence summary").click();
  await expect(page.getByRole("link", {name: "Open original source"})).toHaveAttribute("href", "https://www.nas.gov.sg/archivesonline/speeches/record-details/784ae26c-115d-11e3-83d5-0050568939ad");
  await expect(page.getByRole("link", {name: "Read reviewed excerpt"})).toHaveAttribute("href", "https://github.com/vincentoei/lky-chatbot/blob/c98ff0429e58802b2aac619c4963b86d6f1d8bb5/backend/corpus/nas-784ae26c-115d-11e3-83d5-0050568939ad.json");
  await expect(page.getByText("This is a reviewed selection, not the full original archive document.")).toBeVisible();
});
