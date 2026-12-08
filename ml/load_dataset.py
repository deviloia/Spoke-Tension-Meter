"""Step 1: read the dataset exported by SpokeTension-CollectData (metadata.csv + audio/*.mp3).

Each row becomes one recording, resampled to config.SAMPLE_RATE, with data-quality flags.
"""
from math import gcd
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf
from scipy.signal import resample_poly

import config


def _resample(x, fs_in, fs_out):
    if fs_in == fs_out:
        return x
    g = gcd(fs_in, fs_out)
    return resample_poly(x, fs_out // g, fs_in // g)


def load(data_dir, wheel=None, environment=None):
    """Return a DataFrame with one row per recording and an `audio` column (float32, mono)."""
    root = Path(data_dir)
    meta = pd.read_csv(root / "metadata.csv")
    if wheel:
        meta = meta[meta.wheel_type == wheel]
    if environment:
        meta = meta[meta.environment == environment]
    meta = meta.sort_values("recorded_at").reset_index(drop=True)

    audio = []
    for path, fs in zip(meta.audio_file, meta.sample_rate_hz):
        x, fs_file = sf.read(root / path, dtype="float32")
        if x.ndim > 1:
            x = x.mean(axis=1)
        audio.append(_resample(x, fs_file, config.SAMPLE_RATE).astype(np.float32))
    meta["audio"] = audio

    lo, hi = config.METER_KGF_RANGE
    meta["outside_calibration"] = (meta.tension_kgf < lo) | (meta.tension_kgf > hi)
    return meta


def report(df):
    """Print the data-quality checks that matter for training."""
    print(f"recordings: {len(df)}")
    print(f"wheels: {df.wheel_type.value_counts().to_dict()}  lengths (mm): {sorted(df.spoke_length_mm.unique())}")
    print(f"tension: {df.tension_kgf.min():.1f}-{df.tension_kgf.max():.1f} kgf, "
          f"{int(df.outside_calibration.sum())} outside the meter calibration range {config.METER_KGF_RANGE}")
    if "spoke_label" in df and df.spoke_label.isna().all():
        print("WARNING: spoke_label is empty -> cannot tell which clips are the same spoke")


if __name__ == "__main__":
    import sys
    report(load(sys.argv[1]))
