#!/usr/bin/env python3
"""02_build_place.py - property-level file linking AHCP v1.0 inspection scores to tract asthma (CDC PLACES) and SVI 2022.

Input:  AHCP v1.0 (doi:10.5281/zenodo.23200319) data/processed/{ahcp_properties.csv, ahcp_tract_health.csv}
        data/raw/SVI_2022_US.csv
Output: data/processed/place_properties.parquet, data/processed/place_build_log.json
Sample (registered): properties listed in the latest HUD score file (in_latest_vintage = 1), latest inspection
dated 2022-01-01 or later, tract assigned, geocode not a ZIP-code centroid, PLACES current-asthma estimate present.
"""
import os, json
import numpy as np, pandas as pd
import samples as S

MIN_DATE = "2022-01-01"


def main():
    p = pd.read_csv(os.path.join(S.AHCP, "ahcp_properties.csv"), low_memory=False,
                    dtype={"tract_geoid_2020": str, "tract_geoid_places": str, "county_fips": str, "state_fips": str})
    t = pd.read_csv(os.path.join(S.AHCP, "ahcp_tract_health.csv"), dtype={"tract_geoid_places": str},
                    usecols=["tract_geoid_places", "places_casthma", "places_csmoking", "places_totalpopulation"])
    svi = pd.read_csv(os.path.join(S.RAW, "SVI_2022_US.csv"), dtype={"FIPS": str},
                      usecols=["FIPS", "E_TOTPOP", "EP_POV150", "EP_MINRTY", "EP_MUNIT", "EP_CROWD", "RPL_THEMES"])
    for c in ["EP_POV150", "EP_MINRTY", "EP_MUNIT", "EP_CROWD", "RPL_THEMES"]:
        svi.loc[svi[c] < 0, c] = np.nan  # -999 = suppressed
    log = {"ahcp_properties": len(p)}
    steps = [("in latest HUD score file", p.in_latest_vintage == 1),
             (f"latest inspection on/after {MIN_DATE}", p.last_inspection_date >= MIN_DATE),
             ("score present", p.last_inspection_score.notna()),
             ("tract assigned", p.tract_geoid_2020.notna()),
             ("geocode not ZIP centroid (location_quality != T)", p.location_quality != "T")]
    keep = pd.Series(True, index=p.index)
    log["sample_steps"] = []
    for name, m in steps:
        keep &= m.fillna(False)
        log["sample_steps"].append([name, int(keep.sum())])
    d = p.loc[keep, ["ahcp_property_id", "program", "state_abbr", "county_fips", "tract_geoid_2020", "tract_geoid_places", "last_inspection_date",
                     "last_inspection_score", "last_protocol", "total_units", "assisted_units", "location_quality"]].copy()
    # AHCP keys PLACES by tract_geoid_places (Connecticut tracts are re-keyed to the 2022 planning-region codes PLACES uses)
    d = d.merge(t.drop_duplicates("tract_geoid_places"), on="tract_geoid_places", how="left")
    d = d.merge(svi, left_on="tract_geoid_2020", right_on="FIPS", how="left")
    log["matched_places"] = int(d.places_casthma.notna().sum())
    log["matched_svi"] = int(d.EP_POV150.notna().sum())
    log["no_places_estimate_by_state"] = d[d.places_casthma.isna()].state_abbr.value_counts().to_dict()
    d = d[d.places_casthma.notna()].copy()
    log["sample_steps"].append(["PLACES current-asthma estimate present", len(d)])
    d["score"] = d.last_inspection_score.astype(float)
    d["fail"] = (d.score < 60).astype(int)
    d["score_band"] = pd.cut(d.score, [-1, 59.999, 79.999, 89.999, 101], labels=["<60", "60-79", "80-89", "90-100"]).astype(str)
    d["units"] = pd.to_numeric(d.total_units, errors="coerce")
    d.drop(columns=["FIPS"]).to_parquet(os.path.join(S.PROC, "place_properties.parquet"), index=False)
    log.update({"properties": len(d), "tracts": int(d.tract_geoid_2020.nunique()), "counties": int(d.county_fips.nunique()),
                "by_program": d.program.value_counts().to_dict(), "by_protocol": d.last_protocol.value_counts().to_dict(),
                "by_score_band": d.score_band.value_counts().to_dict(), "svi_missing_share": round(float(d.EP_POV150.isna().mean()), 4)})
    json.dump(log, open(os.path.join(S.PROC, "place_build_log.json"), "w"), indent=1)
    print(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
