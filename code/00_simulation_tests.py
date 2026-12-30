#!/usr/bin/env python3
"""00_simulation_tests.py - checks the estimators before any real outcome is analysed. Writes output/simulation_tests.json.

1. Weighted LPM coefficients equal statsmodels WLS.
2. Fixed-effect OLS with CR1 cluster errors equals statsmodels OLS with dummies and cluster-robust errors.
3. Holm adjustment equals statsmodels multipletests.
4. Using the real AHS weights and replicate weights, simulated null outcomes: rejection rate near 5%.
5. Planted 3-point effect for HUD project-based renters is recovered without bias; coverage of 95% intervals near 95%.
"""
import os, json
import numpy as np, pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
import samples as S, svy

rng = np.random.default_rng(7)
out = {}

# 1
n = 2000
X = np.column_stack([np.ones(n), rng.normal(size=n), rng.integers(0, 2, n)])
w = rng.uniform(0.5, 3, n); y = X @ [0.2, 0.05, 0.1] + rng.normal(0, 0.3, n)
out["wls_max_abs_diff"] = float(np.abs(svy.wls(X, y, w) - sm.WLS(y, X, weights=w).fit().params).max())

# 2
d = pd.DataFrame({"g": rng.integers(0, 40, n), "cl": rng.integers(0, 300, n), "x": rng.normal(size=n)})
d["y"] = 0.5 * d.x + d.g * 0.01 + rng.normal(size=n) + rng.normal(size=300)[d.cl]
mine = svy.ols_fe_cluster(d, "y", ["x"], "g", "cl")[0]["x"]
Xd = pd.get_dummies(d.g, prefix="g", drop_first=True, dtype=float); Xd.insert(0, "x", d.x); Xd = sm.add_constant(Xd)
ref = sm.OLS(d.y, Xd).fit(cov_type="cluster", cov_kwds={"groups": d.cl})
out["fe_cluster"] = {"b_mine": mine["b"], "b_sm": float(ref.params["x"]), "se_mine": mine["se"], "se_sm": float(ref.bse["x"])}

# 3
ps = {"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.2, "e": 0.5}
ref = multipletests(list(ps.values()), method="holm")[1]
out["holm_max_abs_diff"] = float(max(abs(svy.holm(ps)[k] - r) for k, r in zip(ps, ref)))

# 4-5 with real design
a = pd.read_parquet(os.path.join(S.PROC, "ahs_renters.parquet"))
a = a[a.group.notna() & (a.w_core > 0)].copy(); a["year"] = a.year.astype(str)
RC = [f"rc{i}" for i in range(1, 161)]
terms = ["group", "year", "pov_band", "building"]
base = {"group": "unassisted"}
null_rej, est, cover = [], [], []
for s in range(150):
    p = 0.15 + 0.03 * (a.group == "project") * (s >= 75)
    a["ysim"] = (rng.random(len(a)) < p).astype(float)
    r = svy.lpm_rep(a, "ysim", terms, "w_core", RC, base, ["group[project]"])[0]["group[project]"]
    if s < 75:
        null_rej.append(r["p"] < 0.05)
    else:
        est.append(r["b"]); cover.append(r["ci"][0] <= 0.03 <= r["ci"][1])
out["null_rejection_rate"] = float(np.mean(null_rej)); out["null_sims"] = len(null_rej)
out["planted_effect"] = 0.03; out["planted_mean_estimate"] = float(np.mean(est)); out["planted_coverage"] = float(np.mean(cover))
out["note"] = ("Null and planted outcomes are Bernoulli draws independent of the survey design, so replicate SEs are expected to be "
               "conservative relative to simple random sampling; the check is that rejection is not inflated and the effect is unbiased.")
os.makedirs(S.OUT, exist_ok=True)
json.dump(out, open(os.path.join(S.OUT, "simulation_tests.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
