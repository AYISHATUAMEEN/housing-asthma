---
title: "Housing Deficiencies and Asthma among Assisted and Unassisted Renters: Evidence from the American Housing Survey Healthy Homes Module"
subtitle: "Pre-analysis plan for a secondary data analysis"
author: "Ayishatu Ameen, Independent Researcher, Hartford, Connecticut, USA (ORCID 0009-0009-9386-2526)"
date: "Plan version 1.0, 30 December 2026"
---

# 1. Study information

## 1.1 Background

Pests, dampness, mold and tobacco smoke are established triggers of asthma, and they are housing conditions. In 2015 the Department of Housing and Urban Development (HUD) assisted about 4.5 million rental units, either in a specific subsidized property (public housing or privately owned project-based Section 8) or through a Housing Choice Voucher. HUD inspects subsidized properties and publishes a 0-100 physical inspection score; a score below 60 fails. Two questions follow. Do assisted renters face different exposure to asthma triggers than comparable unassisted renters? And are the properties that fail inspection located where adult asthma is already more common?

## 1.2 Research questions

- **RQ1.** Among U.S. renter households, does the prevalence of five asthma triggers (cockroaches, mice or rats, mold, water leaks from outside, water leaks from inside) differ between households in HUD project-based assisted housing and unassisted renters, before and after adjusting for household and building characteristics?
- **RQ2.** Does the same hold for voucher households, and for three further exposures (musty smell, tobacco smoked inside the home, tobacco smoke entering from elsewhere in the building)?
- **RQ3.** Among households with children aged 5 to 17, does child asthma, and asthma emergency or urgent care among children with asthma, differ by assistance status, and is it associated with the number of triggers in the home?
- **RQ4.** Are HUD-inspected properties whose latest physical inspection failed (score below 60) located in census tracts with higher adult asthma prevalence than properties that passed, within the same county?

## 1.3 Hypotheses

All tests are two-sided at alpha = 0.05.

- **H1 (primary; RQ1).** For each core trigger *t*, the adjusted prevalence difference between HUD project-based and unassisted renter households is not zero. Five tests, Holm-adjusted as one family.
- **H2 (secondary; RQ2).** The same contrast for voucher versus unassisted households (five tests, own Holm family), and for both contrasts on the three further exposures (reported with unadjusted p-values and labelled secondary).
- **H3 (secondary; RQ3).** (a) Child asthma prevalence differs by assistance status; (b) each additional core trigger is associated with child asthma; (c) among children with asthma, emergency or urgent care differs by assistance status, and the difference changes when trigger count is added.
- **H4 (primary; RQ4).** Within counties, the tract adult current-asthma prevalence of failing properties differs from that of passing properties. One test.

We do not pre-specify a direction. Assisted housing could plausibly carry more triggers (older multifamily stock, shared walls through which pests and smoke move, deferred maintenance) or fewer (inspection, maintenance standards, the HUD smoke-free rule for public housing, with which agencies had to comply by mid-2018, after both survey waves).

# 2. Data

## 2.1 Datasets

| Dataset | Version / vintage | Access | Use |
|---|---|---|---|
| American Housing Survey (AHS) 2011 National Public Use File | PUF v3.0 (2021-05-18), CSV | Public, U.S. Census Bureau, https://www2.census.gov/programs-surveys/ahs/2011/ | RQ1-RQ3 |
| AHS 2015 National Public Use File | PUF v3.1 (2020-11-30), CSV | Public, https://www2.census.gov/programs-surveys/ahs/2015/ | RQ1-RQ3 |
| AHS value-label packages and items booklets, 2011 and 2015 | as published | Public, same locations | coding |
| Assisted Housing Condition Panel (AHCP) v1.0 | 2026-10-07 | Public, CC BY 4.0, Zenodo DOI 10.5281/ zenodo.23200319 | RQ4 property scores and tracts |
| CDC PLACES, Census Tract Data, 2025 release | released December 2025; current asthma from BRFSS 2023 | Public domain, https://data.cdc.gov/d/yjkw-uj5s (as included in AHCP) | RQ4 outcome |
| CDC/ATSDR Social Vulnerability Index 2022, U.S. tracts | 2022 (ACS 2018-2022) | Public, https://svi.cdc.gov | RQ4 covariates |

Files were obtained on 30 December 2026; sizes and SHA-256 hashes are in `data/raw/PROVENANCE.txt`.

## 2.2 Data collection (by the original data producers)

The AHS is a HUD-sponsored household survey conducted by the Census Bureau. The 2011 and 2015 national samples include an oversample of HUD-assisted units, and HUD-assistance status in both PUFs comes from matching AHS addresses to HUD administrative records (2011 variable HUDADMIN; 2015 variable HUDSUB, which combines public housing and privately owned project-based assistance for confidentiality). The 2011 Health and Safety Characteristics (Healthy Homes) module was asked of all occupied units in the national sample. In 2015 the revised module was asked of split-sample group 2, with its own weight (SP2WEIGHT) and replicate weights; the pest, mold and leak items are core items asked of all occupied units in 2015. Asthma questions ask whether a doctor or other health professional ever said any child aged 5-17 in the household has asthma, and whether that child visited an emergency room or urgent care center for asthma in the reference period.

AHCP reconstructs HUD physical inspection histories from HUD score files (2011-2026 vintages) and assigns 2020 census tracts by point-in-polygon. PLACES provides model-based tract estimates of the crude prevalence of current asthma among adults.

# 3. Prior knowledge of the data

The author built AHCP v1.0 and has seen its inspection-score distributions (for example, that 2.3 percent of NSPIRE scores equal exactly 59) and the distribution of PLACES tract values included in it. The author has not examined the association between any property score and any PLACES measure.

For this study, on 30 December 2026, before writing this plan, the following was done with the AHS and SVI files, all in code committed to the repository:

- Variable names, value labels, skip patterns and universes were read; weights and replicate weights identified.
- Counts of renter households by assistance group, weighted totals by group, and item nonresponse rates were computed (`data/processed/ahs_build_log.json`).
- One-way frequency tables (all renters or all occupied units, never by assistance group) of the trigger items were printed to check codes, and the 2015 ASTHMA item's codes were tabulated for all occupied units (1,425 yes, 5,690 no) and against the number of children, to establish its universe.
- The pipeline was run end to end with simulated outcomes: AHS outcomes replaced by random draws independent of assistance status, and PLACES values shuffled across tracts. Results from these dry runs carry no information about the real associations.

No trigger, asthma or PLACES measure has been tabulated or modelled against assistance status or inspection score.

Published work using these data that the author is aware of includes an analysis of child asthma, race and material hardship in the 2011 AHS ("Pediatric Asthma Health Disparities: Race, Hardship, Housing, and Asthma in a National Survey", *Academic Pediatrics* 2017), HUD's reports on the characteristics of HUD-assisted renters and their units from the AHS, and a 2021 *Cityscape* article on musty smells, mold and moisture in the 2015 AHS. None of these, to the author's knowledge, reports the adjusted assisted-versus-unassisted trigger contrasts or the property-score analysis planned here.

# 4. Variables

## 4.1 Unit and sample (RQ1-RQ3)

Occupied, interviewed renter households (2011 ISTATUS = 1, 2015 INTSTATUS = 1; TENURE = 2) in the 2011 and 2015 national PUFs, pooled. The 2011 and 2015 samples are independent selections (the 2015 sample was newly drawn).

## 4.2 Assistance status (exposure)

| Group | 2011 (HUDADMIN) | 2015 (HUDSUB) |
|---|---|---|
| HUD project-based | 1 public housing, 3 privately owned subsidized | 1 public housing or project-based |
| Housing Choice Voucher | 2 | 2 |
| Unassisted (reference) | 4 | 3 all other renters |

Households with a missing code are excluded (none in either file).

## 4.3 Triggers (outcomes, binary, past 12 months or survey reference period)

| Variable | 2011 coding | 2015 coding |
|---|---|---|
| Cockroaches | M12ROACH = 1 (signs in last 12 months) vs EROACH = 2 or M12ROACH = 2 | ROACH 1-4 (seen daily to a few times) vs 5 |
| Mice or rats | M12ROD = 1 vs EVROD = 2 or M12ROD = 2 | RODENT 1-4 vs 5 |
| Mold, area at least letter-size | MOLD 1 vs 2 | any of the six MOLD room items = 1 vs all 2 |
| Water leak from outside | LEAK 1 vs 2 | LEAKO 1 vs 2 |
| Water leak from inside | ILEAK 1 vs 2 | LEAKI 1 vs 2 |
| Musty smell at least monthly (secondary) | MUST 1-3 vs 4-5 | MUST 1-3 vs 4-5 (split sample 2) |
| Tobacco smoked inside (secondary) | SMKR 1 vs 2 | SMKR 1-4 vs 5 (split sample 2) |
| Smoke entering from elsewhere (secondary) | SECSMK 1-4 vs 5, among households with no indoor smoking | same, split sample 2 |
| Trigger count | sum of the five core triggers (0-5), complete cases | same |

## 4.4 Asthma outcomes (RQ3)

Child asthma: ASTHMA = 1 vs 2 (households with a child aged 5-17 who answered). Emergency or urgent care: ASTHEMR = 1 vs 2, among households answering ASTHEMR (households where ASTHMA = 1).

## 4.5 Covariates (adjusted models)

Survey year; household income as a percentage of the poverty threshold (bands below 50, 50-99, 100-199, 200-399, 400 or more; 2011 POOR, 2015 PERPOVLVL, both capped at 501); householder race and Hispanic origin (Hispanic, non-Hispanic White, Black, Asian, other or multiple); householder age (under 30, 30-44, 45-61, 62 or older); number of children under 18 (0, 1, 2, 3 or more; from the person file); household size (capped at 8); building size (1 unit, 2-4, 5-19, 20-49, 50 or more units, mobile home or other); year built (before 1950, 1950-79, 1980-99, 2000 or later); census division (9). Covariates with missing values take an "unknown" category.

Adjusted estimates answer "compared with unassisted renters of similar income, household composition and building type". Unadjusted estimates (year only) answer "what assisted renters face". Both are reported; the adjusted estimate is the confirmatory one for H1 and H2.

## 4.6 Property sample and variables (RQ4)

Unit: HUD-inspected property in AHCP v1.0 that is listed in the latest HUD score file, whose latest inspection is dated 1 January 2022 or later, with an assigned 2020 tract, a geocode that is not a ZIP-code centroid (location_quality not equal to T), and a PLACES current-asthma estimate for its tract. Kentucky and Pennsylvania drop out because PLACES 2025 has no BRFSS 2023-based estimates for those states.

Outcome: PLACES 2025 crude prevalence of current asthma among adults in the property's tract (percentage points). Exposure: latest inspection score below 60 (fail). Secondary exposures: score per 10 points; score bands below 60, 60-79, 80-89, versus 90-100. Covariates: inspection protocol (NSPIRE or UPCS), program (multifamily or public housing), county fixed effects; in a further model, SVI percentage of persons below 150 percent of poverty (EP_POV150) and percentage minority (EP_MINRTY).

# 5. Weights, missing data and outliers

AHS estimates use the published weights: 2011 WGT90GEO with REPWGT1-160 for all items; 2015 WEIGHT with REPWEIGHT1-160 for core items and SP2WEIGHT with SP2REPWGT1-160 for Healthy Homes module items. Variances use the AHS replicate formula var = (4/160) times the sum over replicates of (replicate estimate minus full-sample estimate) squared. Pooled estimates use replicate *r* in both years.

Outcomes are analysed on complete cases (item nonresponse is 0-1.7 percent for the core and module items; the smoke-incursion item's larger share reflects its skip pattern). No imputation. No outliers are possible for binary outcomes; the tract outcome is used as published.

# 6. Analyses

## 6.1 RQ1-RQ2

Weighted linear probability models, one per exposure:

trigger = b0 + b1 project + b2 voucher + covariates + e.

b1 and b2 are adjusted prevalence differences in percentage points. Unadjusted models include survey year only. Weighted prevalences by group are reported with replicate standard errors.

## 6.2 RQ3

(a) The same model for child asthma, with Healthy Homes weights. (b) Child asthma on trigger count, assistance group and covariates. (c) Emergency or urgent care, among households with a child with asthma, on assistance group and covariates, then with trigger count added; the change in b1 and b2 is reported descriptively.

## 6.3 RQ4

OLS of tract asthma prevalence on fail, protocol and program with county fixed effects; standard errors clustered by tract (CR1), because properties in the same tract share the outcome. Reported: unadjusted difference; county fixed-effects estimate (confirmatory); county fixed effects plus SVI poverty and minority share; score per 10 points; score bands; share of properties in the top quintile of tract asthma (quintiles over sample tracts, one per tract) by score band.

## 6.4 Effect sizes and power

Minimum detectable effects at 80 percent power, two-sided 5 percent, computed from the dry runs (`output/design_checks.txt`): 1.7 to 2.4 percentage points for the five core triggers (project versus unassisted), 1.6 to 2.9 for voucher versus unassisted, 2.2 to 3.3 for the secondary exposures, about 6 points for child asthma, about 12 to 13 points for emergency or urgent care, and about 0.12 percentage points of tract asthma prevalence for RQ4.

## 6.5 Inference criteria

H1: a trigger difference is called statistically significant when its Holm-adjusted p-value is below 0.05. H4: p below 0.05. Secondary hypotheses are reported with confidence intervals and unadjusted p-values and are described as secondary. A non-significant result is described by its confidence interval, not as evidence of no difference, unless the interval excludes differences larger than the minimum detectable effect.

## 6.6 Assumption checks and robustness

- Each year separately (2011, 2015).
- Multifamily buildings only (5 or more units), because assisted housing is concentrated in larger buildings.
- RQ4: county-clustered errors; rooftop-quality geocodes only (location_quality = R); NSPIRE inspections only; weighting by total units; top-quintile outcome.
- Linear probability models can predict outside 0-1; as a check, adjusted prevalence ratios from weighted Poisson models with the same covariates will be reported in a supplement.

## 6.7 Exploratory analyses (labelled as such)

- 2011 only: public housing versus privately owned project-based housing.
- Adult current smoking (PLACES) by property score, as context for RQ4.
- Any further analysis suggested by the results will be reported as exploratory.

# 7. Deviations and reporting

Any deviation from this plan will be listed in the paper with its reason. All code is public; confirmatory scripts refuse to run on real outcomes until the registration record (`docs/REGISTRATION.json`) exists.

# 8. Ethics

Secondary analysis of public, de-identified data with no interaction with participants and no access to identifiable information; not human subjects research under 45 CFR 46.102.

# 9. Timeline and outputs

Confirmatory analysis after registration; preprint on medRxiv, target March 2027; code and derived data on GitHub and Zenodo.
