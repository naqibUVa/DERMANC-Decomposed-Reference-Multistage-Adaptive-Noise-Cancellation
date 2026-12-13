import numpy as np

from .extract_frame import extract_frame
from .find_hr_peaks import find_hr_peaks
from .decompose_vmd import decompose_vmd
from .decompose_emd import decompose_emd
from .morlet_bandpass import morlet_bandpass
from .lms_step_params import lms_step_params
from .lms_filter import lms_filter


def _autocorr(x):
    return np.convolve(x, x[::-1])          # xcorr(x, x)


def process_frame(sig, i, last_hr, cfg):
    """Frame selection + DERMANC denoising + candidate HR peaks for window i.

    cfg['method']: 'vmd'  -> V-DERMANC (paper Case IV)
                   'emd'  -> E-DERMANC (Case III)
                   'manc' -> raw X, Y, Z channels as references (Case II)
                   'anc'  -> mean of X, Y, Z as single reference (Case I)
    cfg['level'] : 'adaptive' (paper) or a forced 'soft'/'moderate'/'hard'.

    Returns (e3: 3 candidate peaks in BPM, noises: dominant MA frequencies in
    BPM, energy: accelerometer energy of the frame, noisy: bool).
    """
    factor, nfft = cfg["factor"], cfg["nfft"]
    fs = 125 / factor
    P, Q, X, Y, Z, N = extract_frame(sig, i, factor)
    energy = np.sum(np.diff(N) ** 2)
    noisy = energy > cfg["energy_thr"] and i > 0
    method = cfg["method"]
    noises = []
    if noisy:
        if method == "emd":
            e = (P - P.mean()) / P.std(ddof=1) + (Q - Q.mean()) / Q.std(ddof=1)
        else:
            e = P / np.sum(P ** 2) + Q / np.sum(Q ** 2)
        channels = [(X + Y + Z) / 3] if method == "anc" else [X, Y, Z]
        for ch in channels:
            if method == "vmd":
                modes = decompose_vmd(ch, cfg["vmd_alpha"], cfg["vmd_tau"],
                                      cfg["vmd_K"], cfg["vmd_tol"])
            elif method == "emd":
                dither = np.mod(np.arange(1, len(ch) + 1) * 0.6180339887498949, 1)
                modes = decompose_emd(ch / ch.max() + 1e-3 * dither, cfg["emd_max_imf"])
            else:
                modes = ch[None, :]
            for u in modes:
                f_mode = find_hr_peaks(u, nfft, fs)[0]
                noises.append(f_mode)
                e = e / e.max()
                if 60 < f_mode < 210:
                    mu, M = lms_step_params(last_hr, f_mode, fs, factor, cfg["level"])
                    out = lms_filter(u / u.max(), e, M, mu)
                    if np.all(np.isfinite(out)):       # skip a diverged stage
                        e = out
        e = _autocorr(_autocorr(e))
    else:
        e = P + Q
        if i > 0 and (method == "emd" or 60 < last_hr < 210):
            e = morlet_bandpass(e, last_hr)
        if method == "emd":
            e = _autocorr(_autocorr(e))
    return find_hr_peaks(e, nfft, fs), np.array(noises), energy, noisy
