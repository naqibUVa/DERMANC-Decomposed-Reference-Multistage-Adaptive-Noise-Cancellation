import numpy as np


def compute_metrics(est_list, true_list):
    """Paper metrics. Per recording: AAE, AAEP (%), SD of the error.
    Overall: mean AAE / AAEP over recordings, Pearson r over all windows and
    the limits of agreement mu +/- 1.96 sigma (mu: mean difference over all
    windows, sigma: mean per-recording SD, as in the original script)."""
    per = []
    for est, true in zip(est_list, true_list):
        err = est - true
        per.append({"AAE": float(np.mean(np.abs(err))),
                    "AAEP": float(np.mean(np.abs(err) / true) * 100),
                    "SD": float(np.std(err, ddof=1))})
    est, true = np.concatenate(est_list), np.concatenate(true_list)
    mu = float(np.mean(true - est))
    sd = float(np.mean([p["SD"] for p in per]))
    summary = {"AAE": float(np.mean([p["AAE"] for p in per])),
               "AAEP": float(np.mean([p["AAEP"] for p in per])),
               "PCC": float(np.corrcoef(est, true)[0, 1]),
               "LOA": [mu - 1.96 * sd, mu + 1.96 * sd]}
    return per, summary
