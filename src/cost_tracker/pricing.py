"""Per-million-token pricing snapshots.

USD per 1M tokens. Prices are conservative defaults — pass --pricing-file
to override with your provider's current rates.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelPrice:
    input_per_million: float
    output_per_million: float


# Default pricing (USD per 1M tokens)
DEFAULT_PRICING: dict[str, ModelPrice] = {
    "claude-opus-4.7": ModelPrice(input_per_million=15.0, output_per_million=75.0),
    "claude-opus-4.6": ModelPrice(input_per_million=15.0, output_per_million=75.0),
    "claude-opus-4.5": ModelPrice(input_per_million=15.0, output_per_million=75.0),
    "claude-sonnet-4.6": ModelPrice(input_per_million=3.0, output_per_million=15.0),
    "claude-sonnet-4.5": ModelPrice(input_per_million=3.0, output_per_million=15.0),
    "claude-haiku-4.5": ModelPrice(input_per_million=1.0, output_per_million=5.0),
    "gpt-5.5": ModelPrice(input_per_million=10.0, output_per_million=30.0),
    "gpt-5.4": ModelPrice(input_per_million=10.0, output_per_million=30.0),
}


def cost_for(model: str, input_tokens: int, output_tokens: int,
             pricing: dict[str, ModelPrice] | None = None) -> float:
    """Compute USD cost for a single call."""
    pricing = pricing or DEFAULT_PRICING
    p = pricing.get(model)
    if p is None:
        # unknown model — assume sonnet pricing
        p = DEFAULT_PRICING["claude-sonnet-4.6"]
    return (
        (input_tokens / 1_000_000.0) * p.input_per_million
        + (output_tokens / 1_000_000.0) * p.output_per_million
    )
