import numpy as np
from scipy.interpolate import CubicSpline


def _extrema(h):
    d = np.diff(h)
    mx = np.nonzero((d[:-1] > 0) & (d[1:] <= 0))[0] + 1
    mn = np.nonzero((d[:-1] < 0) & (d[1:] >= 0))[0] + 1
    return mx, mn


def _envelope(idx, h):
    n = len(h)
    xs = np.unique(np.concatenate(([0], idx, [n - 1])))
    if len(xs) < 4:
        return np.interp(np.arange(n), xs, h[xs])
    return CubicSpline(xs, h[xs], bc_type="not-a-knot")(np.arange(n))


def decompose_emd(x, max_imf=4, sift_tol=0.2, max_sift=100):
    """Empirical mode decomposition with the defaults of MATLAB's emd():
    spline envelopes through the extrema and both end samples, Cauchy-type
    sift stop (0.2), at most `max_imf` IMFs, stop when the residual has
    <= 1 extremum or the energy ratio exceeds 20 dB. IMFs are rows."""
    x = np.asarray(x, float)
    r = x.copy()
    imfs = []
    for _ in range(max_imf):
        mx, mn = _extrema(r)
        if len(mx) + len(mn) <= 1:
            break
        if 10 * np.log10(np.sum(x ** 2) / max(np.sum(r ** 2), 1e-300)) > 20:
            break
        h = r.copy()
        for _ in range(max_sift):
            mx, mn = _extrema(h)
            if len(mx) < 2 or len(mn) < 2:
                break
            hn = h - (_envelope(mx, h) + _envelope(mn, h)) / 2
            sd = np.sum((h - hn) ** 2) / np.sum(h ** 2)
            h = hn
            if sd < sift_tol:
                break
        imfs.append(h)
        r = r - h
    return np.array(imfs)
