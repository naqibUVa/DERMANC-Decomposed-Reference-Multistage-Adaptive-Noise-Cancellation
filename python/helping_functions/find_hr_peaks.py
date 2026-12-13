import numpy as np

from .welch_psd import welch_psd
from .find_local_peaks import find_local_peaks


def _round(v):                       # MATLAB round (halves away from zero)
    return int(np.floor(v + 0.5))


def find_hr_peaks(x, nfft, fs):
    """Candidate HR peaks (BPM) in 1-3 Hz of the Welch spectrum of x.

    Returns three values ordered by peak height (0 where no peak; two peaks
    are searched, as in the paper's code, so the third is always 0).
    """
    L = len(x)
    pxx, f = welch_psd(x, _round(L / 2), _round(0.4 * L), nfft, fs)
    lo, hi = _round(nfft * 1 / fs), _round(nfft * 3 / fs)
    band = np.zeros(hi)
    band[lo - 1:hi] = pxx[lo - 1:hi]
    p3 = np.zeros(3)
    if band.max() <= 0:
        return p3
    loc = find_local_peaks(band / band.max(), 0.02, 5, 2)
    p3[:len(loc)] = f[loc] * 60
    return p3
