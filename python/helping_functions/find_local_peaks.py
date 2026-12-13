import numpy as np


def find_local_peaks(y, min_height, min_distance, npeaks):
    """Peak picking with MATLAB findpeaks semantics for the options
    'MinPeakHeight', 'MinPeakDistance', 'SortStr','descend', 'NPeaks'.

    Returns 0-based indices of the peaks, highest first.
    """
    y = np.asarray(y, float)
    # local maxima (first sample of a plateau; end points excluded)
    yt = np.concatenate(([np.nan], y, [np.nan]))
    keep = [0]
    for k in range(1, len(yt)):
        if not (yt[k] == yt[k - 1] or (np.isnan(yt[k]) and np.isnan(yt[k - 1]))):
            keep.append(k)
    keep = np.array(keep)
    with np.errstate(invalid="ignore"):
        s = np.sign(np.diff(yt[keep]))
        imax = 1 + np.nonzero(np.diff(s) < 0)[0]
    pk = keep[imax] - 1
    pk = pk[y[pk] > min_height]
    # remove smaller peaks closer than min_distance to a larger one
    order = pk[np.argsort(-y[pk], kind="stable")]
    dead = np.zeros(len(order), bool)
    for k in range(len(order)):
        if not dead[k]:
            dead |= np.abs(order - order[k]) <= min_distance
            dead[k] = False
    pk = np.sort(order[~dead])
    pk = pk[np.argsort(-y[pk], kind="stable")]
    return pk[:npeaks]
