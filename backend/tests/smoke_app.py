"""Local browser smoke provider. Never use as a deployment entrypoint."""
import asyncio
import json

import httpx

from app import create_app


class SlowAnswer(httpx.AsyncByteStream):
    async def __aiter__(self):
        yield b'data: {"choices":[{"delta":{"content":"An interpretation: "}}]}\n\n'
        await asyncio.sleep(1.5)
        yield b'data: {"choices":[{"delta":{"content":"build resilient institutions."},"finish_reason":"stop"}]}\n\n'
        yield b'data: [DONE]\n\n'


def provider(request: httpx.Request) -> httpx.Response:
    question = json.loads(request.content)["messages"][-1]["content"]
    if question == "Trigger provider failure":
        return httpx.Response(402)
    return httpx.Response(200, stream=SlowAnswer())


app = create_app(httpx.MockTransport(provider))


@app.middleware("http")
async def platform_request_id(request, call_next):
    response = await call_next(request)
    response.headers["x-vercel-id"] = "local::fixture-api-request"
    return response
