import numpy as np


def welch_psd(x, win_len, noverlap, nfft, fs):
    """One-sided Welch PSD with a symmetric Hamming window (same as MATLAB
    pwelch(x, win_len, noverlap, nfft, fs)). Returns (pxx, f)."""
    x = np.asarray(x, float)
    n = np.arange(win_len)
    w = 0.54 - 0.46 * np.cos(2 * np.pi * n / (win_len - 1))
    step = win_len - noverlap
    n_seg = (len(x) - noverlap) // step
    acc = np.zeros(nfft)
    for s in range(n_seg):
        seg = x[s * step: s * step + win_len] * w
        acc += np.abs(np.fft.fft(seg, nfft)) ** 2
    pxx = acc / n_seg / (fs * np.sum(w ** 2))
    pxx = pxx[:nfft // 2 + 1]
    pxx[1:nfft // 2] *= 2
    f = np.arange(nfft // 2 + 1) * fs / nfft
    return pxx, f
