import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_results(est, true, loa, title, path):
    """Pearson scatter and Bland-Altman plot (paper Fig. 10)."""
    est, true = np.asarray(est), np.asarray(true)
    r = np.corrcoef(est, true)[0, 1]
    d, avg = true - est, (true + est) / 2
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
    ax[0].scatter(true, est, s=6, color="#c0392b", alpha=0.6)
    ax[0].plot([60, 200], [60, 200], color="0.5", lw=1)
    ax[0].set(xlabel="Ground-truth HR (BPM)", ylabel="Estimated HR (BPM)",
              title=f"Pearson correlation: {r:.4f}")
    ax[1].scatter(avg, d, s=6, color="#c0392b", alpha=0.6)
    ax[1].axhline(np.mean(d), color="k", lw=1)
    for y in loa:
        ax[1].axhline(y, color="k", ls=":", lw=1)
    ax[1].set(xlabel="Average of ground truth and estimate (BPM)",
              ylabel="Difference (BPM)", title=f"LOA [{loa[0]:.2f}, {loa[1]:.2f}]")
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
