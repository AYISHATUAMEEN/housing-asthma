#!/usr/bin/env python3
"""01_build_ahs.py - harmonized renter-household file from the 2011 and 2015 AHS national PUFs.

Input:  data/raw/ahs2011/{household,person}.csv, data/raw/ahs2015/{household,person}.csv (unzipped PUFs)
Output: data/processed/ahs_renters.parquet  (one row per occupied renter household, both years)
        data/processed/ahs_build_log.json   (row counts and item nonresponse, no outcome-by-group tabulations)
"""
import os, json
import numpy as np, pandas as pd
import samples as S

TRIG = S.CORE_TRIGGERS + S.SECONDARY_TRIGGERS


def read(path, cols):
    d = pd.read_csv(path, usecols=lambda c: c in cols, dtype=str)
    return d.apply(lambda s: s.str.strip("'").str.strip())


def yn(s, yes=("1",), no=("2",)):
    out = pd.Series(np.nan, index=s.index)
    out[s.isin(yes)] = 1.0
    out[s.isin(no)] = 0.0
    return out


def freq_any(s):  # 1 daily .. 4 a few times -> 1, 5 never -> 0
    return yn(s, yes=("1", "2", "3", "4"), no=("5",))


def freq_monthly(s):  # at least monthly
    return yn(s, yes=("1", "2", "3"), no=("4", "5"))


def kids_from_person(path):
    p = read(path, ["CONTROL", "AGE"])
    p["AGE"] = pd.to_numeric(p.AGE, errors="coerce")
    g = p.groupby("CONTROL").AGE
    return pd.DataFrame({"n_child": g.apply(lambda a: int((a < 18).sum())), "n_child_5_17": g.apply(lambda a: int(((a >= 5) & (a < 18)).sum()))})


def bands_building(units, mobile):
    b = pd.Series("unknown", index=units.index)
    b[units == 1] = "1 unit"
    b[(units >= 2) & (units <= 4)] = "2-4 units"
    b[(units >= 5) & (units <= 19)] = "5-19 units"
    b[(units >= 20) & (units <= 49)] = "20-49 units"
    b[units >= 50] = "50+ units"
    b[mobile] = "mobile/other"
    return b


def bands_built(y):
    b = pd.Series("unknown", index=y.index)
    b[y < 1950] = "pre-1950"; b[(y >= 1950) & (y < 1980)] = "1950-79"
    b[(y >= 1980) & (y < 2000)] = "1980-99"; b[y >= 2000] = "2000+"
    return b


def common_covariates(d, pov, age, race, hisp, size):
    d["pov_pct"] = pd.to_numeric(pov, errors="coerce").clip(upper=501)
    d["pov_band"] = pd.cut(d.pov_pct, [-1, 49.999, 99.999, 199.999, 399.999, 10 ** 9],
                           labels=[b[2] for b in S.POVERTY_BANDS]).astype(str).replace("nan", "unknown")
    a = pd.to_numeric(age, errors="coerce")
    d["age_band"] = pd.cut(a, [0, 29, 44, 61, 200], labels=["<30", "30-44", "45-61", "62+"]).astype(str).replace("nan", "unknown")
    r = race.str.zfill(2)
    d["race_eth"] = np.select([hisp == "1", r == "01", r == "02", r == "04"], ["Hispanic", "NH White", "NH Black", "NH Asian"], "NH other/multiple")
    d["hh_size"] = pd.to_numeric(size, errors="coerce").clip(upper=8)
    return d


def build_2011():
    cols = ["CONTROL", "ISTATUS", "TENURE", "HUDADMIN", "WGT90GEO", "DIVISION", "METRO3", "POOR", "HHAGE", "HHRACE", "HHSPAN",
            "PER", "NUNIT2", "NUNITS", "BUILT", "EROACH", "M12ROACH", "EVROD", "M12ROD", "MOLD", "LEAK", "ILEAK", "MUST", "SMKR",
            "SECSMK", "ASTHMA", "ASTHEMR"] + [f"REPWGT{i}" for i in range(1, 161)]
    h = read(os.path.join(S.RAW, "ahs2011", "household.csv"), cols)
    n_all = len(h)
    h = h[(h.ISTATUS == "1") & (h.TENURE == "2")].copy()
    d = pd.DataFrame({"control": "2011-" + h.CONTROL, "year": 2011}, index=h.index)
    d["group"] = h.HUDADMIN.map({"1": "project", "3": "project", "2": "voucher", "4": "unassisted"})
    d["project_type_2011"] = h.HUDADMIN.map({"1": "public housing", "3": "private project-based"})
    # triggers
    d["roach"] = np.where(h.M12ROACH == "1", 1.0, np.where(h.EROACH.isin(["1", "2"]), 0.0, np.nan))
    d["rodent"] = np.where(h.M12ROD == "1", 1.0, np.where(h.EVROD.isin(["1", "2"]), 0.0, np.nan))
    d["mold"] = yn(h.MOLD); d["leak_out"] = yn(h.LEAK); d["leak_in"] = yn(h.ILEAK)
    d["musty"] = freq_monthly(h.MUST)
    d["smoke_inside"] = yn(h.SMKR)
    d["smoke_incursion"] = freq_any(h.SECSMK)
    d["child_asthma"] = yn(h.ASTHMA); d["asthma_ed"] = yn(h.ASTHEMR)
    d = common_covariates(d, h.POOR, h.HHAGE, h.HHRACE, h.HHSPAN, h.PER)
    units = pd.to_numeric(h.NUNITS, errors="coerce")
    units = units.where(h.NUNIT2 == "3", 1.0)
    d["building"] = bands_building(units, h.NUNIT2 == "4")
    d["built"] = bands_built(pd.to_numeric(h.BUILT, errors="coerce"))
    d["division"] = h.DIVISION
    d["w_core"] = pd.to_numeric(h.WGT90GEO); d["w_hh"] = d.w_core
    R = h[[f"REPWGT{i}" for i in range(1, 161)]].apply(pd.to_numeric).to_numpy()
    kids = kids_from_person(os.path.join(S.RAW, "ahs2011", "person.csv"))
    d = d.assign(**kids.reindex(h.CONTROL).reset_index(drop=True).set_index(d.index))
    return d, R, R.copy(), n_all


def build_2015():
    cols = ["CONTROL", "INTSTATUS", "TENURE", "HUDSUB", "SPLITSAMP", "WEIGHT", "SP2WEIGHT", "DIVISION", "PERPOVLVL", "HHAGE", "HHRACE",
            "HHSPAN", "NUMPEOPLE", "BLD", "YRBUILT", "ROACH", "RODENT", "MOLDKITCH", "MOLDBATH", "MOLDBEDRM", "MOLDBASEM", "MOLDLROOM",
            "MOLDOTHER", "LEAKO", "LEAKI", "MUST", "SMKR", "SECSMK", "ASTHMA", "ASTHEMR"] + \
           [f"REPWEIGHT{i}" for i in range(1, 161)] + [f"SP2REPWGT{i}" for i in range(1, 161)]
    h = read(os.path.join(S.RAW, "ahs2015", "household.csv"), cols)
    n_all = len(h)
    h = h[(h.INTSTATUS == "1") & (h.TENURE == "2")].copy()
    d = pd.DataFrame({"control": "2015-" + h.CONTROL, "year": 2015}, index=h.index)
    d["group"] = h.HUDSUB.map({"1": "project", "2": "voucher", "3": "unassisted"})
    d["project_type_2011"] = np.nan
    d["roach"] = freq_any(h.ROACH); d["rodent"] = freq_any(h.RODENT)
    m = h[["MOLDKITCH", "MOLDBATH", "MOLDBEDRM", "MOLDBASEM", "MOLDLROOM", "MOLDOTHER"]]
    d["mold"] = np.where((m == "1").any(axis=1), 1.0, np.where((m == "2").all(axis=1), 0.0, np.nan))
    d["leak_out"] = yn(h.LEAKO); d["leak_in"] = yn(h.LEAKI)
    sp2 = h.SPLITSAMP == "2"
    d["musty"] = freq_monthly(h.MUST).where(sp2)
    d["smoke_inside"] = freq_any(h.SMKR).where(sp2)
    d["smoke_incursion"] = freq_any(h.SECSMK).where(sp2)
    d["child_asthma"] = yn(h.ASTHMA).where(sp2); d["asthma_ed"] = yn(h.ASTHEMR).where(sp2)
    d = common_covariates(d, h.PERPOVLVL, h.HHAGE, h.HHRACE, h.HHSPAN, h.NUMPEOPLE)
    bld = pd.to_numeric(h.BLD, errors="coerce")
    units = bld.map({2: 1, 3: 1, 4: 2, 5: 3, 6: 5, 7: 10, 8: 20, 9: 50})
    d["building"] = bands_building(units, bld.isin([1, 10]))
    d["built"] = bands_built(pd.to_numeric(h.YRBUILT, errors="coerce"))
    d["division"] = h.DIVISION
    d["w_core"] = pd.to_numeric(h.WEIGHT); d["w_hh"] = pd.to_numeric(h.SP2WEIGHT)
    Rc = h[[f"REPWEIGHT{i}" for i in range(1, 161)]].apply(pd.to_numeric).to_numpy()
    Rh = h[[f"SP2REPWGT{i}" for i in range(1, 161)]].apply(pd.to_numeric).to_numpy()
    kids = kids_from_person(os.path.join(S.RAW, "ahs2015", "person.csv"))
    d = d.assign(**kids.reindex(h.CONTROL).reset_index(drop=True).set_index(d.index))
    return d, Rc, Rh, n_all


def main():
    os.makedirs(S.PROC, exist_ok=True)
    parts, log = [], {}
    for y, f in ((2011, build_2011), (2015, build_2015)):
        d, Rc, Rh, n_all = f()
        rc = pd.DataFrame(Rc, columns=[f"rc{i}" for i in range(1, 161)], index=d.index)
        rh = pd.DataFrame(Rh, columns=[f"rh{i}" for i in range(1, 161)], index=d.index)
        d = pd.concat([d.reset_index(drop=True), rc.reset_index(drop=True), rh.reset_index(drop=True)], axis=1)
        log[str(y)] = {"housing_units_in_puf": n_all, "occupied_renter_households": len(d),
                       "group_counts_unweighted": d.group.value_counts(dropna=False).to_dict(),
                       "weighted_renter_households": round(float(d.w_core.sum())),
                       "weighted_by_group": {k: round(float(v)) for k, v in d.groupby("group").w_core.sum().items()},
                       "item_nonresponse_share": {t: round(float(d.loc[d[("w_hh" if t in S.SECONDARY_TRIGGERS else "w_core")] > 0, t].isna().mean()), 4) for t in TRIG},
                       "hh_module_sample_n": int((d.w_hh > 0).sum()),
                       "child_asthma_universe_n": int(d.child_asthma.notna().sum()),
                       "asthma_ed_universe_n": int(d.asthma_ed.notna().sum()),
                       "n_child_5_17_gt0": int((d.n_child_5_17 > 0).sum())}
        parts.append(d)
    a = pd.concat(parts, ignore_index=True)
    for c in ["n_child", "n_child_5_17"]:
        a[c] = a[c].fillna(0).astype(int)
    a["child_band"] = pd.cut(a.n_child, [-1, 0, 1, 2, 99], labels=["0", "1", "2", "3+"]).astype(str)
    # SECSMK is asked only where no one smokes inside (2011) or not daily (2015); harmonize to households with no indoor smoking
    a.loc[a.smoke_inside != 0, "smoke_incursion"] = np.nan
    a.to_parquet(os.path.join(S.PROC, "ahs_renters.parquet"), index=False)
    json.dump(log, open(os.path.join(S.PROC, "ahs_build_log.json"), "w"), indent=1)
    print(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
