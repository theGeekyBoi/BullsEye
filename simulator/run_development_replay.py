"""Replay one development forecast file produced by fusion.replay_inputs."""

import argparse
import json
import math
from numbers import Integral, Real
from pathlib import Path

from bullseye_sim import load_config, run_simulation
from bullseye_sim.io import load_predictions, load_prices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("config.yaml"))
    parser.add_argument("--start", default="2021-01-11")
    parser.add_argument("--end", default="2021-12-31")
    args = parser.parse_args()
    if not (args.start.startswith("2021-") and args.end.startswith("2021-")):
        parser.error("This replay command is for 2021 development dates")

    predictions = load_predictions(args.inputs / "sim_predictions.csv")
    prices = load_prices(args.inputs / "sim_daily_prices.csv")
    result = run_simulation(
        predictions, prices, load_config(args.config), start=args.start, end=args.end
    )

    args.output.mkdir(parents=True, exist_ok=True)
    result.trades.to_csv(args.output / "trades.csv", index=False)
    result.daily.to_csv(args.output / "daily.csv", index=False)
    metrics = {}
    for key, value in result.metrics.items():
        if isinstance(value, Integral):
            value = int(value)
        elif isinstance(value, Real):
            value = float(value) if math.isfinite(value) else None
        metrics[key] = value
    (args.output / "metrics.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
