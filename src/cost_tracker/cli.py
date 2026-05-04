"""ctrack — Claude API cost tracker CLI."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone

import click
from rich.console import Console
from rich.table import Table

from . import __version__
from .pricing import DEFAULT_PRICING, cost_for
from .storage import append_event, read_events

console = Console()


@click.group()
@click.version_option(__version__, prog_name="ctrack")
def main() -> None:
    """ctrack — track Claude API spend across providers.

    Logs token usage to a local JSONL ledger and reports daily / weekly /
    monthly cost. Works with Anthropic direct, Claudexia, OpenRouter, or
    any OpenAI-compatible Claude endpoint — paste in token counts from
    your API responses or pipe in usage from your app.
    """


@main.command()
@click.option("--model", required=True, help="Model ID, e.g. claude-sonnet-4.6")
@click.option("--in", "input_tokens", type=int, required=True, help="Input tokens used")
@click.option("--out", "output_tokens", type=int, required=True, help="Output tokens used")
@click.option("--note", default="", help="Optional note for this event")
def log(model: str, input_tokens: int, output_tokens: int, note: str) -> None:
    """Log a usage event."""
    cost = cost_for(model, input_tokens, output_tokens)
    ev = append_event(model, input_tokens, output_tokens, cost, note)
    console.print(
        f"[green]logged[/green] {model}  in={input_tokens:,} out={output_tokens:,}  "
        f"cost=[bold]${cost:.4f}[/bold]"
    )


@main.command()
@click.option("--days", type=int, default=7, help="Window size in days (default: 7)")
def report(days: int) -> None:
    """Show spend report for the last N days."""
    events = read_events()
    if not events:
        console.print("[yellow]No usage events logged yet.[/yellow]")
        console.print("Try: [bold]ctrack log --model claude-sonnet-4.6 --in 1000 --out 500[/bold]")
        return

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    recent = [e for e in events if datetime.fromisoformat(e.ts) >= cutoff]

    by_model: dict[str, dict[str, float]] = defaultdict(
        lambda: {"in": 0, "out": 0, "calls": 0, "cost": 0.0}
    )
    total_cost = 0.0
    for e in recent:
        by_model[e.model]["in"] += e.input_tokens
        by_model[e.model]["out"] += e.output_tokens
        by_model[e.model]["calls"] += 1
        by_model[e.model]["cost"] += e.cost_usd
        total_cost += e.cost_usd

    table = Table(title=f"Claude API spend — last {days} days  ({len(recent)} events)")
    table.add_column("Model", style="cyan")
    table.add_column("Calls", justify="right")
    table.add_column("Input tokens", justify="right")
    table.add_column("Output tokens", justify="right")
    table.add_column("Cost (USD)", justify="right", style="bold green")
    for model, stats in sorted(by_model.items(), key=lambda kv: -kv[1]["cost"]):
        table.add_row(
            model,
            f"{int(stats['calls']):,}",
            f"{int(stats['in']):,}",
            f"{int(stats['out']):,}",
            f"${stats['cost']:.4f}",
        )

    console.print(table)
    console.print(f"\n[bold]Total: ${total_cost:.4f}[/bold] over last {days} days")
    console.print(
        "\n[dim]Pay less per token: https://claudexia.tech/#pricing[/dim]"
    )


@main.command()
def models() -> None:
    """List supported models with default pricing."""
    table = Table(title="Default per-million-token pricing (USD)")
    table.add_column("Model", style="cyan")
    table.add_column("Input / 1M", justify="right")
    table.add_column("Output / 1M", justify="right")
    for model, p in DEFAULT_PRICING.items():
        table.add_row(model, f"${p.input_per_million:.2f}", f"${p.output_per_million:.2f}")
    console.print(table)
    console.print(
        "\n[dim]Live Claudexia rates: https://claudexia.tech/#pricing[/dim]"
    )


if __name__ == "__main__":
    main()
