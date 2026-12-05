"""Runs steps 1-5 once and returns one table: clip, f0, physics tensions and spectrogram per recording."""
import numpy as np

import config
import f0 as f0mod
import physics
from load_dataset import load, report
from segment import cut_clip
from spectrogram import log_spectrogram


def prepare(data_dir, wheel=None, environment=None, limit=None):
    df = load(data_dir, wheel=wheel, environment=environment)
    if limit:
        df = df.head(limit).reset_index(drop=True)
    report(df)

    clips, rows = [], []
    for r in df.itertuples():
        L, d = r.spoke_length_mm / 1000, r.spoke_diameter_mm / 1000
        clip, _ = cut_clip(r.audio)
        est = f0mod.estimate(clip, L, d)
        f = est["f0"]
        clips.append(clip)
        rows.append(dict(
            **est,
            T_string=physics.t_string(f, L, d) / config.G,
            T_pinned=physics.t_pinned(f, L, d) / config.G,
            T_clamped=physics.t_clamped(f, L, d) / config.G,
        ))
    for key in rows[0]:
        df[key] = [row[key] for row in rows]
    df["clip"] = clips
    df["spec"] = [log_spectrogram(c) for c in clips]
    print(f"f0 found for {np.isfinite(df.f0).sum()} clips; FFT and YIN agree on {int(df.agree.sum())}")
    return df.drop(columns=["audio"])
