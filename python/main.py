#!/usr/bin/env python3
"""DERMANC -- heart-rate estimation from wrist PPG (IEEE Access 2022).

Runs the method on the 12 training recordings in ../Dataset and reports the
paper's metrics (AAE, AAEP, LOA, PCC).

    python main.py                       # V-DERMANC (paper Case IV)
    python main.py --case emd            # E-DERMANC (Case III)
    python main.py --case all            # every case of Table 2 and Fig. 11

Cases
    vmd       V-DERMANC, adaptive soft/moderate/hard LMS      (Table 2, Case IV)
    emd       E-DERMANC                                        (Table 2, Case III)
    manc      raw X, Y, Z accelerometer channels as references (Table 2, Case II)
    anc       mean of the 3 accelerometer channels as reference(Table 2, Case I)
    soft / moderate / hard   V-DERMANC with one forced LMS level (Fig. 11)

Results (git-ignored) go to ../results/python/<case>_*.csv|json|png.
"""
import argparse
import csv
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from helping_functions import (load_recording, process_frame,
                               tracking_and_verification, compute_metrics,
                               plot_results)

ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
PARAMS = dict(
    factor=5,            # 125 Hz -> 25 Hz
    nfft=4096,           # FFT length of the periodograms
    energy_thr=10.0,     # frame selection: sum(diff(x+y+z)^2) > energy_thr
    vmd_K=3, vmd_alpha=500, vmd_tau=0.5, vmd_tol=1.0,
    emd_max_imf=4,
    level="adaptive",
)
CASES = {
    "vmd": dict(method="vmd"),
    "emd": dict(method="emd"),
    "manc": dict(method="manc"),
    "anc": dict(method="anc"),
    "soft": dict(method="vmd", level="soft"),
    "moderate": dict(method="vmd", level="moderate"),
    "hard": dict(method="vmd", level="hard"),
}


def estimate_hr(sig, n_windows, cfg):
    """Frame-by-frame HR estimation of one recording."""
    est = np.zeros(n_windows)
    energy = np.zeros(n_windows)
    TR, pk1 = [0.0], []
    for i in range(n_windows):
        last_hr = est[i - 1] if i > 0 else 0.0
        e3, noises, energy[i], _ = process_frame(sig, i, last_hr, cfg)
        noises = np.sort(noises)
        noises = noises[noises >= 60]
        denn = energy[i] / energy[i - 3] if i > 2 else 0.0
        est[i], TR, p1 = tracking_and_verification(i, e3, noises, denn, est, TR, pk1)
        pk1.append(p1)
    return est


def _run_one(args):
    k, cfg, dataset = args
    sig, bpm = load_recording(dataset, k)
    t0 = time.time()
    est = estimate_hr(sig, len(bpm), cfg)
    return k, est, bpm, 1000 * (time.time() - t0) / len(bpm)


def run_case(name, dataset, out, workers, plots):
    cfg = dict(PARAMS, **CASES[name])
    jobs = [(k, cfg, dataset) for k in range(1, 13)]
    with Pool(workers) as pool:
        res = pool.map(_run_one, jobs)
    per, summ = compute_metrics([r[1] for r in res], [r[2] for r in res])
    summ["ms_per_window"] = float(np.mean([r[3] for r in res]))
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{name}_estimates.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["subject", "window", "true_bpm", "est_bpm"])
        for k, est, bpm, _ in res:
            for j in range(len(bpm)):
                w.writerow([k, j + 1, f"{bpm[j]:.4f}", f"{est[j]:.4f}"])
    with open(out / f"{name}_per_subject.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["subject", "AAE", "AAEP", "SD"])
        for (k, *_), p in zip(res, per):
            w.writerow([k, f"{p['AAE']:.4f}", f"{p['AAEP']:.4f}", f"{p['SD']:.4f}"])
    (out / f"{name}_summary.json").write_text(json.dumps(
        dict(summ, per_subject_AAE=[p["AAE"] for p in per],
             per_subject_AAEP=[p["AAEP"] for p in per]), indent=2))
    print(f"{name:9s} AAE {summ['AAE']:.2f}  AAEP {summ['AAEP']:.2f}  "
          f"LOA [{summ['LOA'][0]:.2f}, {summ['LOA'][1]:.2f}]  PCC {summ['PCC']:.4f}  | "
          + " ".join(f"{p['AAE']:.2f}" for p in per))
    if plots:
        plot_results(np.concatenate([r[1] for r in res]), np.concatenate([r[2] for r in res]),
                     summ["LOA"], f"{name} (Python)", out / f"{name}_pearson_bland_altman.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", default="vmd", choices=list(CASES) + ["all"])
    ap.add_argument("--dataset", default=str(ROOT / "Dataset"))
    ap.add_argument("--out", default=str(ROOT / "results" / "python"))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--no-plots", action="store_true")
    a = ap.parse_args()
    for name in (CASES if a.case == "all" else [a.case]):
        run_case(name, a.dataset, Path(a.out), a.workers, not a.no_plots)


if __name__ == "__main__":
    main()
