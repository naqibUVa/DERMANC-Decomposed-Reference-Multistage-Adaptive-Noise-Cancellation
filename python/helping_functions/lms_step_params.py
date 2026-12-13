import numpy as np


def lms_step_params(last_hr, f_noise, fs, factor, level="adaptive"):
    """Step size and filter length of the LMS stage (three-level denoising).

    gap = |previous HR - dominant frequency of the reference mode| (BPM)
      soft      gap <  5 BPM : mu = factor^2 * 1.6e-5          , M = fs
      moderate  gap < 30 BPM : mu = 0.25 * gap * factor^2*1.6e-5, M = fs
      hard      otherwise    : mu = 7.5 * factor^2 * 1.6e-5    , M = 2 fs
    level = 'soft' | 'moderate' | 'hard' forces one level for every stage
    (paper Fig. 11); a forced moderate level uses mu = 0.0012 (paper, Sec. IV-B),
    i.e. gap = 12 BPM.
    """
    base = factor ** 2 * 1.6e-5
    m = int(np.floor(fs))
    gap = abs(last_hr - f_noise)
    if level == "adaptive":
        level = "soft" if gap < 5 else ("moderate" if gap < 30 else "hard")
    elif level == "moderate":
        gap = 12.0
    if level == "soft":
        return base, m
    if level == "moderate":
        return 0.25 * gap * base, m
    return 7.5 * base, 2 * m
