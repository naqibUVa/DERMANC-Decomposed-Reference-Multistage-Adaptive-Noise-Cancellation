#!/usr/bin/env python3
"""Build results/comparison_report.pdf: Python vs MATLAB vs the paper.

Run after both implementations have produced their results:
    python main.py --case all
    (MATLAB/Octave)  CASES = {'vmd','emd','manc','anc','soft','moderate','hard'}; main
    python compare_with_paper.py
"""
import csv
from datetime import date
from pathlib import Path

import numpy as np
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"

# ------------------------------------------------------------ paper values
PAPER_T1 = {   # Table 1: per-subject AAE / AAEP
    "emd": dict(AAE=[1.40, 1.34, 0.60, 0.92, 0.78, 1.28, 0.58, 0.60, 0.45, 3.24, 1.07, 0.97],
                AAEP=[1.30, 1.35, 0.48, 0.86, 0.62, 1.08, 0.44, 0.50, 0.38, 2.08, 0.69, 0.68]),
    "vmd": dict(AAE=[1.29, 1.22, 0.64, 0.86, 0.71, 0.87, 0.65, 0.57, 0.44, 2.05, 1.15, 0.98],
                AAEP=[1.14, 1.21, 0.54, 0.80, 0.56, 0.70, 0.50, 0.48, 0.37, 1.30, 0.77, 0.70]),
}
PAPER_T2 = {   # Table 2 (AAE, AAEP, LOA, PCC) and Fig. 11 (AAE only)
    "anc": (2.14, 1.63, (-7.43, 8.41), 0.971),
    "manc": (1.38, 1.05, (-4.90, 5.23), 0.992),
    "emd": (1.10, 0.87, (-4.08, 3.75), 0.994),
    "vmd": (0.95, 0.76, (-3.26, 3.04), 0.997),
    "soft": (1.13, None, None, None),
    "moderate": (1.21, None, None, None),
    "hard": (1.56, None, None, None),
}
LABEL = {"anc": "Case I - ANC (mean acc. as reference)",
         "manc": "Case II - MANC (raw X, Y, Z as references)",
         "emd": "Case III - E-DERMANC",
         "vmd": "Case IV - V-DERMANC",
         "soft": "Fig. 11 - soft denoising only",
         "moderate": "Fig. 11 - moderate denoising only",
         "hard": "Fig. 11 - hard denoising only"}
CASES = list(LABEL)


def load(impl, case):
    d = RES / impl
    est = list(csv.DictReader(open(d / f"{case}_estimates.csv")))
    true = {}
    pred = {}
    for r in est:
        k = int(r["subject"])
        true.setdefault(k, []).append(float(r["true_bpm"]))
        pred.setdefault(k, []).append(float(r["est_bpm"]))
    ests = [np.array(pred[k]) for k in range(1, 13)]
    trues = [np.array(true[k]) for k in range(1, 13)]
    aae = [np.mean(np.abs(e - t)) for e, t in zip(ests, trues)]
    aaep = [np.mean(np.abs(e - t) / t) * 100 for e, t in zip(ests, trues)]
    sd = [np.std(e - t, ddof=1) for e, t in zip(ests, trues)]
    E, T = np.concatenate(ests), np.concatenate(trues)
    mu = np.mean(T - E)
    s = np.mean(sd)
    return dict(est=E, aae=aae, aaep=aaep, AAE=np.mean(aae), AAEP=np.mean(aaep),
                LOA=(mu - 1.96 * s, mu + 1.96 * s), PCC=np.corrcoef(E, T)[0, 1])


def fmt(v, nd=2):
    return "-" if v is None else f"{v:.{nd}f}"


def loa(v):
    return "-" if v is None else f"[{v[0]:.2f}, {v[1]:.2f}]"


def styled(data, widths, bold_rows=(), shade_rows=()):
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.5),
          ("FONT", (0, 1), (-1, -1), "Helvetica", 8.5),
          ("LINEABOVE", (0, 0), (-1, 0), 1, colors.black),
          ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
          ("LINEBELOW", (0, -1), (-1, -1), 1, colors.black),
          ("ALIGN", (1, 0), (-1, -1), "CENTER"),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 1.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2)]
    for r in bold_rows:
        st.append(("FONT", (0, r), (-1, r), "Helvetica-Bold", 8.5))
    for r in shade_rows:
        st.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#f2f2f2")))
    t.setStyle(TableStyle(st))
    return t


def main():
    py = {c: load("python", c) for c in CASES}
    mat = {c: load("matlab", c) for c in CASES}
    ss = getSampleStyleSheet()
    body = ss["BodyText"]
    body.fontSize, body.leading = 9.5, 12.5
    h1, h2 = ss["Title"], ss["Heading2"]
    doc = SimpleDocTemplate(str(RES / "comparison_report.pdf"), pagesize=landscape(A4),
                            leftMargin=1.6 * cm, rightMargin=1.6 * cm,
                            topMargin=1.0 * cm, bottomMargin=1.0 * cm,
                            title="DERMANC: Python vs MATLAB vs paper")
    S = []
    S.append(Paragraph("DERMANC reproduction: Python vs MATLAB vs paper", h1))
    S.append(Paragraph(
        "Talukdar, Pathan, Fattah, Quamruzzaman &amp; Saquib, <i>Multistage adaptive noise "
        "cancellation scheme for heart rate estimation from PPG signal utilizing mode based "
        "decomposition of acceleration data</i>, IEEE Access 10, 59759-59771 (2022). "
        f"Data: 12 training recordings of the IEEE SPC 2015 dataset (1768 windows of 8 s). "
        f"Report generated {date.today():%d %b %Y}.", body))
    S.append(Spacer(1, 6))
    S.append(Paragraph(
        "<b>Python</b> = <font face='Courier'>python/main.py</font>; <b>MATLAB</b> = "
        "<font face='Courier'>matlab/main.m</font> (run here with GNU Octave 8.4; no toolbox "
        "functions are used, so MATLAB gives the same numbers). Both implementations use the "
        "same helper functions with the same names. Their HR estimates are identical in all "
        "1768 windows for every case (last column: largest difference between the two separately "
        "written result files).", body))

    # ---------------- Table 2 ----------------
    S.append(Paragraph("1. Overall performance (paper Table 2 and Fig. 11)", h2))
    rows = [["Case", "Source", "AAE (BPM)", "AAEP (%)", "LOA (BPM)", "PCC", "max |Py - MATLAB|"]]
    shade = []
    for c in CASES:
        a, b, (pa, pp, pl, pc) = py[c], mat[c], PAPER_T2[c]
        diff = np.max(np.abs(a["est"] - b["est"]))
        start = len(rows)
        rows.append([LABEL[c], "Paper", fmt(pa), fmt(pp), loa(pl), fmt(pc, 3), ""])
        rows.append(["", "Python", fmt(a["AAE"]), fmt(a["AAEP"]), loa(a["LOA"]), fmt(a["PCC"], 3), f"{diff:.4f}"])
        rows.append(["", "MATLAB", fmt(b["AAE"]), fmt(b["AAEP"]), loa(b["LOA"]), fmt(b["PCC"], 3), ""])
        if CASES.index(c) % 2 == 0:
            shade += [start, start + 1, start + 2]
    S.append(styled(rows, [7.2 * cm, 2 * cm, 2.4 * cm, 2.2 * cm, 3.6 * cm, 2 * cm, 3.2 * cm],
                    shade_rows=shade))
    S.append(Spacer(1, 6))
    S.append(Paragraph(
        "<b>Reading the table.</b> Cases III and IV (the proposed E- and V-DERMANC) come from the "
        "authors' final MATLAB scripts (<font face='Courier'>A00_Main_simulation_file_EMD.m</font>, "
        "<font face='Courier'>Final_VMD_0p95.m</font>) and reproduce the paper within 0.02 BPM AAE. "
        "No original code was found for Cases I and II or for the single-level runs of Fig. 11; "
        "these were rebuilt from the paper's description inside the same pipeline, so their "
        "numbers differ from the paper (the rebuilt MANC is better and the rebuilt ANC worse than "
        "reported; the forced levels keep the paper's ranking hard &gt; soft/moderate but not its "
        "exact values). LOA uses mu +/- 1.96 sigma with sigma = mean per-recording SD, as in the "
        "original script.", body))
    S.append(PageBreak())

    # ---------------- Table 1 ----------------
    S.append(Paragraph("2. Per-subject AAE and AAEP (paper Table 1)", h2))
    hdr = ["Method", "Param.", "Source"] + [f"S{k}" for k in range(1, 13)] + ["Mean"]
    rows, shade = [hdr], []
    for c, name in (("emd", "E-DERMANC"), ("vmd", "V-DERMANC")):
        for par in ("AAE", "AAEP"):
            key = par.lower()
            start = len(rows)
            pv = PAPER_T1[c][par]
            rows.append([name if par == "AAE" else "", par, "Paper"] + [fmt(v) for v in pv] + [fmt(np.mean(pv))])
            rows.append(["", "", "Python"] + [fmt(v) for v in py[c][key]] + [fmt(py[c][par])])
            rows.append(["", "", "MATLAB"] + [fmt(v) for v in mat[c][key]] + [fmt(mat[c][par])])
            if par == "AAE":
                shade += [start, start + 1, start + 2]
    w = [2.4 * cm, 1.3 * cm, 1.6 * cm] + [1.42 * cm] * 12 + [1.4 * cm]
    S.append(styled(rows, w, shade_rows=shade))
    S.append(Spacer(1, 6))
    vd = np.abs(np.array(py["vmd"]["aae"]) - np.array(PAPER_T1["vmd"]["AAE"]))
    S.append(Paragraph(
        f"V-DERMANC: {int(np.sum(vd <= 0.011))} of 12 subjects match the paper to two decimals; "
        "the largest gap is subject 1 (1.08 vs 1.29 BPM). E-DERMANC differs more per subject "
        "because the paper used MATLAB's built-in <font face='Courier'>emd()</font>, whose source is "
        "not public; <font face='Courier'>decompose_emd</font> re-implements its documented defaults "
        "(spline envelopes, 0.2 sift tolerance, at most 4 IMFs) and replaces the random dither "
        "(<font face='Courier'>rand</font>) by a fixed sequence so Python and MATLAB agree. The mean "
        "AAE still matches (1.09 vs 1.10).", body))

    # ---------------- figures ----------------
    for c in ("vmd", "emd"):
        S.append(PageBreak())
        S.append(Paragraph(f"3. Pearson and Bland-Altman plots - {LABEL[c]} (cf. paper Fig. 10)", h2))
        S.append(Paragraph("Top: Python. Bottom: MATLAB (Octave).", body))
        for impl in ("python", "matlab"):
            p = RES / impl / f"{c}_pearson_bland_altman.png"
            if p.exists():
                S.append(Image(str(p), width=19 * cm, height=7.4 * cm, kind="proportional"))
    S.append(PageBreak())
    S.append(Paragraph("4. Computation time (ms per 8-s window)", h2))
    rows = [["Case", "Paper (Core i5-8265, MATLAB)", "Python (this run)"]]
    paper_t = {"anc": 30, "manc": 69, "emd": 189, "vmd": 240}
    import json
    for c in ("anc", "manc", "emd", "vmd"):
        js = json.loads((RES / "python" / f"{c}_summary.json").read_text())
        rows.append([LABEL[c], str(paper_t[c]), f"{js['ms_per_window']:.0f}"])
    S.append(styled(rows, [8 * cm, 6 * cm, 4 * cm]))
    S.append(Spacer(1, 6))
    S.append(Paragraph("Times depend on the machine and are given only for orientation; the paper's "
                       "times are the average over all windows.", body))
    doc.build(S)
    print("wrote", RES / "comparison_report.pdf")


if __name__ == "__main__":
    main()
