"""Local browser smoke provider. Never use as a deployment entrypoint."""
import asyncio
import json
from pathlib import Path

import httpx
from fastapi.responses import JSONResponse, StreamingResponse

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
    if question == "How did Lee approach education?":
        return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"There is insufficient evidence for that particular claim."},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')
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
    # Deliberately malformed backend wire data tests the browser's trust boundary.
    # Normal questions still exercise create_app, retrieval and the provider above.
    if request.url.path == "/chat":
        body = await request.json()
        question = body.get("question", "")
        if question.startswith("Trigger HTTP "):
            return JSONResponse({"detail": "PRIVATE_DIAGNOSTIC: internal backend failure"},
                                status_code=int(question.removeprefix("Trigger HTTP ")))
        if question == "Trigger interrupted connection":
            return StreamingResponse(iter(['{"type":"delta","text":"Partial interpretation."}\n']),
                                     media_type="application/x-ndjson")
        if body.get("question") == "Trigger unsafe stream error":
            return StreamingResponse(iter([
                '{"type":"delta","text":"Partial interpretation."}\n',
                '{"type":"error","message":"PRIVATE_DIAGNOSTIC: provider credential and traceback"}\n',
            ]), media_type="application/x-ndjson")
        if body.get("question") == "Trigger empty completion":
            return StreamingResponse(iter(['{"type":"done","finish_reason":"stop"}\n']),
                                     media_type="application/x-ndjson")
        if body.get("question") == "Trigger invalid evidence metadata":
            source = {"citation_id": "E1", "passage_id": "withheld", "title": "Withheld fixture",
                      "url": "https://example.com/withheld", "author": "Fixture", "speaker": "Fixture",
                      "type": "fixture", "event_date": None, "publication_date": None,
                      "locators": [], "context": "", "text": "PRIVATE_PASSAGE",
                      "permitted_use": {"status": "not permitted", "display": "false"}}
            return StreamingResponse(iter([
                '{"type":"delta","text":"An interpretation with an unavailable reference [E1]."}\n',
                json.dumps({"type": "sources", "sources": [
                    source, {**source, "citation_id": "E2", "locators": None,
                             "permitted_use": {"status": "fixture", "display": True}},
                    {**source, "citation_id": "E3", "url": "javascript:alert(1)",
                     "permitted_use": {"status": "fixture", "display": True}},
                    {**source, "citation_id": "E4", "permitted_use": {"status": "withheld", "display": False}},
                    None,
                ]}) + "\n",
                '{"type":"done","finish_reason":"stop"}\n',
            ]), media_type="application/x-ndjson")
    response = await call_next(request)
    response.headers["x-vercel-id"] = "local::fixture-api-request"
    return response
