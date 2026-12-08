"""Step 4: physical models that turn a frequency into a tension, plus the tension-meter calibration.

All functions use SI units: length and diameter in metres, frequency in Hz, tension in newtons.
"""
import numpy as np

import config


def mu(d):
    """Mass per metre of a round spoke (kg/m)."""
    return config.RHO * np.pi * d * d / 4


def bending_term(L, d):
    """EI (pi/L)^2 in newtons: the stiffness correction of a simply supported beam."""
    inertia = np.pi * d ** 4 / 64
    return config.E * inertia * (np.pi / L) ** 2


def t_string(f, L, d):
    """Ideal vibrating string: T = 4 mu L^2 f^2."""
    return 4 * mu(d) * L * L * f * f


def t_pinned(f, L, d):
    """Euler-Bernoulli beam with simply supported ends: T = 4 mu L^2 f^2 - EI (pi/L)^2."""
    return t_string(f, L, d) - bending_term(L, d)


def t_clamped(f, L, d, iters=100):
    """Stiff string with clamped ends (Fletcher 1964), solved for T by bisection."""
    m, K = mu(d), bending_term(L, d)

    def freq(T):
        b = K / T
        return np.sqrt(T / m) / (2 * L) * np.sqrt(1 + b) * (1 + 2 * np.sqrt(b) / np.pi + 4 * b / np.pi ** 2)

    lo, hi = 1.0, t_string(f, L, d)
    for _ in range(iters):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if freq(mid) > f else (mid, hi)
    return (lo + hi) / 2


def f_for_tension(t_kgf, L, d):
    """Inverse of the string model, used for the f0 search band."""
    return np.sqrt(t_kgf * config.G / mu(d)) / (2 * L)


def meter_kgf(x_mm):
    """Tension-meter dial reading (mm) -> reference tension (kgf)."""
    a, b, c = config.METER_COEF
    return a * x_mm ** 2 + b * x_mm + c
