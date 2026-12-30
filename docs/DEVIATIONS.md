# Deviations from the registered plan (osf.io/am69u)

## 1. Code correction: trigger-count term in H3b and H3c (30 December 2026)
**What happened.** In the first confirmatory run (commit "Confirmatory results, first run"), the models for H3b (child asthma on trigger count) and H3c (emergency or urgent care with trigger count added) returned no trigger-count coefficient. Trigger count is missing for 35 of the 8,254 households in the child-asthma sample (one of the five triggers unanswered). The model-building helper dropped any column with zero or undefined variance, and a column containing missing values has undefined variance, so it silently removed the trigger-count term instead of removing those 35 households. No other model contains a predictor with missing values; all other estimates are unchanged.
**Correction.** Models now use complete cases on numeric predictors, as the plan specifies ("trigger count is computed only when all five triggers are observed"), and the helper stops with an error if any model term contains missing values. Both runs are in the Git history.
**Effect.** H3b and H3c now report the trigger-count coefficient as registered. Nothing else changed.
