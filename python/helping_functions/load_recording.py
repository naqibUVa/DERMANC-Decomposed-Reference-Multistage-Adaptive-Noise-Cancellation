from pathlib import Path
import scipy.io as sio


def load_recording(dataset_dir, k):
    """Load training recording k (1..12) of the IEEE SPC 2015 dataset.

    Returns sig (6 x N: ECG, PPG1, PPG2, accX, accY, accZ at 125 Hz) and
    bpm (ground-truth HR for every 8-s window, 2-s shift).
    """
    name = f"DATA_{k:02d}_TYPE0{1 if k == 1 else 2}"
    d = Path(dataset_dir)
    sig = sio.loadmat(d / f"{name}.mat")["sig"].astype(float)
    bpm = sio.loadmat(d / f"{name}_BPMtrace.mat")["BPM0"].ravel().astype(float)
    return sig, bpm
