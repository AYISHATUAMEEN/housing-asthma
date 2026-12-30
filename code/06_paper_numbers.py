#!/usr/bin/env python3
"""06_paper_numbers.py - every number quoted in the paper: paper/numbers.tex (macros) and paper/tables/*.tex,
from output/*.json and the processed files. Also writes paper/stats.json."""
import os, json
import numpy as np, pandas as pd
import samples as S

P = os.path.join(S.ROOT, "paper"); T = os.path.join(P, "tables"); os.makedirs(T, exist_ok=True)
A = json.load(open(os.path.join(S.OUT, "ahs_results.json")))
Q = json.load(open(os.path.join(S.OUT, "place_results.json")))
B = json.load(open(os.path.join(S.PROC, "ahs_build_log.json")))
L = json.load(open(os.path.join(S.PROC, "place_build_log.json")))
SIM = json.load(open(os.path.join(S.OUT, "simulation_tests.json")))
DC = json.load(open(os.path.join(S.OUT, "design_checks.json")))
REG = json.load(open(os.path.join(S.ROOT, "docs", "REGISTRATION.json")))
M = {}


def num(x, d=1, sign=False):
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return s.replace("-", "$-$")


def pp(x, d=1, sign=True):  # proportion -> percentage points
    return num(100 * x, d, sign)


def pct(x, d=1):
    return num(100 * x, d)


def comma(n):
    return f"{int(round(n)):,}"


def pval(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def add(name, val):
    M[name] = val


G = "group[project]"; V = "group[voucher]"
names = {"roach": "Roach", "rodent": "Rodent", "mold": "Mold", "leak_out": "LeakOut", "leak_in": "LeakIn", "musty": "Musty",
         "smoke_inside": "SmokeIn", "smoke_incursion": "Incursion", "trigger_count": "Count", "child_asthma": "ChildAsthma", "asthma_ed": "Ed"}

# samples
add("nRent", comma(B["2011"]["occupied_renter_households"] + B["2015"]["occupied_renter_households"]))
for y in ("2011", "2015"):
    b = B[y]; s = "Eleven" if y == "2011" else "Fifteen"
    add(f"nRent{s}", comma(b["occupied_renter_households"]))
    for g, gl in (("project", "P"), ("voucher", "V"), ("unassisted", "U")):
        add(f"n{gl}{s}", comma(b["group_counts_unweighted"][g]))
    add(f"wRent{s}", num(b["weighted_renter_households"] / 1e6, 1))
    add(f"wAssist{s}", num((b["weighted_by_group"]["project"] + b["weighted_by_group"]["voucher"]) / 1e6, 2))
    add(f"nHH{s}", comma(b["hh_module_sample_n"]))
for g, gl in (("project", "P"), ("voucher", "V"), ("unassisted", "U")):
    add(f"n{gl}", comma(B["2011"]["group_counts_unweighted"][g] + B["2015"]["group_counts_unweighted"][g]))
add("nChild", comma(A["H2"]["child_asthma"]["n"]["n"]))
add("nEd", comma(A["H2"]["asthma_ed"]["n"]["n"]))
add("wChild", num(A["H2"]["child_asthma"]["n"]["weighted_n"] / 1e6, 1))

# H1/H2 exposures
for fam in ("H1_core", "H1_secondary"):
    for t, r in A[fam].items():
        k = names[t]
        for g, gl in (("project", "P"), ("voucher", "V"), ("unassisted", "U")):
            add(f"prev{k}{gl}", pct(r["prevalence"][g]["mean"]))
        for c, cl in ((G, "P"), (V, "V")):
            a, u = r["adjusted"][c], r["unadjusted"][c]
            add(f"adj{k}{cl}", pp(a["b"])); add(f"adj{k}{cl}Lo", pp(a["ci"][0])); add(f"adj{k}{cl}Hi", pp(a["ci"][1]))
            add(f"adj{k}{cl}p", pval(a["p"])); add(f"unadj{k}{cl}", pp(u["b"]))
for t in S.CORE_TRIGGERS:
    add(f"holm{names[t]}P", pval(A["holm_project"][t])); add(f"holm{names[t]}V", pval(A["holm_voucher"][t]))
add("holmMinV", pval(min(A["holm_voucher"].values())))
r = A["trigger_count"]
for g, gl in (("project", "P"), ("voucher", "V"), ("unassisted", "U")):
    add(f"meanCount{gl}", num(r["prevalence"][g]["mean"], 2))
for c, cl in ((G, "P"), (V, "V")):
    a = r["adjusted"][c]; add(f"adjCount{cl}", num(a["b"], 2, True)); add(f"adjCount{cl}Lo", num(a["ci"][0], 2, True)); add(f"adjCount{cl}Hi", num(a["ci"][1], 2, True))
for t, v in A["prevalence_ratios"].items():
    for c, cl in ((G, "P"), (V, "V")):
        add(f"pr{names[t]}{cl}", num(v[c]["pr"], 2)); add(f"pr{names[t]}{cl}Lo", num(v[c]["ci"][0], 2)); add(f"pr{names[t]}{cl}Hi", num(v[c]["ci"][1], 2))

# H3
for k, key in (("ChildAsthma", "child_asthma"), ("Ed", "asthma_ed")):
    r = A["H2"][key]
    for g, gl in (("project", "P"), ("voucher", "V"), ("unassisted", "U")):
        add(f"prev{k}{gl}", pct(r["prevalence"][g]["mean"]))
    for c, cl in ((G, "P"), (V, "V")):
        a = r["adjusted"][c]
        add(f"adj{k}{cl}", pp(a["b"])); add(f"adj{k}{cl}Lo", pp(a["ci"][0])); add(f"adj{k}{cl}Hi", pp(a["ci"][1])); add(f"adj{k}{cl}p", pval(a["p"]))
t1 = A["H2"]["child_asthma_on_triggers"]
add("trigChild", pp(t1["trigger_count"]["b"])); add("trigChildLo", pp(t1["trigger_count"]["ci"][0])); add("trigChildHi", pp(t1["trigger_count"]["ci"][1])); add("trigChildp", pval(t1["trigger_count"]["p"]))
add("childTrigAdjP", pp(t1[G]["b"])); add("childTrigAdjV", pp(t1[V]["b"]))
t2 = A["H2"]["asthma_ed_with_triggers"]
add("trigEd", pp(t2["trigger_count"]["b"])); add("trigEdLo", pp(t2["trigger_count"]["ci"][0])); add("trigEdHi", pp(t2["trigger_count"]["ci"][1])); add("trigEdp", pval(t2["trigger_count"]["p"]))
add("edTrigAdjP", pp(t2[G]["b"])); add("edTrigAdjV", pp(t2[V]["b"]))

# H4
add("nProp", comma(Q["n_properties"])); add("nTract", comma(Q["n_tracts"])); add("nCounty", comma(Q["n_counties"]))
add("nPropMF", comma(L["by_program"]["MF"])); add("nPropPH", comma(L["by_program"]["PH"]))
add("nPropNspire", comma(L["by_protocol"]["NSPIRE"])); add("nPropUpcs", comma(L["by_protocol"]["UPCS"]))
for b, bl in (("<60", "Fail"), ("60-79", "Sixty"), ("80-89", "Eighty"), ("90-100", "Ninety")):
    add(f"nBand{bl}", comma(L["by_score_band"][b])); add(f"topq{bl}", pct(Q["share_in_top_quintile"][b]))
add("meanAsthFail", num(Q["means"]["1"], 2)); add("meanAsthPass", num(Q["means"]["0"], 2))
add("topqCut", num(Q["top_quintile_cutoff"], 1))
for k, key, x in (("Bone", "B1_unadjusted", "fail"), ("Btwo", "B2_primary_countyFE", "fail"), ("Bthree", "B3_countyFE_svi", "fail"),
                  ("Cont", "continuous_countyFE", "score10"), ("RobCounty", "rob_county_cluster", "fail"), ("RobRoof", "rob_rooftop_geocodes", "fail"),
                  ("RobNspire", "rob_nspire_only", "fail"), ("RobUnits", "rob_unit_weighted", "fail"), ("Smoke", "context_smoking_countyFE", "fail"),
                  ("Topq", "top_quintile_countyFE", "fail")):
    e = Q[key][0][x]
    sc = 100 if key == "top_quintile_countyFE" else 1
    d = 3 if key == "continuous_countyFE" else 2
    add(f"pl{k}", num(sc * e["b"], d, True)); add(f"pl{k}Lo", num(sc * e["ci"][0], d, True)); add(f"pl{k}Hi", num(sc * e["ci"][1], d, True))
    add(f"pl{k}se", num(sc * e["se"], 3)); add(f"pl{k}p", pval(e["p"]))
for b, bl in (("band_<60", "Fail"), ("band_60-79", "Sixty"), ("band_80-89", "Eighty")):
    e = Q["bands_countyFE"][0][b]
    add(f"band{bl}", num(e["b"], 2, True)); add(f"band{bl}Lo", num(e["ci"][0], 2, True)); add(f"band{bl}Hi", num(e["ci"][1], 2, True))
add("plBthreeN", comma(Q["B3_countyFE_svi"][1]["n"]))
add("dropPAKY", comma(L["no_places_estimate_by_state"].get("PA", 0) + L["no_places_estimate_by_state"].get("KY", 0)))
# robustness macros
for t in S.CORE_TRIGGERS:
    k = names[t]
    add(f"yr{k}Eleven", pp(A["by_year"][t]["2011"]["adjusted"][G]["b"])); add(f"yr{k}Fifteen", pp(A["by_year"][t]["2015"]["adjusted"][G]["b"]))
    add(f"mf{k}", pp(A["multifamily_only"][t]["adjusted"][G]["b"])); add(f"mf{k}Lo", pp(A["multifamily_only"][t]["adjusted"][G]["ci"][0]))
    add(f"mf{k}Hi", pp(A["multifamily_only"][t]["adjusted"][G]["ci"][1]))
# sims / design
add("simNull", pct(SIM["null_rejection_rate"])); add("simPlanted", pp(SIM["planted_mean_estimate"], 2, False)); add("simCover", pct(SIM["planted_coverage"], 0))
add("mdeLo", num(min(DC["mde_pp"][t]["project"] for t in S.CORE_TRIGGERS), 1)); add("mdeHi", num(max(DC["mde_pp"][t]["project"] for t in S.CORE_TRIGGERS), 1))
add("osfUrl", REG["osf_url"].replace("https://", "")); add("osfDoi", REG["doi"]); add("regDate", "30 December 2026")

with open(os.path.join(P, "numbers.tex"), "w") as f:
    f.write("% generated by code/06_paper_numbers.py - do not edit\n")
    for k, v in M.items():
        assert k.isalpha(), k
        f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
json.dump(M, open(os.path.join(P, "stats.json"), "w"), indent=0)

# ---------- tables
a = pd.read_parquet(os.path.join(S.PROC, "ahs_renters.parquet"),
                    columns=["group", "year", "w_core", "pov_band", "race_eth", "age_band", "n_child", "building", "built", "hh_size"])
a = a[a.group.notna()]


def wshare(d, cond):
    return 100 * (d.w_core * cond).sum() / d.w_core.sum()


rows = [("Income below poverty", lambda d: d.pov_band.isin(["<50%", "50-99%"])),
        ("Income below 50\\% of poverty", lambda d: d.pov_band == "<50%"),
        ("Householder non-Hispanic Black", lambda d: d.race_eth == "NH Black"),
        ("Householder Hispanic", lambda d: d.race_eth == "Hispanic"),
        ("Householder non-Hispanic White", lambda d: d.race_eth == "NH White"),
        ("Householder aged 62 or older", lambda d: d.age_band == "62+"),
        ("Any child under 18", lambda d: d.n_child > 0),
        ("Building with 5 or more units", lambda d: d.building.isin(["5-19 units", "20-49 units", "50+ units"])),
        ("Building with 50 or more units", lambda d: d.building == "50+ units"),
        ("Built before 1980", lambda d: d.built.isin(["pre-1950", "1950-79"]))]
lines = [r"\begin{tabular}{@{}lrrr@{}}", r"\toprule", r" & Project-based & Voucher & Unassisted \\", r"\midrule"]
for lab, fn in rows:
    lines.append(f"{lab} & " + " & ".join(f"{wshare(a[a.group == g], fn(a[a.group == g])):.1f}" for g in ("project", "voucher", "unassisted")) + r" \\")
lines += [r"\midrule", "Households, unweighted & " + " & ".join(comma((a.group == g).sum()) for g in ("project", "voucher", "unassisted")) + r" \\",
          "Households, weighted (millions)$^{a}$ & " + " & ".join(num(a[a.group == g].w_core.sum() / 2e6, 2) for g in ("project", "voucher", "unassisted")) + r" \\",
          r"\bottomrule", r"\end{tabular}"]
open(os.path.join(T, "sample.tex"), "w").write("\n".join(lines) + "\n")


def cell(e, scale=100, d=1):
    return f"{num(scale * e['b'], d, True)} [{num(scale * e['ci'][0], d, True)}, {num(scale * e['ci'][1], d, True)}]"


lab = {t: S.LABELS[t] for t in S.LABELS}
lab["mold"] = "Mold ($\\geq$ letter size)"
lines = [r"\begin{tabular}{@{}lrrrrrrr@{}}", r"\toprule",
         r" & \multicolumn{3}{c}{Weighted prevalence (\%)} & \multicolumn{2}{c}{Project-based vs unassisted} & \multicolumn{2}{c}{Voucher vs unassisted} \\",
         r"\cmidrule(lr){2-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}",
         r"Exposure & Proj. & Vouch. & Unass. & Adjusted difference [95\% CI] & Holm $p$ & Adjusted difference [95\% CI] & Holm $p$ \\", r"\midrule",
         r"\multicolumn{8}{@{}l}{\textit{Core triggers (H1, primary; H2)}} \\"]
for t in S.CORE_TRIGGERS:
    r = A["H1_core"][t]
    lines.append(f"{lab[t]} & " + " & ".join(pct(r['prevalence'][g]['mean']) for g in ('project', 'voucher', 'unassisted'))
                 + f" & {cell(r['adjusted'][G])} & {pval(A['holm_project'][t])} & {cell(r['adjusted'][V])} & {pval(A['holm_voucher'][t])} \\\\")
r = A["trigger_count"]
lines.append("Trigger count (0--5), mean & " + " & ".join(num(r['prevalence'][g]['mean'], 2) for g in ('project', 'voucher', 'unassisted'))
             + f" & {cell(r['adjusted'][G], 1, 2)} & -- & {cell(r['adjusted'][V], 1, 2)} & -- \\\\")
lines.append(r"\multicolumn{8}{@{}l}{\textit{Further exposures (H2, secondary; unadjusted $p$)}} \\")
for t in S.SECONDARY_TRIGGERS:
    r = A["H1_secondary"][t]
    lines.append(f"{lab[t]} & " + " & ".join(pct(r['prevalence'][g]['mean']) for g in ('project', 'voucher', 'unassisted'))
                 + f" & {cell(r['adjusted'][G])} & {pval(r['adjusted'][G]['p'])} & {cell(r['adjusted'][V])} & {pval(r['adjusted'][V]['p'])} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
open(os.path.join(T, "triggers.tex"), "w").write("\n".join(lines) + "\n")

# asthma table
lines = [r"\begin{tabular}{@{}lrr@{}}", r"\toprule", r" & Child asthma & ED or urgent care$^{b}$ \\", r"\midrule",
         r"\multicolumn{3}{@{}l}{\textit{Weighted prevalence (\%)}} \\"]
for g, gl in (("project", "Project-based"), ("voucher", "Voucher"), ("unassisted", "Unassisted")):
    lines.append(f"\\quad {gl} & {pct(A['H2']['child_asthma']['prevalence'][g]['mean'])} & {pct(A['H2']['asthma_ed']['prevalence'][g]['mean'])} \\\\")
lines.append(r"\multicolumn{3}{@{}l}{\textit{Adjusted difference vs unassisted, pp [95\% CI]}} \\")
for c, cl in ((G, "Project-based"), (V, "Voucher")):
    lines.append(f"\\quad {cl} & {cell(A['H2']['child_asthma']['adjusted'][c])} & {cell(A['H2']['asthma_ed']['adjusted'][c])} \\\\")
lines.append(r"\multicolumn{3}{@{}l}{\textit{With trigger count added}} \\")
lines.append(f"\\quad Per additional trigger & {cell(t1['trigger_count'])} & {cell(t2['trigger_count'])} \\\\")
for c, cl in ((G, "Project-based"), (V, "Voucher")):
    lines.append(f"\\quad {cl} & {cell(t1[c])} & {cell(t2[c])} \\\\")
lines += [r"\midrule", f"Households & {comma(A['H2']['child_asthma']['n']['n'])} & {comma(A['H2']['asthma_ed']['n']['n'])} \\\\", r"\bottomrule", r"\end{tabular}"]
open(os.path.join(T, "asthma.tex"), "w").write("\n".join(lines) + "\n")

# place table
def pc(e, d=2):
    return f"{num(e['b'], d, True)} ({num(e['se'], 3)})"


lines = [r"\begin{tabular}{@{}lrrr@{}}", r"\toprule", r"Specification & Estimate (SE) & $p$ & $N$ \\", r"\midrule"]
spec = [("Unadjusted", "B1_unadjusted", "fail"), ("County FE (primary, H4)", "B2_primary_countyFE", "fail"),
        ("County FE + SVI poverty, minority", "B3_countyFE_svi", "fail"), ("Score, per 10 points", "continuous_countyFE", "score10"),
        ("County-clustered SE", "rob_county_cluster", "fail"), ("Rooftop geocodes only", "rob_rooftop_geocodes", "fail"),
        ("NSPIRE inspections only", "rob_nspire_only", "fail"), ("Weighted by units", "rob_unit_weighted", "fail")]
for lb, key, x in spec:
    e, n = Q[key][0][x], Q[key][1]["n"]
    lines.append(f"{lb} & {pc(e, 3 if x == 'score10' else 2)} & {pval(e['p'])} & {comma(n)} \\\\")
lines.append(r"\multicolumn{4}{@{}l}{\textit{Score bands, county FE (reference 90--100)}} \\")
for b, bl in (("band_<60", "Below 60"), ("band_60-79", "60--79"), ("band_80-89", "80--89")):
    e = Q["bands_countyFE"][0][b]; lines.append(f"\\quad {bl} & {pc(e)} & {pval(e['p'])} & {comma(Q['bands_countyFE'][1]['n'])} \\\\")
e = Q["top_quintile_countyFE"][0]["fail"]
lines.append(f"Top-quintile tract (pp), county FE & {num(100 * e['b'], 1, True)} ({num(100 * e['se'], 1)}) & {pval(e['p'])} & {comma(Q['top_quintile_countyFE'][1]['n'])} \\\\")
e = Q["context_smoking_countyFE"][0]["fail"]
lines.append(f"Context: tract adult smoking & {pc(e)} & {pval(e['p'])} & {comma(Q['context_smoking_countyFE'][1]['n'])} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
open(os.path.join(T, "place.tex"), "w").write("\n".join(lines) + "\n")

# robustness table (AHS)
lines = [r"\begin{tabular}{@{}lrrrr@{}}", r"\toprule", r"Trigger & 2011 & 2015 & Multifamily (5+ units) & Prevalence ratio [95\% CI] \\", r"\midrule"]
for t in S.CORE_TRIGGERS:
    pr = A["prevalence_ratios"][t][G]
    lines.append(f"{lab[t]} & {num(100 * A['by_year'][t]['2011']['adjusted'][G]['b'], 1, True)} & {num(100 * A['by_year'][t]['2015']['adjusted'][G]['b'], 1, True)}"
                 f" & {num(100 * A['multifamily_only'][t]['adjusted'][G]['b'], 1, True)} & {num(pr['pr'], 2)} [{num(pr['ci'][0], 2)}, {num(pr['ci'][1], 2)}] \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
open(os.path.join(T, "robust.tex"), "w").write("\n".join(lines) + "\n")

# exploratory 2011 PH vs private
lines = [r"\begin{tabular}{@{}lr@{}}", r"\toprule", r"Trigger & Public minus private [95\% CI] \\", r"\midrule"]
for t in S.CORE_TRIGGERS:
    e = A["exploratory_2011_public_vs_private"][t]["public_minus_private"]
    lines.append(f"{lab[t]} & {cell(e)} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
open(os.path.join(T, "explore2011.tex"), "w").write("\n".join(lines) + "\n")
print(f"{len(M)} macros; tables: sample, triggers, asthma, place, robust, explore2011")
