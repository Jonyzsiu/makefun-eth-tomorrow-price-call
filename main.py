#!/usr/bin/env python3
"""ETH tomorrow: sharpest price call.

Prints one line: the predicted lowest ETH/USD price over the next
24 hours, with the level that would prove the call wrong.

Method (deterministic; all inputs are fixed constants below, fetched
from CoinGecko's ETH/USD hourly chart at 2026-12-09T02:53Z):

    predicted_low = low_24h - 0.5 * (high_24h - low_24h)

The call breaks below the 24h low by half the 24h range, on the view
that the slide from the 48h high is still running. The line is only
valid while the price stays below the 24h high; above it, the call
is wrong.

No network access, no arguments, no randomness: the same run always
prints the same line.
"""

import re
import sys

# CoinGecko ETH/USD hourly prices (market_chart, days=2, interval=hourly),
# fetched 2026-12-09T02:53Z. Last hourly close $1,417.81; the 24h low
# was hit 2026-12-08T17:00Z, the 24h high 2026-12-08T12:00Z, and the
# 48h high 2026-12-07T09:00Z.
CURRENT_PRICE = 1417.813785046438
LOW_24H = 1409.1108554603186
HIGH_24H = 1457.499948428126
HIGH_48H = 1503.4577565218272

LINE_RE = re.compile(
    r"^\$(\d{1,3}(?:,\d{3})*\.\d{2}): ETH's lowest in the next 24 hours, "
    r"breaking the \$(\d{1,3}(?:,\d{3})*\.\d{2}) floor as the slide from "
    r"\$(\d{1,3}(?:,\d{3})*\.\d{2}) keeps running; "
    r"above \$(\d{1,3}(?:,\d{3})*\.\d{2}) the call is wrong\.$"
)


def predict_low(low_24h: float, high_24h: float) -> float:
    """Lowest ETH price expected in the next 24 hours."""
    return low_24h - 0.5 * (high_24h - low_24h)


def build_line(prediction: float, low_24h: float,
               high_24h: float, high_48h: float) -> str:
    """Format the one-line price call."""
    return (
        f"${prediction:,.2f}: ETH's lowest in the next 24 hours, "
        f"breaking the ${low_24h:,.2f} floor as the slide from "
        f"${high_48h:,.2f} keeps running; "
        f"above ${high_24h:,.2f} the call is wrong."
    )


def validate(line: str, prediction: float, low_24h: float,
             high_24h: float, high_48h: float) -> None:
    """Check the line's shape, length gate (1-240 chars) and numbers."""
    if not 1 <= len(line) <= 240:
        raise ValueError(f"line is {len(line)} chars, outside 1-240")
    match = LINE_RE.match(line)
    if match is None:
        raise ValueError("line does not match the required format")
    shown = [float(group.replace(",", "")) for group in match.groups()]
    expected = [prediction, low_24h, high_48h, high_24h]
    for got, want in zip(shown, expected):
        if abs(got - want) >= 0.005:
            raise ValueError(f"shown ${got:,.2f} != computed ${want:,.2f}")
    if not prediction < low_24h < high_24h:
        raise ValueError("prediction must sit below the 24h low")
    if not high_48h > high_24h:
        raise ValueError("48h high must sit above the 24h high")


def main() -> int:
    prediction = predict_low(LOW_24H, HIGH_24H)
    line = build_line(prediction, LOW_24H, HIGH_24H, HIGH_48H)
    validate(line, prediction, LOW_24H, HIGH_24H, HIGH_48H)
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
