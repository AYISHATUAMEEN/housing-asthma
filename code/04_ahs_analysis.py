#!/usr/bin/env python3
"""04_ahs_analysis.py - registered analyses of asthma triggers and child asthma by HUD-assistance status (AHS 2011 + 2015).

  python code/04_ahs_analysis.py --dry-run   simulated outcomes (independent of group), allowed before registration
  python code/04_ahs_analysis.py             real outcomes; requires docs/REGISTRATION.json

H1 (primary): adjusted prevalence difference, HUD project-based vs unassisted renters, for each of five core triggers;
    Holm adjustment across the five. Voucher vs unassisted is the secondary contrast (its own Holm family).
H2 (secondary): child asthma and asthma emergency/urgent-care visits by assistance status; association with trigger count.
"""
import os, sys, json, argparse
import numpy as np, pandas as pd
import samples as S, svy

RC = [f"rc{i}" for i in range(1, 161)]
RH = [f"rh{i}" for i in range(1, 161)]
COV = ["year", "pov_band", "race_eth", "age_band", "child_band", "hh_size", "building", "built", "division"]
BASE = {"group": "unassisted", "pov_band": "100-199%", "race_eth": "NH White", "age_band": "30-44", "child_band": "0",
        "building": "1 unit", "built": "1950-79", "division": "5", "year": "2011"}
GROUP_TERMS = ["group[project]", "group[voucher]"]


def simulate(a, seed=20261230):
    rng = np.random.default_rng(seed)
    base = {"roach": .18, "rodent": .10, "mold": .06, "leak_out": .09, "leak_in": .10, "musty": .08, "smoke_inside": .17,
            "smoke_incursion": .15, "child_asthma": .17, "asthma_ed": .30}
    for t, p in base.items():
        a[t] = np.where(a[t].notna(), (rng.random(len(a)) < p).astype(float), np.nan)
    return a


def weights_for(t):
    return ("w_hh", RH) if t in S.SECONDARY_TRIGGERS + ["child_asthma", "asthma_ed"] else ("w_core", RC)


def block(a, y, extra_terms=(), sub=None, report=GROUP_TERMS):
    d = a if sub is None else a[sub]
    wcol, reps = weights_for(y)
    # 2011 has no split sample: its Healthy Homes items use the full-sample weights
    unadj, n1 = svy.lpm_rep(d, y, ["group", "year"], wcol, reps, BASE, report)
    adj, n2 = svy.lpm_rep(d, y, ["group"] + COV + list(extra_terms), wcol, reps, BASE, report)
    prev = svy.wmean_rep(d, y, wcol, reps, "group")
    return {"prevalence": prev, "unadjusted": unadj, "adjusted": adj, "n": n2}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); args = ap.parse_args()
    mode = S.guard(args.dry_run)
    a = pd.read_parquet(os.path.join(S.PROC, "ahs_renters.parquet"))
    a = a[a.group.notna()].copy()
    a["year"] = a.year.astype(str)
    a["division"] = a.division.astype(str)
    if mode == "dryrun":
        a = simulate(a)
    res = {"mode": mode, "H1_core": {}, "H1_secondary": {}, "by_year": {}, "multifamily_only": {}, "H2": {}}
    for t in S.CORE_TRIGGERS:
        res["H1_core"][t] = block(a, t)
        for y in ("2011", "2015"):
            res["by_year"].setdefault(t, {})[y] = block(a, t, sub=a.year == y)
        res["multifamily_only"][t] = block(a, t, sub=a.building.isin(["5-19 units", "20-49 units", "50+ units"]))
    a["trigger_count"] = a[S.CORE_TRIGGERS].sum(axis=1, min_count=5)
    res["trigger_count"] = block(a, "trigger_count")
    for t in S.SECONDARY_TRIGGERS:
        res["H1_secondary"][t] = block(a, t)
    for c in ("project", "voucher"):
        key = f"group[{c}]"
        res[f"holm_{c}"] = svy.holm({t: res["H1_core"][t]["adjusted"][key]["p"] for t in S.CORE_TRIGGERS})
    # supplement: adjusted prevalence ratios (weighted Poisson), same covariates
    res["prevalence_ratios"] = {}
    for t in S.CORE_TRIGGERS + S.SECONDARY_TRIGGERS + ["child_asthma"]:
        wcol, reps = weights_for(t)
        res["prevalence_ratios"][t] = svy.poisson_rep(a, t, ["group"] + COV, wcol, reps, BASE, GROUP_TERMS)
    # 2011 only: public housing vs privately owned project-based (exploratory)
    a11 = a[a.year == "2011"].copy()
    a11["ptype"] = np.where(a11.project_type_2011 == "public housing", 1.0, np.where(a11.project_type_2011.notna(), 0.0, np.nan))
    res["exploratory_2011_public_vs_private"] = {}
    for t in S.CORE_TRIGGERS:
        s = a11[a11.ptype.notna()]
        r, n = svy.lpm_rep(s, t, ["ptype"] + [c for c in COV if c != "year"], "w_core", RC, BASE, ["ptype"])
        res["exploratory_2011_public_vs_private"][t] = {"public_minus_private": r.get("ptype"), "n": n}
    # H2: child asthma (households with children 5-17 answering), ED/urgent care among households with a child with asthma
    res["H2"]["child_asthma"] = block(a, "child_asthma")
    res["H2"]["child_asthma_on_triggers"], _ = svy.lpm_rep(a, "child_asthma", ["trigger_count", "group"] + COV, "w_hh", RH, BASE,
                                                           ["trigger_count"] + GROUP_TERMS)
    ed = a[a.child_asthma == 1]
    res["H2"]["asthma_ed"] = block(ed, "asthma_ed")
    res["H2"]["asthma_ed_with_triggers"], _ = svy.lpm_rep(ed, "asthma_ed", ["group", "trigger_count"] + COV, "w_hh", RH, BASE,
                                                         GROUP_TERMS + ["trigger_count"])
    os.makedirs(S.OUT, exist_ok=True)
    fn = os.path.join(S.OUT, "ahs_results" + ("_dryrun" if mode == "dryrun" else "") + ".json")
    json.dump(res, open(fn, "w"), indent=1)
    lines = [f"AHS analysis ({mode})", ""]
    for t in S.CORE_TRIGGERS + ["trigger_count"] + S.SECONDARY_TRIGGERS:
        r = res["H1_core"].get(t) or res["H1_secondary"].get(t) or res["trigger_count"]
        pr = r["prevalence"]
        lines.append(f"{t:16s} prev P/V/U {pr['project']['mean']:.3f}/{pr['voucher']['mean']:.3f}/{pr['unassisted']['mean']:.3f}  "
                     + "  ".join(f"{k.split('[')[1][:-1]} adj {r['adjusted'][k]['b']:+.3f} ({r['adjusted'][k]['se']:.3f})" for k in GROUP_TERMS)
                     + f"  n={r['n']['n']}")
    lines.append(f"Holm (project): {res['holm_project']}")
    open(fn.replace(".json", ".txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
