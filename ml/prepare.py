"""Runs steps 1-4 once and returns one table: f0 and physics tensions per recording."""
import numpy as np

import config
import f0 as f0mod
import physics
from load_dataset import load, report
from segment import cut_clip


def prepare(data_dir, wheel=None, environment=None, limit=None):
    df = load(data_dir, wheel=wheel, environment=environment)
    if limit:
        df = df.head(limit).reset_index(drop=True)
    report(df)

    rows = []
    for r in df.itertuples():
        L, d = r.spoke_length_mm / 1000, r.spoke_diameter_mm / 1000
        clip, _ = cut_clip(r.audio)
        est = f0mod.estimate(clip, L, d)
        f = est["f0"]
        rows.append(dict(
            **est,
            T_string=physics.t_string(f, L, d) / config.G,
            T_pinned=physics.t_pinned(f, L, d) / config.G,
            T_clamped=physics.t_clamped(f, L, d) / config.G,
        ))
    for key in rows[0]:
        df[key] = [row[key] for row in rows]
    print(f"f0 found for {np.isfinite(df.f0).sum()} clips; FFT and YIN agree on {int(df.agree.sum())}")
    return df.drop(columns=["audio"])
