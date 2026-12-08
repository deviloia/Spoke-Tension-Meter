"""Step 2: find the tap and cut a fixed-length clip of the ringing spoke.

Same onset rule as the app's TapDetector: the frame whose loudness jumps most steeply
compared with the frames just before it.
"""
import numpy as np

import config


def find_onset(x, hop=256, lookback=4, min_ratio=3.0):
    n = len(x) // hop
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    ratio = np.zeros(n)
    for i in range(lookback + 1, n):
        # compare with the loudest of frames i-5..i-2 (frame i-1 may already hold the attack)
        ratio[i] = rms[i] / (rms[i - lookback - 1:i - 1].max() + 1e-4)
    i = int(np.argmax(ratio))
    return (i - 1) * hop, float(ratio[i]), ratio[i] >= min_ratio


def cut_clip(x, fs=config.SAMPLE_RATE):
    """Return (clip, onset_sample). The clip starts after the impact click and is zero-padded if short."""
    onset, _, _ = find_onset(x)
    start = onset + int(config.SKIP_S * fs)
    length = int(config.CLIP_S * fs)
    clip = x[start:start + length]
    if len(clip) < length:
        clip = np.pad(clip, (0, length - len(clip)))
    return clip.astype(np.float32), onset
