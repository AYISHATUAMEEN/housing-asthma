# Author verification checklist (complete before anything is posted)

Tick each item yourself. Nothing goes to medRxiv, Zenodo or a journal until you write "verified" in your own words.

## Data and definitions
- [ ] Assistance groups: 2011 HUDADMIN 1+3 = project-based, 2 = voucher, 4 = unassisted; 2015 HUDSUB 1/2/3 (Appendix A).
- [ ] Trigger codings and 12-month windows match the AHS items booklets (`data/raw/AHS_2011_Items_Booklet.pdf`, `AHS 2015 Items Booklet.pdf`).
- [ ] 2015 Healthy Homes items use split-sample group 2 and SP2WEIGHT.
- [ ] Property sample rules (latest HUD score file, inspection from 2022, tract, not ZIP centroid, PLACES present) are what you intend.

## Reproduction
- [ ] Run the scripts in README order (or ask Claude to rerun) and confirm `output/ahs_results.json` and `output/place_results.json` are unchanged.
- [ ] Spot-check three numbers in the paper against `paper/stats.json`: the cockroach difference, the child-asthma prevalence by group, the failing-property estimate.
- [ ] Spot-check five properties in `data/processed/place_properties.parquet` against HUD's score file and the PLACES map (one failing, one in Connecticut, one public housing).

## Claims
- [ ] Every sentence in the Abstract, Discussion and Conclusion is supported by Tables II-V or the figures.
- [ ] The interpretation of the voucher child-asthma difference (marker of need, not program effect) is one you agree with.
- [ ] The Declarations section (deviation, AI use, funding, competing interests, ethics) is true.
- [ ] References: open each one and confirm it says what the sentence citing it says.

## Prose
- [ ] Revise any passage that does not read in your own voice.

Completed: the author confirmed verification on 30 December 2026. Claude then removed the draft markings (`code/07_figures.py --final`), rebuilt, runs the publication gate, archives the release on Zenodo, and finalizes the medRxiv kit.
