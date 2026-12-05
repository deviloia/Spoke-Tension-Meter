"""Step 3: estimate the fundamental frequency f0 of one clip.

FFT peak in the physically plausible band -> parabolic interpolation -> octave check -> YIN cross-check.
This mirrors the app (FftPitch + YinPitch) in a compact form.
"""
import numpy as np

import config
import physics

N_FFT_F0 = 65536            # zero padding: 0.67 Hz per bin at 44.1 kHz


def spectrum(clip, fs):
    seg = (clip - clip.mean()) * np.hanning(len(clip))
    mag = np.abs(np.fft.rfft(seg, N_FFT_F0))
    return mag, np.fft.rfftfreq(N_FFT_F0, 1 / fs)


def interp_peak(mag, k):
    """Parabolic interpolation on the log magnitude: fractional bin of the true peak."""
    a, b, c = np.log(mag[k - 1:k + 2] + 1e-20)
    den = a - 2 * b + c
    return k + (0.5 * (a - c) / den if abs(den) > 1e-12 else 0.0)


def yin(clip, fs, f_lo, f_hi, threshold=0.15):
    """YIN (de Cheveigne & Kawahara 2002): period from the cumulative-mean-normalised difference."""
    x = clip[:4096] - clip[:4096].mean()
    t_min, t_max = int(fs / f_hi), min(len(x) // 2 - 1, int(fs / f_lo) + 1)
    w = len(x) - t_max
    d = np.array([np.sum((x[:w] - x[t:t + w]) ** 2) for t in range(t_max + 1)])
    cmnd = np.ones_like(d)
    cmnd[1:] = d[1:] * np.arange(1, len(d)) / np.maximum(np.cumsum(d[1:]), 1e-20)
    below = np.flatnonzero(cmnd[t_min:] < threshold)
    if below.size:
        t = t_min + below[0]
        while t + 1 <= t_max and cmnd[t + 1] < cmnd[t]:
            t += 1
    else:
        # nothing under the threshold: take the deepest dip, as the app's YinPitch does
        t = t_min + int(np.argmin(cmnd[t_min:t_max + 1]))
        if cmnd[t] > 0.5:
            return np.nan
    if t >= t_max:
        return fs / t
    a, b, c = cmnd[t - 1:t + 2]
    den = a - 2 * b + c
    t = t + (0.5 * (a - c) / den if abs(den) > 1e-12 else 0.0)
    return fs / t


def estimate(clip, L, d, fs=config.SAMPLE_RATE):
    """Return dict(f0, prominence_db, yin_f0, agree)."""
    f_lo = physics.f_for_tension(config.T_MIN_KGF, L, d)
    f_hi = physics.f_for_tension(config.T_MAX_KGF, L, d)
    mag, freqs = spectrum(clip, fs)
    band = np.flatnonzero((freqs >= f_lo) & (freqs <= f_hi))
    k = band[np.argmax(mag[band])]
    # octave check: a clear peak at half the frequency (still plausible) is the real fundamental
    h = k // 2
    w = slice(max(h - 8, 1), h + 9)
    kh = w.start + int(np.argmax(mag[w]))
    if freqs[kh] >= 0.9 * f_lo and mag[kh] >= 0.1 * mag[k]:
        k = kh
    f0 = interp_peak(mag, k) * fs / N_FFT_F0
    prom = 20 * np.log10(mag[k] / (np.median(mag[band]) + 1e-12))
    fy = yin(clip, fs, 0.5 * f_lo, 1.1 * f_hi)
    agree = bool(np.isfinite(fy) and abs(fy - f0) / f0 < 0.02)
    return dict(f0=f0, prominence_db=prom, yin_f0=fy, agree=agree)
