# Housing Deficiencies and Asthma among Assisted and Unassisted Renters

**Status:** version 1.0 (30 December 2026), verified by the author. Plan registered on OSF (https://osf.io/am69u, doi:10.17605/OSF.IO/AM69U); confirmatory results in `output/`; preprint in `paper/`; one post-registration code correction in `docs/DEVIATIONS.md`. Archived on Zenodo: doi:10.5281/zenodo.25783966 (all versions: doi:10.5281/zenodo.25783965).

Pre-registered secondary analysis of the 2011 and 2015 American Housing Survey (AHS) Healthy Homes items and of HUD physical inspection scores linked to CDC PLACES tract asthma estimates. Author: Ayishatu Ameen (ORCID 0009-0009-9386-2526), Independent Researcher, Hartford, Connecticut.

## Questions
1. Do HUD-assisted renters (project-based; voucher) face different exposure to asthma triggers than comparable unassisted renters?
2. Do child asthma and asthma emergency care differ by assistance status?
3. Are properties that fail HUD inspection located in tracts with higher adult asthma prevalence?

## Run
Inputs (not redistributed): unzip the AHS national PUF CSVs into `data/raw/ahs2011/` and `data/raw/ahs2015/`, value-label packages into `data/raw/labels/`, `SVI_2022_US.csv` into `data/raw/`; AHCP v1.0 processed files at `../ahcp/data/processed/` (or set `AHCP_DIR`). Sources and hashes: `data/raw/PROVENANCE.txt`.

```
cd code
python 01_build_ahs.py
python 02_build_place.py
python 00_simulation_tests.py
python 04_ahs_analysis.py --dry-run
python 05_place_analysis.py --dry-run
python 03_design_checks.py
# after registration:
python 04_ahs_analysis.py
python 05_place_analysis.py
python 06_paper_numbers.py
python 07_figures.py
python 08_abstract_text.py
cd ../paper && pdflatex housing_asthma_article && pdflatex housing_asthma_article
```
Python 3.11+, numpy, pandas, scipy, statsmodels, pyarrow.

## Documents
`docs/PAP.md` / `PAP.pdf` (pre-analysis plan), `docs/OSF_FORM_TEXT.md` (registration text), `docs/OSF_GUIDE.md`, `docs/BUILD_SPEC.md`, `docs/DEVIATIONS.md`, `docs/STROBE_checklist.md`, `docs/VERIFY_CHECKLIST.md`, `docs/SUBMISSION_KIT.md`. Paper: `paper/housing_asthma_article.pdf`.

## Citation
Ameen, A. (2026). *Housing Deficiencies and Asthma among Assisted and Unassisted Renters: Evidence from the American Housing Survey Healthy Homes Module* (Preprint, Version 1.0). Zenodo. https://doi.org/10.5281/zenodo.25783966

## License
Code MIT (LICENSE). Derived data and documents CC BY 4.0. Source data are public (Census Bureau, CDC) or CC BY 4.0 (AHCP).
