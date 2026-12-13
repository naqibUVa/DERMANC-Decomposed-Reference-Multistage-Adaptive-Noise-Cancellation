import numpy as np


def decompose_vmd(signal, alpha, tau, K, tol, max_iter=500):
    """Variational mode decomposition (Dragomiretskiy & Zosso, reference
    VMD.m with DC = 0, init = 1). Returns K modes as rows."""
    signal = np.asarray(signal, float)
    T0 = len(signal)
    h = T0 // 2
    f = np.concatenate((signal[:h][::-1], signal, signal[h:][::-1]))   # mirror
    T = len(f)
    freqs = np.arange(1, T + 1) / T - 0.5 - 1.0 / T
    f_hat_plus = np.fft.fftshift(np.fft.fft(f))
    f_hat_plus[:T // 2] = 0
    omega = 0.5 / K * np.arange(K)
    u_hat = np.zeros((K, T), complex)
    lam = np.zeros(T, complex)
    pos = slice(T // 2, T)
    eps = np.finfo(float).eps
    sum_uk = np.zeros(T, complex)
    u_diff, n = tol + eps, 1
    while u_diff > tol and n < max_iter:
        old = u_hat.copy()
        sum_uk = old[K - 1] + sum_uk - old[0]
        for k in range(K):
            if k > 0:
                sum_uk = u_hat[k - 1] + sum_uk - old[k]
            u_hat[k] = (f_hat_plus - sum_uk - lam / 2) / (1 + alpha * (freqs - omega[k]) ** 2)
            p = np.abs(u_hat[k, pos]) ** 2
            omega[k] = freqs[pos] @ p / p.sum()
        lam = lam + tau * (u_hat.sum(axis=0) - f_hat_plus)
        n += 1
        d = u_hat - old
        u_diff = abs(eps + (d * d).sum() / T)     # as in VMD.m: x*conj(x)'
    full = np.zeros((K, T), complex)
    full[:, T // 2:] = u_hat[:, T // 2:]
    full[:, 1:T // 2 + 1] = np.conj(u_hat[:, T // 2:])[:, ::-1]
    full[:, 0] = np.conj(full[:, -1])
    u = np.real(np.fft.ifft(np.fft.ifftshift(full, axes=1), axis=1))
    return u[:, T // 4: 3 * T // 4]
