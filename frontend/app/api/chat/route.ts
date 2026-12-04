export const runtime = "nodejs";
export const maxDuration = 60;

export async function POST(request: Request) {
  const requestOrigin = request.headers.get("origin");
  // Next may normalize request.url's hostname; retain the browser-facing Host.
  const protocol = request.headers.get("x-forwarded-proto") ?? new URL(request.url).protocol.slice(0, -1);
  const expectedOrigin = `${protocol}://${request.headers.get("host")}`;
  if (requestOrigin && requestOrigin !== expectedOrigin) {
    return Response.json({ detail: "Submit your question from this demo page." }, { status: 403 });
  }
  if (request.headers.get("content-type")?.split(";")[0].trim().toLowerCase() !== "application/json") {
    return Response.json({ detail: "Send a JSON question." }, { status: 415 });
  }
  const origin = process.env.API_BASE_URL;
  const token = process.env.API_ACCESS_TOKEN;
  if (!origin || !token) {
    return Response.json({ detail: "The API is not configured. Contact the demo owner." }, { status: 503 });
  }
  // Bound the bytes actually read, even when Content-Length is absent or inaccurate.
  const reader = request.body?.getReader();
  if (!reader) return Response.json({ detail: "A question is required." }, { status: 422 });
  const chunks: Uint8Array[] = [];
  let size = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > 48_000) {
      await reader.cancel();
      return Response.json({ detail: "Request too large. Shorten your question." }, { status: 413 });
    }
    chunks.push(value);
  }
  try {
    const apiHeaders: Record<string, string> = {
      "Content-Type": "application/json", Authorization: `Bearer ${token}`,
    };
    const protectionBypass = process.env.API_PROTECTION_BYPASS;
    if (protectionBypass) apiHeaders["x-vercel-protection-bypass"] = protectionBypass;
    const response = await fetch(`${origin.replace(/\/$/, "")}/chat`, {
      method: "POST",
      headers: apiHeaders,
      body: Buffer.concat(chunks),
      cache: "no-store",
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(50_000)]),
      redirect: "error",
    });
    if (!response.ok) {
      const messages: Record<number, string> = {
        401: "Demo access is not configured correctly. Contact the demo owner.",
        413: "Request too large. Shorten your question.",
        422: "Enter a question of at most 2,000 characters.",
        429: "The demo is busy. Please try again later.",
        503: "The answer service is unavailable. Try again, or include the topic in your question. Contact the demo owner if this continues.",
      };
      await response.body?.cancel();
      return Response.json({ detail: messages[response.status] ?? "The API is unavailable. Please try again." },
        { status: response.status >= 400 && response.status < 600 ? response.status : 502 });
    }
    const headers: Record<string, string> = {
      "Content-Type": "application/x-ndjson", "Cache-Control": "no-store", "X-Accel-Buffering": "no",
    };
    const apiRequestId = response.headers.get("x-vercel-id");
    if (apiRequestId) headers["X-API-Request-Id"] = apiRequestId;
    const indexHash = response.headers.get("x-evidence-index-sha256");
    if (indexHash) headers["X-Evidence-Index-SHA256"] = indexHash;
    return new Response(response.body, { headers });
  } catch {
    return Response.json({ detail: "The API could not be reached. Please try again." }, { status: 502 });
  }
}
