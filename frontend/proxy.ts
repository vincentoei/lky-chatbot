import { timingSafeEqual } from "node:crypto";
import { NextRequest, NextResponse } from "next/server";

export function proxy(request: NextRequest) {
  // Enable only after the project's platform rate limit is active.
  // This is server-only; previews and unconfigured environments stay gated.
  if (process.env.PUBLIC_DEMO_ENABLED === "true") return NextResponse.next();
  const password = process.env.DEMO_PASSWORD;
  if (!password) {
    return new NextResponse("The controlled demo is not configured. Contact the demo owner.", { status: 503 });
  }
  const expected = Buffer.from(`Basic ${Buffer.from(`demo:${password}`).toString("base64")}`);
  const actual = Buffer.from(request.headers.get("authorization") ?? "");
  if (expected.length !== actual.length || !timingSafeEqual(expected, actual)) {
    return new NextResponse("Demo access required. Use the credentials from the demo owner.", {
      status: 401,
      headers: { "WWW-Authenticate": 'Basic realm="Controlled LKY demo", charset="UTF-8"', "Cache-Control": "no-store" },
    });
  }
  return NextResponse.next();
}

export const config = { matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"] };
