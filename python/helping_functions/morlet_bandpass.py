import numpy as np


def morlet_bandpass(x, f_bpm):
    """Band-pass x around f_bpm with the real part of a complex Morlet
    wavelet (cmorwavf(-4, 4, N, 1, f/60)) and MATLAB conv(.., 'same')."""
    x = np.asarray(x, float)
    n = len(x)
    t = np.linspace(-4, 4, n)
    psi = np.pi ** -0.5 * np.cos(2 * np.pi * f_bpm / 60 * t) * np.exp(-t ** 2)
    full = np.convolve(psi, x)
    return full[n // 2: n // 2 + n]
