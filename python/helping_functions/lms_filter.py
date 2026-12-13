import numpy as np


def lms_filter(ref, d, M, mu):
    """LMS adaptive noise canceller (dsp.LMSFilter / adaptfilt.lms):
    M taps, step mu, zero initial weights. Returns the error e = d - y,
    i.e. the noise-cancelled signal."""
    ref = np.asarray(ref, float)
    d = np.asarray(d, float)
    w = np.zeros(M)
    buf = np.concatenate((np.zeros(M - 1), ref))
    e = np.empty(len(d))
    for k in range(len(d)):
        u = buf[k:k + M][::-1]
        e[k] = d[k] - w @ u
        w += mu * e[k] * u
    return e
