#!/usr/bin/env python3
"""03_design_checks.py - sample sizes and minimum detectable effects (80% power, two-sided 5%) from the dry runs.

Uses only build logs and simulated-outcome standard errors (MDE = 2.80 x SE); no real outcome is tabulated by group.
Run after 04_ahs_analysis.py --dry-run and 05_place_analysis.py --dry-run.
"""
import os, json
import samples as S

b = json.load(open(os.path.join(S.PROC, "ahs_build_log.json")))
p = json.load(open(os.path.join(S.PROC, "place_build_log.json")))
a = json.load(open(os.path.join(S.OUT, "ahs_results_dryrun.json")))
q = json.load(open(os.path.join(S.OUT, "place_results_dryrun.json")))
res = {"ahs_build": b, "place_build": p, "mde_pp": {}}
for fam in ("H1_core", "H1_secondary"):
    for t, r in a[fam].items():
        res["mde_pp"][t] = {k.split("[")[1][:-1]: round(2.80 * 100 * r["adjusted"][k]["se"], 2) for k in ("group[project]", "group[voucher]")}
        res["mde_pp"][t]["n"] = r["n"]["n"]
for t in ("child_asthma",):
    r = a["H2"][t]
    res["mde_pp"][t] = {k.split("[")[1][:-1]: round(2.80 * 100 * r["adjusted"][k]["se"], 2) for k in ("group[project]", "group[voucher]")}
    res["mde_pp"][t]["n"] = r["n"]["n"]
r = a["H2"]["asthma_ed"]
res["mde_pp"]["asthma_ed"] = {k.split("[")[1][:-1]: round(2.80 * 100 * r["adjusted"][k]["se"], 2) for k in ("group[project]", "group[voucher]")}
res["mde_pp"]["asthma_ed"]["n"] = r["n"]["n"]
# the dry run draws child asthma at random, so its ED universe is smaller than the real one; rescale by sqrt(n_dry / n_real)
n_real = sum(v["asthma_ed_universe_n"] for v in b.values())
f = (r["n"]["n"] / n_real) ** 0.5
res["mde_pp"]["asthma_ed_rescaled"] = {k: round(res["mde_pp"]["asthma_ed"][k] * f, 1) for k in ("project", "voucher")}
res["mde_pp"]["asthma_ed_rescaled"]["n"] = n_real
res["mde_place_fail_pp"] = round(2.80 * q["B2_primary_countyFE"][0]["fail"]["se"], 3)
res["mde_place_note"] = "From shuffled tract outcomes; within-county residual variance of the real outcome is smaller, so the real MDE is likely smaller."
json.dump(res, open(os.path.join(S.OUT, "design_checks.json"), "w"), indent=1)
lines = ["Design checks (no real outcomes used)", ""]
for y, v in b.items():
    lines.append(f"AHS {y}: {v['occupied_renter_households']} renter households; groups {v['group_counts_unweighted']}; "
                 f"weighted HUD project-based {v['weighted_by_group']['project']:,}, voucher {v['weighted_by_group']['voucher']:,}; "
                 f"Healthy Homes module n={v['hh_module_sample_n']}; child-asthma universe n={v['child_asthma_universe_n']}")
lines.append(f"Place sample: {p['properties']} properties, {p['tracts']} tracts, {p['counties']} counties; score bands {p['by_score_band']}")
lines.append("")
lines.append("MDE, percentage points (project / voucher vs unassisted, adjusted):")
for t, v in res["mde_pp"].items():
    lines.append(f"  {t:16s} {v['project']:5.2f} / {v['voucher']:5.2f}   n={v['n']}")
lines.append(f"MDE place, fail vs pass, tract asthma: {res['mde_place_fail_pp']} pp")
open(os.path.join(S.OUT, "design_checks.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
