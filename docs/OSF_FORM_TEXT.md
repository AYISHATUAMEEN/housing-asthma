# OSF registration: paste-ready text, field by field

Template: **Secondary Data Preregistration**. Attach `PAP.pdf` (the authoritative plan), `design_checks.txt`, and `code.zip` in the project's Files before you start the registration. Every answer below is taken from the plan; if you change anything, tell Claude first so code and plan stay identical.

---

## Title
Housing Deficiencies and Asthma among Assisted and Unassisted Renters: Evidence from the American Housing Survey Healthy Homes Module

## Description
Pre-registered secondary analysis of the 2011 and 2015 American Housing Survey national public use files and of HUD physical inspection scores (Assisted Housing Condition Panel v1.0) linked to CDC PLACES tract asthma estimates. We test whether HUD-assisted renters face different exposure to asthma triggers (cockroaches, rodents, mold, water leaks, musty smells, tobacco smoke) than comparable unassisted renters, whether child asthma and asthma emergency care differ by assistance status, and whether properties that fail HUD inspection are located in census tracts with higher adult asthma prevalence.

## Contributors
Ayishatu Ameen (ORCID 0009-0009-9386-2526), Independent Researcher, Hartford, Connecticut, USA.

---

## Study information

### Research questions
RQ1. Among U.S. renter households, does the prevalence of five asthma triggers (cockroaches, mice or rats, mold of at least letter-size area, water leaks from outside, water leaks from inside; past 12 months) differ between households in HUD project-based assisted housing (public housing or privately owned project-based) and unassisted renters, before and after adjusting for household and building characteristics?
RQ2. Does the same hold for Housing Choice Voucher households, and for three further exposures (musty smell at least monthly, tobacco smoked inside the home, tobacco smoke entering from elsewhere in the building)?
RQ3. Among households with children aged 5-17, does child asthma, and asthma emergency or urgent care among children with asthma, differ by assistance status, and is it associated with the number of triggers in the home?
RQ4. Are HUD-inspected properties whose latest physical inspection failed (score below 60) located in census tracts with higher adult current-asthma prevalence than properties that passed, within the same county?

### Hypotheses
All tests two-sided, alpha = 0.05; no direction is pre-specified.
H1 (primary). For each of the five core triggers, the adjusted prevalence difference between HUD project-based and unassisted renter households is not zero. Five tests, Holm-adjusted as one family.
H2 (secondary). The same contrast for voucher versus unassisted households (five tests, own Holm family); both contrasts for musty smell, indoor smoking and smoke incursion (unadjusted p-values, labelled secondary).
H3 (secondary). (a) Child asthma prevalence differs by assistance status; (b) trigger count is associated with child asthma; (c) among children with asthma, emergency or urgent care differs by assistance status, and the difference changes when trigger count is added.
H4 (primary). Within counties, tract adult current-asthma prevalence (CDC PLACES 2025) differs between properties whose latest HUD inspection failed and those that passed. One test.

---

## Data description

### Name of the dataset(s)
(1) American Housing Survey 2011 National Public Use File, v3.0; (2) American Housing Survey 2015 National Public Use File, v3.1; (3) Assisted Housing Condition Panel (AHCP) v1.0; (4) CDC PLACES Census Tract Data, 2025 release (current asthma, adults); (5) CDC/ATSDR Social Vulnerability Index 2022, U.S. census tracts.

### Is the data openly available?
Yes. All five are public.

### Data access
AHS: https://www2.census.gov/programs-surveys/ahs/2011/ and https://www2.census.gov/programs-surveys/ahs/2015/ (Census Bureau). AHCP: doi:10.5281/zenodo.23200319 (CC BY 4.0). PLACES: https://data.cdc.gov/d/yjkw-uj5s (public domain; the tract values used are those included in AHCP v1.0). SVI: https://svi.cdc.gov/Documents/Data/2022/csv/states/SVI_2022_US.csv.

### Data identifier or DOI
AHCP: 10.5281/zenodo.23200319. The AHS, PLACES and SVI files have no DOI; their URLs, sizes and SHA-256 hashes are recorded in data/raw/PROVENANCE.txt of the project repository.

### Access date
30 December 2026.

### Data collection
The AHS is a HUD-sponsored household survey conducted by the U.S. Census Bureau. The 2011 and 2015 national samples are independent selections and include an oversample of HUD-assisted units. HUD-assistance status comes from matching AHS addresses to HUD administrative records (2011 variable HUDADMIN; 2015 variable HUDSUB, which combines public housing and privately owned project-based assistance). The 2011 Healthy Homes module was asked of all occupied units; in 2015 the revised module was asked of split-sample group 2 (weight SP2WEIGHT), while pest, mold and leak items were core items for all occupied units. Asthma items ask whether a doctor or other health professional ever said a child aged 5-17 in the household has asthma, and whether that child visited an emergency room or urgent care center for asthma in the reference period. AHCP reconstructs HUD physical inspection histories from HUD score files (2011-2026 vintages) and assigns 2020 census tracts. PLACES gives model-based tract estimates of adult current asthma prevalence from BRFSS 2023; Kentucky and Pennsylvania have no 2023-based estimates.

### Codebook
AHS value-label packages and items booklets (2011, 2015), published with the PUFs; AHCP codebook (docs/CODEBOOK.md in the AHCP release); PLACES and SVI documentation on the CDC sites. Harmonized definitions for this study: Section 4 of the attached plan.

---

## Variables

### Manipulated variables
None. Observational secondary data.

### Measured variables
Exposure (RQ1-RQ3): HUD assistance group, from administrative match: project-based (2011 HUDADMIN 1 or 3; 2015 HUDSUB 1), voucher (2011 HUDADMIN 2; 2015 HUDSUB 2), unassisted (2011 HUDADMIN 4; 2015 HUDSUB 3; reference).
Outcomes (binary): cockroaches (2011 M12ROACH = 1 vs no; 2015 ROACH seen daily to a few times vs no signs); mice or rats (2011 M12ROD; 2015 RODENT, same coding); mold at least letter-size (2011 MOLD; 2015 any of six room items); water leak from outside (2011 LEAK; 2015 LEAKO); water leak from inside (2011 ILEAK; 2015 LEAKI); musty smell at least monthly (MUST 1-3 vs 4-5); tobacco smoked inside (2011 SMKR yes; 2015 SMKR any frequency); smoke entering from elsewhere (SECSMK any frequency vs never, among households with no indoor smoking); trigger count (sum of the five core triggers); child asthma (ASTHMA 1 vs 2); asthma emergency or urgent care (ASTHEMR 1 vs 2, among households with a child with asthma).
Covariates: survey year; income as percent of poverty (five bands); householder race and Hispanic origin (five groups); householder age (four bands); number of children under 18 (0/1/2/3+); household size (capped at 8); building size (six bands); year built (four bands); census division. Missing covariate values take an "unknown" category.
RQ4: unit = HUD-inspected property; outcome = PLACES 2025 tract crude prevalence of current asthma among adults (percentage points); exposure = latest inspection score below 60; secondary exposures = score per 10 points and score bands (<60, 60-79, 80-89 vs 90-100); covariates = inspection protocol (NSPIRE/UPCS), program (multifamily/public housing), county fixed effects, and in a further model SVI percent below 150% of poverty (EP_POV150) and percent minority (EP_MINRTY).

### Inclusion and exclusion criteria
RQ1-RQ3: occupied, interviewed renter households in the 2011 and 2015 national PUFs (2011 ISTATUS = 1, 2015 INTSTATUS = 1, TENURE = 2); 20,544 (2011) and 24,223 (2015). Healthy Homes module items in 2015 use split-sample group 2 only. Asthma analyses: households answering the child-asthma item.
RQ4: AHCP properties listed in the latest HUD score file, latest inspection on or after 1 January 2022, tract assigned, geocode not a ZIP-code centroid, and a PLACES estimate for the tract: 30,489 properties in 19,671 tracts and 2,548 counties.

### Missing data
Complete-case analysis of each outcome (item nonresponse 0-1.7% for core and module items; the smoke-incursion item is asked only where no one smokes inside). No imputation.

### Outliers
Not applicable to binary outcomes; tract prevalence used as published.

### Weights
AHS: 2011 WGT90GEO with REPWGT1-160; 2015 WEIGHT with REPWEIGHT1-160 for core items, SP2WEIGHT with SP2REPWGT1-160 for module items. Variance = (4/160) x sum over replicates of (replicate estimate - full-sample estimate)^2. RQ4 properties unweighted (unit-weighted as robustness).

---

## Knowledge of data

### Prior publication or dissemination
The author built and published AHCP v1.0 (doi:10.5281/zenodo.23200319), which includes HUD inspection scores and the PLACES tract measures, and has seen the distributions of both separately. Published work the author knows of: an analysis of child asthma, race and material hardship in the 2011 AHS (Academic Pediatrics 2017); HUD reports on the characteristics of HUD-assisted renters and their units from the AHS; a 2021 Cityscape article on musty smells, mold and moisture in the 2015 AHS. None reports the contrasts planned here, to the author's knowledge.

### Prior knowledge
On 30 December 2026, before writing the plan: variable names, labels, skip patterns, universes and weights were read; counts and weighted totals of renter households by assistance group and item nonresponse rates were computed; one-way frequency tables of trigger items (all renters or all occupied units, never by assistance group) were printed to check codes; the 2015 child-asthma item was tabulated for all occupied units (1,425 yes, 5,690 no) and against number of children to establish its universe. The full pipeline was run with simulated outcomes (AHS outcomes replaced by random draws independent of assistance; PLACES values shuffled across tracts). No trigger, asthma or PLACES measure has been tabulated or modelled against assistance status or inspection score. The confirmatory scripts refuse to run on real outcomes until this registration exists.

---

## Analyses

### Statistical models
RQ1-RQ2: weighted linear probability models, one per exposure: trigger = b0 + b1 project + b2 voucher + covariates; b1 and b2 are adjusted prevalence differences. Unadjusted models include survey year only. Weighted prevalences by group with replicate standard errors. Years pooled.
RQ3: same model for child asthma; child asthma on trigger count + group + covariates; emergency or urgent care among households with a child with asthma, on group + covariates, then adding trigger count.
RQ4: OLS of tract asthma prevalence on fail + protocol + program with county fixed effects, CR1 standard errors clustered by tract. Also unadjusted; county FE + SVI poverty and minority; score per 10 points; score bands; share of properties in the top quintile of tract asthma by score band.

### Transformations
Binary recodes and bands as listed under Variables; no other transformations.

### Inference criteria
Two-sided alpha = 0.05. H1: Holm-adjusted p < 0.05 across the five triggers. H4: p < 0.05. Secondary hypotheses reported with 95% confidence intervals and unadjusted p-values, labelled secondary. A non-significant result is described by its confidence interval, not as no difference, unless the interval excludes differences larger than the minimum detectable effect.

### Data exclusion
Only the inclusion criteria above.

### Missing data (analysis)
Complete cases per outcome.

### Statistical power / effect size
Minimum detectable effects (80% power, two-sided 5%), from simulated-outcome runs on the real design: 1.7-2.4 percentage points for the five core triggers (project vs unassisted); 1.6-2.9 (voucher vs unassisted); 2.2-3.3 for the secondary exposures; about 6 points for child asthma; about 12-13 points for emergency or urgent care; about 0.12 percentage points of tract asthma prevalence for RQ4.

### Assumption violation / robustness
Each survey year separately; multifamily buildings (5+ units) only; adjusted prevalence ratios from weighted Poisson models with the same covariates (supplement). RQ4: county-clustered errors; rooftop-quality geocodes only; NSPIRE inspections only; weighting by total units; top-quintile outcome.

### Exploratory analysis
2011 only: public housing versus privately owned project-based housing. PLACES adult current smoking by property score, as context. Any further analysis will be labelled exploratory.

---

## Other
Deviations from the plan will be listed in the paper with reasons. Code: https://github.com/AYISHATUAMEEN/housing-asthma. Ethics: secondary analysis of public de-identified data; not human subjects research (45 CFR 46.102). Target: medRxiv preprint, March 2027. The attached PAP.pdf is the authoritative plan.
