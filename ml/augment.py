"""Step 8: create extra training clips without changing the answer.

Pitch shifting is NOT used: pitch is the tension information, so shifting it would make the label wrong.
Volume changes are also pointless because every spectrogram is standardised.
"""
import numpy as np

import config


def add_noise(clip, rng, snr_db=(20, 40)):
    snr = rng.uniform(*snr_db)
    p = np.mean(clip ** 2) + 1e-12
    return clip + rng.normal(0, np.sqrt(p / 10 ** (snr / 10)), clip.shape).astype(np.float32)


def time_shift(clip, rng, max_s=0.010):
    n = int(rng.uniform(-max_s, max_s) * config.SAMPLE_RATE)
    return np.roll(clip, n) if n else clip


def make_copies(clip, rng, copies=config.AUG_COPIES):
    return [add_noise(time_shift(clip, rng), rng) for _ in range(copies)]
