import numpy as np


def tracking_and_verification(i, e3, noises, denn, lastf, TR, pk1):
    """Choose the HR of window i (0-based) from three candidate peaks.

    1. Peak-priority resolution (paper Algorithm 1, delta_f = 2 BPM): a peak
       within 2 BPM of a motion-artifact frequency loses priority.
    2. Verification against the previous HR (Delta1 = 15 BPM, 25 BPM when the
       energy rises sharply; Delta2 = 7 BPM).
    3. Trend tracking (beta = 0.8) and the three-consecutive-peaks rule.

    lastf : HR estimates of the previous windows
    TR    : trend values (list, updated in place and returned)
    pk1   : first-priority peaks of the previous windows
    denn  : energy(i) / energy(i-3), 0 for the first windows
    Returns (fout, TR, peak1).
    """
    e3 = np.array(e3, float)
    noises = np.asarray(noises, float)
    it = i + 1
    near = lambda f: np.any(np.abs(f - noises) < 2)
    inb = lambda f: 60 < f < 210
    lf = lastf[i - 1] if i > 0 else np.nan
    while len(TR) <= i:
        TR.append(0.0)

    # --- 1. peak priority (Algorithm 1) -----------------------------------
    if near(e3[0]) and inb(e3[0]):
        if near(e3[1]) and inb(e3[1]):
            if near(e3[2]) and inb(e3[2]):
                e3 = np.array([0.0, e3[0], e3[1]])
            else:
                e3 = np.array([e3[2], e3[0], e3[1]])
        else:
            e3[[0, 1]] = e3[[1, 0]]
    if it > 3 and denn > 2:
        for k in range(3):
            if near(e3[k]):
                e3[k] = 0.0

    # --- initial choice ----------------------------------------------------
    if denn < 2:
        cand = [f for f in e3 if inb(f)]
        fout = cand[0] if cand else lf
    elif inb(e3[0]) and e3[0] > lf:
        fout = e3[0]
    elif inb(e3[1]) and e3[1] > lf:
        fout = e3[1]
    else:
        k = int(np.argmin(np.abs(e3 - lf)))
        fout = e3[0] if (k == 0 and abs(e3[0] - lf) < 10) else lf
    peak1 = e3[0]

    if it > 1:
        # --- 2. verification -----------------------------------------------
        k = int(np.argmin(np.abs(e3 - lf))) if denn < 20 else -1
        if denn < 20:
            fout = e3[k]
        tol1 = 25 if denn > 2 else 15
        prop = 0
        if abs(fout - lf) > tol1 or fout < 60 or fout > 200:
            fout = lf
        elif k == 0:
            prop = 1
        elif abs(abs(e3[0] - lf) - abs(fout - lf)) < 5:
            fout = e3[0]
        elif abs(fout - lf) < 7:
            prop = 2
        elif abs(fout - lf) > 7 and abs(e3[0] - lf) < tol1:
            fout, prop = e3[0], 1
        elif abs(fout - lf) > 7 and abs(e3[0] - lf) > tol1:
            fout = lf

        # --- 3. trend tracking ---------------------------------------------
        TR[i] = 0.8 * (fout - lf) + 0.2 * (TR[i - 1] - TR[i - 2]) if it > 2 else 0.0
        if denn < 20:
            d = abs(fout - lf)
            if TR[i - 1] == 0:
                if d > 10:
                    fout = lf + 5 * np.sign(fout - lf)
            elif d > abs(2 * TR[i - 1]) and d > 5:
                fout = lf + TR[i]
            elif not (d < abs(2 * TR[i - 1]) or d < 5):
                fout = lf

        # three consecutive, consistent first peaks -> follow them
        if fout != e3[0] and it > 3 and prop != 1:
            pkk = np.array(list(pk1[i - 2:i]) + [peak1])
            dp = np.abs(np.diff(pkk))
            if np.all(pkk != 0) and np.std(dp, ddof=1) < 3 and dp.mean() < 5 \
                    and 0.7 * lf < e3[0] < 1.9 * lf:
                fout = e3[0]
                for k in range(i + 1):
                    TR[k] = 0.0
    else:
        for k in range(i + 1):
            TR[k] = 0.0
    return float(fout), TR, float(peak1)
