# Build spec

PROJECT:   Housing Deficiencies and Asthma among Assisted and Unassisted Renters: Evidence from the American Housing Survey Healthy Homes Module. Archetype: analysis paper (pre-registered secondary analysis) with replication package.
QUESTION:  Do HUD-assisted renters face different exposure to asthma triggers than comparable unassisted renters, and do properties that fail HUD inspection sit in tracts where adult asthma is more common?
SOURCES:   AHS 2011 national PUF v3.0 and 2015 national PUF v3.1 (Census Bureau, public); AHCP v1.0 (doi:10.5281/zenodo.23200319); CDC PLACES tract data 2025 release (public domain, via AHCP); CDC/ATSDR SVI 2022 tracts (public). Accessed 2026-12-30; hashes in data/raw/PROVENANCE.txt.
UNITS:     AHS occupied renter household (2011 n=20,544; 2015 n=24,223). HUD-inspected property (n=30,489 in 19,671 tracts).
MEASURES:  Five core triggers (cockroaches, mice/rats, mold, outside leak, inside leak), three secondary (musty smell, indoor smoking, smoke incursion), trigger count, child asthma, asthma ED/urgent care; HUD assistance from administrative match; tract adult current asthma (PLACES); latest inspection score < 60.
METHODS:   Survey-weighted linear probability models with AHS replicate-weight variances (4/160); Holm across the five core triggers; property-level OLS with county fixed effects and tract-clustered CR1 errors.
OUTPUTS:   output/ahs_results.json, output/place_results.json, figures, paper (IEEE-style two-column, author's choice), STROBE checklist, medRxiv submission kit.
VENUES:    OSF Registries (plan, before outcomes) > GitHub > Zenodo (code DOI) > medRxiv (author submits; target March 2027).
VERIFY:    (1) assistance-group harmonization (2011 HUDADMIN 1+3 = project-based); (2) trigger codings and 12-month windows; (3) 2015 module weights; (4) property sample rules (latest inspection from 2022, exclude ZIP-centroid geocodes); (5) prior-knowledge statement; (6) every number in the paper against output/*.json.
LICENSE:   Code MIT; derived data and documents CC BY 4.0.
ASSUMPTIONS: sole author block as in AHCP and Project 2; IEEE-style two-column format per author; OSF registration per author.
