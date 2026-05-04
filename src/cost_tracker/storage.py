"""Local JSONL ledger for token usage events."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


def ledger_path() -> Path:
    base = Path(os.environ.get("CTRACK_HOME", str(Path.home() / ".ctrack")))
    base.mkdir(parents=True, exist_ok=True)
    return base / "ledger.jsonl"


@dataclass
class UsageEvent:
    ts: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    note: str = ""


def append_event(model: str, input_tokens: int, output_tokens: int,
                 cost_usd: float, note: str = "") -> UsageEvent:
    ev = UsageEvent(
        ts=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=cost_usd,
        note=note,
    )
    with ledger_path().open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(asdict(ev)) + "\n")
    return ev


def read_events() -> list[UsageEvent]:
    path = ledger_path()
    if not path.exists():
        return []
    out: list[UsageEvent] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)
        out.append(UsageEvent(**d))
    return out
