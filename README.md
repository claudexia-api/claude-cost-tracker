<div align="center">

<img src="https://claudexia.tech/favicon-192.png" alt="Claudexia" width="80" height="80" />

# claude-cost-tracker

**A tiny CLI to track your Claude API spend.** Works with Anthropic direct,
[Claudexia](https://claudexia.tech), OpenRouter, or any OpenAI-compatible Claude endpoint.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/claudexia-api/claude-cost-tracker?style=social)](https://github.com/claudexia-api/claude-cost-tracker)

</div>

---

## What it does

- 📒 Append-only JSONL ledger of token usage events at `~/.ctrack/ledger.jsonl`
- 💰 Per-call cost computed from a built-in pricing table (override with your own)
- 📊 `report` command shows daily / weekly / monthly spend by model
- 🚀 Zero network calls — pure local accounting from token counts you log

## Install

```bash
pip install git+https://github.com/claudexia-api/claude-cost-tracker
```

(Will be on PyPI shortly.)

## Usage

```bash
# Log a call
ctrack log --model claude-sonnet-4.6 --in 1200 --out 380 --note "agent run"

# Report last 7 days
ctrack report

# Report last 30 days
ctrack report --days 30

# Show pricing table
ctrack models
```

## Why a CLI

Most cost-tracking solutions for LLMs either lock you into a SaaS or
require a SDK rewrite. `ctrack` is a **read-only journal** — pipe usage
in from your app, get reports out. No vendor lock-in, no extra HTTP
calls, no PII leaving your machine.

Pair it with [Claudexia](https://claudexia.tech) (lower per-token price
than Anthropic direct in many regions) and you have full visibility into
how much you're actually spending.

## Integration patterns

### Hook into the Anthropic / Claudexia SDK

```python
from anthropic import Anthropic
import subprocess

client = Anthropic()

resp = client.messages.create(
    model="claude-sonnet-4.6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hi"}],
)

subprocess.run([
    "ctrack", "log",
    "--model", "claude-sonnet-4.6",
    "--in", str(resp.usage.input_tokens),
    "--out", str(resp.usage.output_tokens),
])
```

### Or import the Python module directly

```python
from cost_tracker.storage import append_event
from cost_tracker.pricing import cost_for

append_event(
    model="claude-sonnet-4.6",
    input_tokens=1200,
    output_tokens=380,
    cost_usd=cost_for("claude-sonnet-4.6", 1200, 380),
    note="agent run",
)
```

## Output sample

```
$ ctrack report --days 7

                Claude API spend — last 7 days  (142 events)
┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Model              ┃ Calls ┃  Input tokens ┃ Output tokens ┃ Cost (USD) ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ claude-opus-4.7    │    23 │      284,103 │        82,400 │    $10.45  │
│ claude-sonnet-4.6  │   115 │    1,840,221 │       402,118 │     $11.55 │
│ claude-haiku-4.5   │     4 │       12,800 │         3,200 │      $0.03 │
└────────────────────┴───────┴──────────────┴───────────────┴────────────┘

Total: $22.03 over last 7 days
```

## Related

- [Claudexia](https://claudexia.tech) — Claude API gateway with pay-per-token
- [Claudexia Node SDK](https://github.com/claudexia-api/claudexia-node)
- [Claudexia Python SDK](https://github.com/claudexia-api/claudexia-python)
- [Claude API cost-saving strategies](https://claudexia.tech/blog/claude-api-cost-saving-strategies) — 7 patterns to cut spend 50-90%

## License

MIT — see [LICENSE](./LICENSE).
