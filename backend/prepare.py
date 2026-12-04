"""Prepare a reviewed local corpus offline; never called by request serving."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from typing import Any

import httpx

from corpus import Artifact, Block, EmbeddingConfig, Passage, Source, digest, embed, normalized


def passages_for(source: Source, blocks: list[Block]) -> list[Passage]:
    # Deduplicate only within a speaker/context; retain every locator of duplicates.
    unique: dict[tuple[str, str, str], tuple[Block, list[str]]] = {}
    for block in blocks:
        block = block.model_copy(update={"text": " ".join(block.text.split())})
        if not block.text:
            continue
        key = (block.text, block.speaker, block.context)
        if key in unique:
            unique[key][1].append(block.locator)
        else:
            unique[key] = (block, [block.locator])
    result: list[Passage] = []
    group: list[Block] = []
    locators: list[str] = []

    def flush() -> None:
        if not group:
            return
        text = "\n\n".join(block.text for block in group)
        identity = json.dumps([source.id, group[0].speaker, group[0].context, text], ensure_ascii=False)
        result.append(Passage(id=f"{source.id}-{digest(identity.encode())[:16]}", text=text,
                              locators=list(dict.fromkeys(locators)), speaker=group[0].speaker,
                              context=group[0].context, source=source, approximate_tokens=(len(text) + 3) // 4))
        group.clear()
        locators.clear()

    for block, positions in unique.values():
        size = sum(len(item.text) for item in group) + len(block.text)
        if group and (size > 2400 or (group[0].speaker, group[0].context) != (block.speaker, block.context)):
            flush()
        group.append(block)
        locators.extend(positions)
        if sum(len(item.text) for item in group) >= 1600:
            flush()
    flush()
    return result


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    temporary.replace(path)


async def build(manifest: Path, output: Path, cache_path: Path, config: EmbeddingConfig,
                transport: httpx.AsyncBaseTransport | None) -> dict[str, Any]:
    passages: list[Passage] = []
    for record in json.loads(manifest.read_text())["sources"]:
        source = Source.model_validate(record)
        source.require_permitted()
        raw = (manifest.parent / source.file).read_bytes()
        if digest(raw) != source.content_hash:
            raise ValueError(f"Source {source.id}: content hash changed; review before indexing")
        blocks = [Block.model_validate(block) for block in json.loads(raw)]
        passages.extend(passages_for(source, blocks))
    if not passages:
        raise ValueError("No reviewed permitted evidence passages; no index built")
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    # Similar diplomatic exchanges need their event/source context to be
    # retrievable. Publication dates are deliberately not historical context.
    inputs = [f"{passage.source.title}\nEvent date: {passage.source.event_date or 'unknown'}\n"
              f"{passage.speaker}\n{passage.context}\n\n{passage.text}" for passage in passages]
    keys = [digest(json.dumps([config.model, config.dimensions, text]).encode()) for text in inputs]
    missing = [i for i, key in enumerate(keys) if key not in cache]
    for start in range(0, len(missing), 16):
        batch = missing[start:start + 16]
        vectors = await embed([inputs[i] for i in batch], config,
                              os.getenv("OPENROUTER_API_KEY", ""), transport)
        for i, vector in zip(batch, vectors, strict=True):
            cache[keys[i]] = vector
        # Completed batches survive an interruption; publish index only when complete.
        save_json(cache_path, cache)
    vectors = [normalized(cache[key], config.dimensions) for key in keys]
    artifact = Artifact(embedding=config, passages=passages, vectors=vectors)
    save_json(output, artifact.model_dump())
    return {"passages": len(passages), "embedded": len(missing), "reused": len(passages) - len(missing),
            "bytes": output.stat().st_size, "sha256": digest(output.read_bytes()),
            "embedding": config.model_dump()}


def main(argv: list[str] | None = None, *, transport: httpx.AsyncBaseTransport | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("corpus/manifest.json"))
    parser.add_argument("--output", type=Path, default=Path("data/index.json"))
    parser.add_argument("--cache", type=Path, default=Path(".cache/embeddings.json"))
    parser.add_argument("--model", default=EmbeddingConfig().model)
    parser.add_argument("--dimensions", type=int, default=EmbeddingConfig().dimensions)
    args = parser.parse_args(argv)
    report = asyncio.run(build(args.manifest, args.output, args.cache,
                              EmbeddingConfig(model=args.model, dimensions=args.dimensions), transport))
    print(json.dumps(report))
    return report


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, httpx.HTTPError, KeyError, TypeError) as error:
        raise SystemExit(f"Preparation failed ({type(error).__name__}); check reviewed input, configuration and provider access.") from None
