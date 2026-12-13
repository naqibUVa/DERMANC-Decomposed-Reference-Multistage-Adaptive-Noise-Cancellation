import numpy as np

WIN, STEP = 1000, 250        # 8-s window, 2-s shift at 125 Hz


def extract_frame(sig, i, factor):
    """Window i (0-based) of a recording, down-sampled by `factor`.

    PPG and accelerometer channels are mean-removed and max-normalised.
    N is the (mean-removed, un-normalised) sum of the three acc. axes,
    used for the frame energy.
    """
    a = i * STEP
    rows = [np.asarray(r[a:a + WIN], float)[::factor] for r in sig[-5:]]
    P, Q, X, Y, Z = [(r - r.mean()) / (r - r.mean()).max() for r in rows]
    N = rows[2] + rows[3] + rows[4]
    return P, Q, X, Y, Z, N - N.mean()
