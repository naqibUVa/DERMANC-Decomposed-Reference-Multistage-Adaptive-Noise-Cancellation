# Dataset

The data are **not** included in this repository.

This code uses the 12 training recordings of the IEEE Signal Processing Cup
2015 PPG dataset, introduced in:

> Z. Zhang, Z. Pi, and B. Liu, "TROIKA: A general framework for heart rate
> monitoring using wrist-type photoplethysmographic signals during intensive
> physical exercise," *IEEE Transactions on Biomedical Engineering*, vol. 62,
> no. 2, pp. 522-531, 2015.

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

Place the 24 `.mat` files directly in this folder:

```
Dataset/
├── DATA_01_TYPE01.mat            sig : 6 x N (ECG, PPG1, PPG2, accX, accY, accZ), 125 Hz
├── DATA_01_TYPE01_BPMtrace.mat   BPM0: ground-truth HR per 8-s window (2-s shift)
├── DATA_02_TYPE02.mat
├── DATA_02_TYPE02_BPMtrace.mat
│   ...
├── DATA_12_TYPE02.mat
└── DATA_12_TYPE02_BPMtrace.mat
```
