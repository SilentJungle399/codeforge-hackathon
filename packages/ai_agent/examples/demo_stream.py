"""Runnable demo script to see live streamed responses from the configured LLM in .env."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PACKAGE_ROOT / "src"
TESTS_DIR = PACKAGE_ROOT / "tests"
for path_str in (str(SRC_DIR), str(TESTS_DIR)):
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

from ai_agent import CompleteEvent, ErrorEvent, NeedsHumanEvent, SourceEvent, TokenEvent, stream_answer  # noqa: E402
from fixtures import make_field_request  # noqa: E402


async def main() -> None:
    field_id = sys.argv[1] if len(sys.argv) > 1 else "sum_insured"
    question = sys.argv[2] if len(sys.argv) > 2 else "What does this field mean and why is it asked?"

    request = make_field_request(field_id, user_message=question)
    print(f"Field: {request.field.label} ({request.field.id})")
    print(f"Question: {request.user_message}\n")
    print("Assistant: ", end="", flush=True)

    sources: list[str] = []
    async for event in stream_answer(request):
        if isinstance(event, TokenEvent):
            print(event.text, end="", flush=True)
        elif isinstance(event, SourceEvent):
            sources.append(f"{event.source_id} ({event.title})")
        elif isinstance(event, CompleteEvent):
            print("\n")
            if sources:
                print("Sources:", ", ".join(sources))
        elif isinstance(event, NeedsHumanEvent):
            print(f"\n[NEEDS_HUMAN: {event.reason_code}] {event.text}")
        elif isinstance(event, ErrorEvent):
            print(f"\n[ERROR: {event.code}] {event.message}")


if __name__ == "__main__":
    asyncio.run(main())
