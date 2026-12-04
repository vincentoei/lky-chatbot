"""Local browser smoke provider. Never use as a deployment entrypoint."""
import asyncio
import json
from pathlib import Path

import httpx
from fastapi.responses import JSONResponse

from app import create_app

artifact = json.loads((Path(__file__).resolve().parents[1] / "data/index.json").read_text())
withdrawal_vector = next(vector for passage, vector in zip(artifact["passages"], artifact["vectors"], strict=True)
                         if passage["source"]["id"] == "frus1964-68v26-d285" and "section 1" in passage["locators"][0])


class SlowAnswer(httpx.AsyncByteStream):
    async def __aiter__(self):
        yield b'data: {"choices":[{"delta":{"content":"An interpretation: "}}]}\n\n'
        await asyncio.sleep(1.5)
        yield b'data: {"choices":[{"delta":{"content":"the account records concern about withdrawal [E1]. Unknown [E999]."},"finish_reason":"stop"}]}\n\n'
        yield b'data: [DONE]\n\n'


def provider(request: httpx.Request) -> httpx.Response:
    if request.url.path.endswith("/embeddings"):
        # Select the reviewed seed via its actual vector, independent of corpus
        # size/embedding rebuilds. This stubs query semantics, not historical accuracy.
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": withdrawal_vector}]})
    payload = json.loads(request.content)
    if not payload.get("stream"):
        context = json.loads(payload["messages"][-1]["content"])
        assert context["history"][-1]["question"] == "Why was withdrawal worrying?"
        return httpx.Response(200, json={"choices": [{"message": {"content": "Would retaining troops deter insurgency in Indonesia?"}, "finish_reason": "stop"}]})
    question = payload["messages"][-1]["content"]
    if question == "Trigger output limit":
        return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"A limited interpretation."},"finish_reason":"length"}]}\n\ndata: [DONE]\n\n')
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
