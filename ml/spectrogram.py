"""Step 5: turn a clip into the 2-D image the CNN looks at.

Rows = frequency (100-2000 Hz), columns = time (0-0.5 s), values = log magnitude.
Each image is standardised on its own so the network cannot use loudness (tap force, phone distance).
"""
import numpy as np

import config


def log_spectrogram(clip, fs=config.SAMPLE_RATE):
    win = np.hanning(config.N_FFT)
    n_cols = 1 + (len(clip) - config.N_FFT) // config.HOP
    frames = np.stack([clip[i * config.HOP:i * config.HOP + config.N_FFT] * win for i in range(n_cols)])
    mag = np.abs(np.fft.rfft(frames, axis=1)).T                      # (freq, time)
    freqs = np.fft.rfftfreq(config.N_FFT, 1 / fs)
    keep = (freqs >= config.F_LO) & (freqs <= config.F_HI)
    s = 20 * np.log10(mag[keep] + 1e-8)                              # decibels
    return ((s - s.mean()) / (s.std() + 1e-8)).astype(np.float32)    # per-image standardisation
