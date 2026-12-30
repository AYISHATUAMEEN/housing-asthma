#!/usr/bin/env python3
"""07_figures.py - paper figures (paper/figs/*.pdf) from output/*.json and the processed files.
   python code/07_figures.py          figures carry a small DRAFT tag
   python code/07_figures.py --final  tag removed (after the author's verification)"""
import os, sys, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import samples as S

FINAL = "--final" in sys.argv
F = os.path.join(S.ROOT, "paper", "figs"); os.makedirs(F, exist_ok=True)
A = json.load(open(os.path.join(S.OUT, "ahs_results.json")))
Q = json.load(open(os.path.join(S.OUT, "place_results.json")))
BLUE, ORANGE, GREY, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#8a8984", "#0b0b0b", "#52514e", "#e4e3df"
COL = {"project": ORANGE, "voucher": BLUE, "unassisted": GREY}
LAB = {"project": "HUD project-based", "voucher": "Housing Choice Voucher", "unassisted": "Unassisted renters"}
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9a9993", "axes.linewidth": 0.6, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.fontsize": 7.5,
                     "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03})
EXPO = S.CORE_TRIGGERS + S.SECONDARY_TRIGGERS
NAME = dict(S.LABELS); NAME["mold"] = "Mold (≥ letter size)"; NAME["smoke_incursion"] = "Smoke from elsewhere"; NAME["smoke_inside"] = "Smoking inside home"
NAME["musty"] = "Musty smell (monthly+)"


def stamp(fig):
    if not FINAL:
        fig.text(0.995, 0.005, "DRAFT", ha="right", va="bottom", fontsize=6, color="#b0afa9")


def res(t):
    return A["H1_core"].get(t) or A["H1_secondary"][t]


# Fig 1: weighted prevalence by group with 95% CI
fig, ax = plt.subplots(figsize=(3.45, 3.2))
ys = np.arange(len(EXPO))[::-1]
for k, g in enumerate(("unassisted", "voucher", "project")):
    off = (k - 1) * 0.22
    m = [100 * res(t)["prevalence"][g]["mean"] for t in EXPO]; s = [100 * 1.96 * res(t)["prevalence"][g]["se"] for t in EXPO]
    ax.errorbar(m, ys + off, xerr=s, fmt="o", ms=3.6, color=COL[g], elinewidth=0.9, capsize=0, label=LAB[g], mec="white", mew=0.4)
ax.set_yticks(ys); ax.set_yticklabels([NAME[t] for t in EXPO]); ax.axhline(2.5, color=GRID, lw=0.8)
ax.set_xlabel("Weighted prevalence, % of renter households (95% CI)"); ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_xlim(0, None); ax.tick_params(axis="y", length=0)
h, l = ax.get_legend_handles_labels()
short = {"HUD project-based": "Project-based", "Housing Choice Voucher": "Voucher", "Unassisted renters": "Unassisted"}
ax.legend(h[::-1], [short[x] for x in l[::-1]], frameon=False, loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=3, handletextpad=0.2, columnspacing=1.0)
stamp(fig); fig.savefig(os.path.join(F, "prevalence.pdf")); plt.close(fig)

# Fig 2: adjusted differences vs unassisted
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True)
items = EXPO + ["child_asthma"]
nm = dict(NAME); nm["child_asthma"] = "Child asthma (5–17)"
ys = np.arange(len(items))[::-1]
for ax, (c, title, col) in zip(axes, (("group[project]", "(a) HUD project-based vs unassisted", ORANGE), ("group[voucher]", "(b) Housing Choice Voucher vs unassisted", BLUE))):
    for t, yv in zip(items, ys):
        e = A["H2"]["child_asthma"]["adjusted"][c] if t == "child_asthma" else res(t)["adjusted"][c]
        ax.errorbar(100 * e["b"], yv, xerr=[[100 * (e["b"] - e["ci"][0])], [100 * (e["ci"][1] - e["b"])]], fmt="o", ms=3.8, color=col,
                    elinewidth=1, capsize=0, mfc=col if t in S.CORE_TRIGGERS else "white", mec=col)
    ax.axvline(0, color=MUTED, ls=(0, (3, 3)), lw=0.7); ax.axhline(len(items) - 5.5, color=GRID, lw=0.8); ax.axhline(0.5, color=GRID, lw=0.8)
    ax.set_title(title); ax.set_xlabel("Adjusted difference, percentage points (95% CI)"); ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
axes[0].set_yticks(ys); axes[0].set_yticklabels([nm[t] for t in items])
fig.tight_layout(w_pad=1.0); stamp(fig); fig.savefig(os.path.join(F, "differences.pdf")); plt.close(fig)

# Fig 3: child asthma by trigger count (descriptive, Healthy Homes weights, replicate CIs)
a = pd.read_parquet(os.path.join(S.PROC, "ahs_renters.parquet"))
a = a[a.group.notna() & (a.w_hh > 0) & a.child_asthma.notna()].copy()
a["tc"] = a[S.CORE_TRIGGERS].sum(axis=1, min_count=5)
a = a[a.tc.notna()]; a["tcb"] = a.tc.clip(upper=3).astype(int)
RH = [f"rh{i}" for i in range(1, 161)]
rows = []
for k, s in a.groupby("tcb"):
    w = s.w_hh.to_numpy(); y = s.child_asthma.to_numpy(); m = (w * y).sum() / w.sum()
    R = s[RH].to_numpy(); mr = (R * y[:, None]).sum(0) / R.sum(0); se = np.sqrt(S.REP_K * ((mr - m) ** 2).sum())
    rows.append((k, m, se, len(s)))
fig, ax = plt.subplots(figsize=(3.45, 2.2))
x = [r[0] for r in rows]; m = [100 * r[1] for r in rows]; e = [196 * r[2] for r in rows]
ax.bar(x, m, width=0.62, color=BLUE, linewidth=0)
ax.errorbar(x, m, yerr=e, fmt="none", ecolor=INK, elinewidth=0.8, capsize=0)
for xi, mi, r in zip(x, m, rows):
    ax.text(xi, 1.2, f"n={r[3]:,}", ha="center", fontsize=6.5, color="white")
ax.set_xticks(x); ax.set_xticklabels(["0", "1", "2", "3–5"]); ax.set_xlabel("Number of core triggers reported in the home")
ax.set_ylabel("Child asthma, % of households"); ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
stamp(fig); fig.savefig(os.path.join(F, "child_asthma_triggers.pdf")); plt.close(fig)
json.dump([{"triggers": int(r[0]), "prev": r[1], "se": r[2], "n": r[3]} for r in rows], open(os.path.join(S.OUT, "fig3_child_asthma_by_count.json"), "w"), indent=1)

# Fig 4: tract asthma by score band (county FE) and share in top quintile
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.3))
bands = [("band_<60", "<60"), ("band_60-79", "60–79"), ("band_80-89", "80–89")]
ax = axes[0]
b = Q["bands_countyFE"][0]
xs = np.arange(4)
est = [0] + [b[k]["b"] for k, _ in bands][::-1]; lo = [0] + [b[k]["ci"][0] for k, _ in bands][::-1]; hi = [0] + [b[k]["ci"][1] for k, _ in bands][::-1]
labs = ["90–100\n(ref.)", "80–89", "60–79", "<60\n(fail)"]
ax.errorbar(xs, est, yerr=[np.subtract(est, lo), np.subtract(hi, est)], fmt="o", color=ORANGE, ms=4.5, elinewidth=1.1, capsize=0)
ax.axhline(0, color=MUTED, ls=(0, (3, 3)), lw=0.7); ax.set_xticks(xs); ax.set_xticklabels(labs)
ax.set_title("(a) Tract adult asthma vs properties scoring 90–100"); ax.set_ylabel("Difference, percentage points"); ax.set_xlabel("Latest inspection score")
ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
ax = axes[1]
sh = Q["share_in_top_quintile"]; order = ["90-100", "80-89", "60-79", "<60"]
ax.bar(xs, [100 * sh[k] for k in order], width=0.62, color=[BLUE, BLUE, BLUE, ORANGE], linewidth=0)
ax.axhline(20, color=MUTED, ls=(0, (3, 3)), lw=0.7); ax.text(3.36, 20.8, "20%", fontsize=6.5, color=MUTED, ha="left"); ax.set_xlim(-0.5, 3.75)
ax.set_ylim(0, 47)
for xi, k in zip(xs, order):
    ax.text(xi, 100 * sh[k] + 0.8, f"{100 * sh[k]:.0f}%", ha="center", fontsize=7, color=INK)
ax.set_xticks(xs); ax.set_xticklabels(labs); ax.set_title("(b) Properties in top-quintile asthma tracts")
ax.set_ylabel("% of properties"); ax.set_xlabel("Latest inspection score"); ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(w_pad=1.6); stamp(fig); fig.savefig(os.path.join(F, "place_bands.pdf")); plt.close(fig)
print("figures written:", sorted(os.listdir(F)))
