# DERMANC: DEcomposed Reference Multistage Adaptive Noise Cancellation

Heart-rate estimation from wrist PPG during exercise, using mode-decomposed accelerometer signals as references for multistage adaptive noise cancellation.

Code for the paper

> M. T. F. Talukdar, N. S. Pathan, S. A. Fattah, M. Quamruzzaman, M. Saquib,
> **"Multistage adaptive noise cancellation scheme for heart rate estimation from PPG signal utilizing mode based decomposition of acceleration data,"**
> *IEEE Access*, vol. 10, pp. 59759–59771, 2022. doi: [10.1109/ACCESS.2022.3168742](https://doi.org/10.1109/ACCESS.2022.3168742)

This repository contains a slightly updated version of the code used for the paper: the original MATLAB scripts were cleaned up into a single main file with helper functions, and a Python implementation with the same structure and function names was added. Both implementations give identical heart-rate estimates in every window and reproduce the paper's results (see below).

## Method

For every 8-s window (2-s shift, down-sampled from 125 to 25 Hz):

1. **Frame selection.** A window is marked noisy when the accelerometer energy `sum(diff(x+y+z)^2)` exceeds a threshold. Only noisy windows are denoised.
2. **DERMANC.** Each accelerometer axis is decomposed with **VMD** (V-DERMANC) or **EMD** (E-DERMANC). Every mode whose dominant frequency lies in the HR band is amplitude-normalised and used as the reference of an LMS adaptive noise canceller. The stages are cascaded X → Y → Z.
3. **Three-level denoising.** The LMS step size and length depend on the gap between the mode frequency and the previous HR: soft (< 5 BPM), moderate (5–30 BPM) or hard (> 30 BPM).
4. **Spectral peaks and tracking.** Three candidate peaks come from Welch's periodogram. A peak lying on a motion-artifact frequency loses priority (Algorithm 1), and the HR is verified and tracked against the previous estimates.

## Repository layout

```
DERMANC-Decomposed-Reference-Multistage-Adaptive-Noise-Cancellation/
├── Dataset/                     training recordings go here (not included) -> Dataset/README.md
├── python/
│   ├── main.py                  entry point
│   ├── compare_with_paper.py    builds results/comparison_report.pdf
│   └── helping_functions/       one function per file (see table)
├── matlab/
│   ├── main.m                   entry point (MATLAB or GNU Octave, no toolbox needed)
│   └── helping_functions/       the same functions as .m files
├── results/                     outputs (git-ignored)
└── docs/
```

| Function (`.py` / `.m`) | Role |
|---|---|
| `load_recording` | load signal and ground-truth HR of training recording k |
| `extract_frame` | 8-s window, down-sampling, normalisation |
| `process_frame` | frame selection, DERMANC denoising, candidate HR peaks |
| `decompose_vmd` | variational mode decomposition |
| `decompose_emd` | empirical mode decomposition |
| `lms_step_params` | soft / moderate / hard LMS step size and length |
| `lms_filter` | LMS adaptive noise canceller |
| `morlet_bandpass` | Morlet band-pass around the previous HR (noise-free windows) |
| `welch_psd` | Welch periodogram |
| `find_local_peaks` | peak picking (findpeaks semantics) |
| `find_hr_peaks` | three candidate HR peaks in 1–3 Hz |
| `tracking_and_verification` | peak priority (Algorithm 1), verification and HR tracking |
| `compute_metrics` | AAE, AAEP, LOA, PCC |
| `plot_results` | Pearson and Bland–Altman plots (paper Fig. 10) |

## Results (12 training recordings)

| Case | Paper AAE | This code AAE (Python = MATLAB) | AAEP | LOA | PCC |
|---|---|---|---|---|---|
| **Case IV: V-DERMANC** | 0.95 | **0.93** | 0.74 (paper 0.76) | [−3.15, 3.00] (paper [−3.26, 3.04]) | 0.997 (paper 0.997) |
| **Case III: E-DERMANC** | 1.10 | **1.09** | 0.87 (paper 0.87) | [−4.19, 3.63] (paper [−4.08, 3.75]) | 0.996 (paper 0.994) |

V-DERMANC per subject (paper Table 1 in brackets): 1.08 (1.29), 1.19 (1.22), 0.64 (0.64), 0.86 (0.86), 0.71 (0.71), 0.88 (0.87), 0.65 (0.65), 0.57 (0.57), 0.44 (0.44), 2.09 (2.05), 1.15 (1.15), 0.98 (0.98).

<p align="center"><img src="docs/v_dermanc_fig10.png" width="760" alt="V-DERMANC Pearson and Bland-Altman plots"></p>

`main` can also run the other cases of the paper: `manc` (Case II), `anc` (Case I) and `soft` / `moderate` / `hard` (Fig. 11). The original code for these cases was not available, so they are rebuilt from the paper's description and do not match its numbers exactly. `python/compare_with_paper.py` writes a PDF that compares the Python results, the MATLAB results and every number in the paper.

E-DERMANC originally used MATLAB's built-in `emd()`. `decompose_emd` re-implements its documented defaults so that both languages give the same result.

## Usage

The dataset is not included in this repository. The experiments use the 12 training recordings of the IEEE Signal Processing Cup 2015 dataset introduced in the TROIKA paper (Zhang, Pi & Liu, *IEEE Trans. Biomed. Eng.*, 2015; citation below). Put its 24 `.mat` files in `Dataset/` (see [`Dataset/README.md`](Dataset/README.md)).

**Python**
```bash
pip install -r requirements.txt
cd python
python main.py                  # V-DERMANC
python main.py --case emd       # E-DERMANC
python main.py --case all       # all cases
```

**MATLAB / Octave**
```matlab
cd matlab
main                                          % V-DERMANC
CASES = {'vmd','emd','manc','anc','soft','moderate','hard'}; main
```

**Comparison report**: after running both `main` files with all cases,
```bash
cd python && python compare_with_paper.py     # -> results/comparison_report.pdf
```

Every parameter is set at the top of `main.py` / `main.m`: energy threshold, VMD `K`/`alpha`/`tau`/`tol` and the EMD IMF count.

## Citation

```bibtex
@article{talukdar2022multistage,
  title={Multistage adaptive noise cancellation scheme for heart rate estimation from PPG signal utilizing mode based decomposition of acceleration data},
  author={Talukdar, Md Toky Foysal and Pathan, Naqib Sad and Fattah, Shaikh Anowarul and Quamruzzaman, Muhammad and Saquib, Mohammad},
  journal={IEEE Access},
  volume={10},
  pages={59759--59771},
  year={2022},
  publisher={IEEE}
}
```

### Dataset

The IEEE Signal Processing Cup 2015 dataset was introduced with TROIKA. Please cite it when you use the data:

```bibtex
@article{zhang2014troika,
  title={TROIKA: A general framework for heart rate monitoring using wrist-type photoplethysmographic signals during intensive physical exercise},
  author={Zhang, Zhilin and Pi, Zhouyue and Liu, Benyuan},
  journal={IEEE Transactions on biomedical engineering},
  volume={62},
  number={2},
  pages={522--531},
  year={2014},
  publisher={IEEE}
}
```

## License

Copyright (c) 2022 Md Toky Foysal Talukdar, Naqib Sad Pathan.  
Licensed under the Creative Commons Attribution-NonCommercial 4.0 International Public License (CC BY-NC 4.0) — see [LICENSE](LICENSE).
