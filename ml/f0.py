"""Step 3: estimate the fundamental frequency f0 of one clip with the FFT only.

FFT peak in the physically plausible band -> octave check -> parabolic interpolation.
No YIN cross-check: on the collected clips YIN agreed with the FFT on very few clips and often
locked onto f/3, so it is not used. The octave check covers the case YIN was meant to catch
(the FFT picking the 2nd harmonic).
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


def estimate(clip, L, d, fs=config.SAMPLE_RATE):
    """Return dict(f0, prominence_db)."""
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
    return dict(f0=f0, prominence_db=prom)
