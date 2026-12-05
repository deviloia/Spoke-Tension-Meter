"""Step 6: baseline without any learning - the three physics models against the tension meter.

Usage: python eval_physics.py DATA_DIR [--wheel front] [--environment quiet] [--limit 50]
Writes outputs/physics_metrics.csv and outputs/physics_scatter.png.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from metrics import agreement
from prepare import prepare

MODELS = ["T_string", "T_pinned", "T_clamped"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("--wheel")
    ap.add_argument("--environment")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default="outputs")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)

    df = prepare(a.data_dir, a.wheel, a.environment, a.limit)
    table = pd.DataFrame({m: agreement(df[m], df.tension_kgf) for m in MODELS}).T
    print(table.round(2).to_string())
    table.to_csv(out / "physics_metrics.csv")

    fig, ax = plt.subplots(figsize=(6, 5), dpi=150)
    for m, c in zip(MODELS, ["#d9822b", "#0f6c85", "#7a5195"]):
        ax.scatter(df.tension_kgf, df[m], s=14, c=c, label=m.replace("T_", ""))
    lim = [df.tension_kgf.min() * 0.8, df[MODELS].max().max() * 1.05]
    ax.plot(lim, lim, "k--", lw=1, label="y = x (perfect)")
    ax.set_xlabel("Tension meter (kgf)")
    ax.set_ylabel("Physics model (kgf)")
    ax.legend()
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(out / "physics_scatter.png")


if __name__ == "__main__":
    main()
