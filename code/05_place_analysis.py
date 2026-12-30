#!/usr/bin/env python3
"""05_place_analysis.py - registered analysis H3: do failing HUD properties sit in tracts with higher adult asthma prevalence?

  python code/05_place_analysis.py --dry-run   tract asthma values shuffled across tracts (no true association)
  python code/05_place_analysis.py             real outcomes; requires docs/REGISTRATION.json

Unit: HUD-inspected property (AHCP v1.0). Outcome: CDC PLACES 2025 crude prevalence of current asthma, adults, in the
property's tract (percentage points). Exposure: latest inspection score < 60 (fail). Primary model: county fixed effects
plus protocol (UPCS/NSPIRE) and program (multifamily/public housing); CR1 errors clustered by tract.
"""
import os, json, argparse
import numpy as np, pandas as pd
import samples as S, svy


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); args = ap.parse_args()
    mode = S.guard(args.dry_run)
    d = pd.read_parquet(os.path.join(S.PROC, "place_properties.parquet"))
    if mode == "dryrun":
        rng = np.random.default_rng(20261230)
        tr = d.drop_duplicates("tract_geoid_places")[["tract_geoid_places", "places_casthma"]].copy()
        tr["places_casthma"] = rng.permutation(tr.places_casthma.to_numpy())
        d = d.drop(columns="places_casthma").merge(tr, on="tract_geoid_places")
    d["nspire"] = (d.last_protocol == "NSPIRE").astype(float)
    d["ph"] = (d.program == "PH").astype(float)
    d["score10"] = d.score / 10.0
    for b in ["<60", "60-79", "80-89"]:
        d[f"band_{b}"] = (d.score_band == b).astype(float)
    bands = ["band_<60", "band_60-79", "band_80-89"]
    d["pov"] = d.EP_POV150; d["minority"] = d.EP_MINRTY
    y = "places_casthma"
    res = {"mode": mode, "n_properties": len(d), "n_tracts": int(d.tract_geoid_places.nunique()), "n_counties": int(d.county_fips.nunique())}
    res["means"] = {k: float(v) for k, v in d.groupby("fail")[y].mean().items()}
    res["B1_unadjusted"] = svy.ols_fe_cluster(d, y, ["fail"], None, "tract_geoid_places")
    res["B2_primary_countyFE"] = svy.ols_fe_cluster(d, y, ["fail", "nspire", "ph"], "county_fips", "tract_geoid_places")
    ds = d[d.pov.notna() & d.minority.notna()]
    res["B3_countyFE_svi"] = svy.ols_fe_cluster(ds, y, ["fail", "nspire", "ph", "pov", "minority"], "county_fips", "tract_geoid_places")
    res["continuous_countyFE"] = svy.ols_fe_cluster(d, y, ["score10", "nspire", "ph"], "county_fips", "tract_geoid_places")
    res["bands_countyFE"] = svy.ols_fe_cluster(d, y, bands + ["nspire", "ph"], "county_fips", "tract_geoid_places")
    # robustness
    res["rob_county_cluster"] = svy.ols_fe_cluster(d, y, ["fail", "nspire", "ph"], "county_fips", "county_fips")
    res["rob_rooftop_geocodes"] = svy.ols_fe_cluster(d[d.location_quality == "R"], y, ["fail", "nspire", "ph"], "county_fips", "tract_geoid_places")
    res["rob_nspire_only"] = svy.ols_fe_cluster(d[d.last_protocol == "NSPIRE"], y, ["fail", "ph"], "county_fips", "tract_geoid_places")
    dw = d[d.units.notna() & (d.units > 0)]
    res["rob_unit_weighted"] = svy.ols_fe_cluster(dw, y, ["fail", "nspire", "ph"], "county_fips", "tract_geoid_places", weights="units")
    # negative-control outcome: adult current smoking is housing-relevant, so use it only as context; cancer is not in the file
    if "places_csmoking" in d:
        res["context_smoking_countyFE"] = svy.ols_fe_cluster(d[d.places_csmoking.notna()], "places_csmoking", ["fail", "nspire", "ph"],
                                                            "county_fips", "tract_geoid_places")
    # descriptive clustering: share of properties in the top quintile of tract asthma (quintiles over sample tracts, one vote per tract)
    q80 = d.drop_duplicates("tract_geoid_places")[y].quantile(0.8)
    d["top_quintile"] = (d[y] >= q80).astype(float)
    res["top_quintile_cutoff"] = float(q80)
    res["share_in_top_quintile"] = {k: float(v) for k, v in d.groupby("score_band").top_quintile.mean().items()}
    res["top_quintile_countyFE"] = svy.ols_fe_cluster(d, "top_quintile", ["fail", "nspire", "ph"], "county_fips", "tract_geoid_places")
    os.makedirs(S.OUT, exist_ok=True)
    fn = os.path.join(S.OUT, "place_results" + ("_dryrun" if mode == "dryrun" else "") + ".json")
    json.dump(res, open(fn, "w"), indent=1)
    b2 = res["B2_primary_countyFE"][0]["fail"]
    txt = (f"Place analysis ({mode}): n={res['n_properties']} properties, {res['n_tracts']} tracts, {res['n_counties']} counties\n"
           f"Mean tract asthma: fail {res['means'].get(1, float('nan')):.2f} vs pass {res['means'].get(0, float('nan')):.2f}\n"
           f"B1 unadjusted fail: {res['B1_unadjusted'][0]['fail']['b']:+.3f} ({res['B1_unadjusted'][0]['fail']['se']:.3f})\n"
           f"B2 county FE fail: {b2['b']:+.3f} ({b2['se']:.3f}) p={b2['p']:.3f}\n"
           f"B3 + SVI fail: {res['B3_countyFE_svi'][0]['fail']['b']:+.3f} ({res['B3_countyFE_svi'][0]['fail']['se']:.3f})\n"
           f"per 10 score points: {res['continuous_countyFE'][0]['score10']['b']:+.3f} ({res['continuous_countyFE'][0]['score10']['se']:.3f})\n")
    open(fn.replace(".json", ".txt"), "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
