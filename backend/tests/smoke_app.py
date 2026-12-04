"""Local browser smoke provider. Never use as a deployment entrypoint."""
import asyncio
import json

import httpx
from fastapi.responses import JSONResponse

from app import create_app


class SlowAnswer(httpx.AsyncByteStream):
    async def __aiter__(self):
        yield b'data: {"choices":[{"delta":{"content":"An interpretation: "}}]}\n\n'
        await asyncio.sleep(1.5)
        yield b'data: {"choices":[{"delta":{"content":"the account records concern about withdrawal [E1]. Unknown [E999]."},"finish_reason":"stop"}]}\n\n'
        yield b'data: [DONE]\n\n'


def provider(request: httpx.Request) -> httpx.Response:
    if request.url.path.endswith("/embeddings"):
        # Uses the actual initial artifact, but deliberately stubs query semantics for UI smoke.
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1.0] + [0.0] * 1535}]})
    question = json.loads(request.content)["messages"][-1]["content"]
    if question == "Trigger provider failure":
        return httpx.Response(402)
    return httpx.Response(200, stream=SlowAnswer())


app = create_app(httpx.MockTransport(provider))


@app.middleware("http")
async def platform_request_id(request, call_next):
    if request.url.path == "/chat" and request.headers.get("x-vercel-protection-bypass") != "fixture-preview-bypass":
        return JSONResponse({"detail": "Protected preview requires automation access."}, status_code=401)
    response = await call_next(request)
    response.headers["x-vercel-id"] = "local::fixture-api-request"
    return response
