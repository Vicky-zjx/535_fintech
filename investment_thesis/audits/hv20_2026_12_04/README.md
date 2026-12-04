# Frozen HV20 audit — December 4, 2026

This preserves the completed read-only audit's method. `aggregate_audit.json`
was copied unchanged into the original local research workspace; the full report
is not included in this public release. It contains aggregate
counts, means, confidence intervals and provenance hashes, not prices, RIC
quotes, daily observation paths or credentials. No result is newly optimized.
The full archive is local; it is not fetched by the webpage or daily refresh.
Only the brief aggregate findings already described in the page are repeated here.

`audit_hv.py` retains the original numerical calculation. Only file handling
is made portable: infer the repository root, accept a private input path and
require a new output filename. Existing outputs cannot be overwritten.

```sh
# Use the existing licensed private download; no network request is made.
.venv/bin/python -B investment_thesis/audits/hv20_2026_12_04/audit_hv.py \
  --private-history /absolute/private/path/historical_download.json \
  --output /absolute/private/path/new_hv_audit.json
```

Alternatively set `THESIS_PRIVATE_HISTORY` locally. Do not put credentials or
raw data into this folder. The script also requires the existing local frozen
reference and fixed research JSON; it must not recreate them from newer data.
The numerical report must match the archived report, and the script verifies
that its original input bytes remain unchanged. No `build` or `refresh` call,
production execution, download, commit or deployment is performed.

## Fixed comparison

Only the HV20 ≤45% admission ceiling is removed in an in-memory counterfactual.
Trend, R5, dates, indicator validity and mature-outcome requirements are kept.
This is technical stock-risk eligibility, not a replay of option orders,
capital ranking, premiums, assignments or portfolio returns. Daily sampling
overlaps; the existing seven-session non-overlap design is also preserved.

| Mature daily observations | Three-year: original → no ceiling | Five-year: original → no ceiling |
|---|---:|---:|
| BAC | 479 → 479 | 606 → 606 |
| KO | 440 → 440 | 642 → 642 |
| PFE | 276 → 276 | 366 → 381 |
| F | 305 → 356 | 397 → 498 |

Five-year PFE/F subsequent 3% decline-frequency changes are approximately +1.28
and +2.49 percentage points. Primary paired 95% intervals are approximately
[−0.0817, +2.5210] and [−1.2409, +6.3029] pp. Positive here means increased
risk after removal, unlike the original study's unfiltered-minus-filtered
convention. Both intervals contain zero; PFE has only 15 restored daily
observations and three restored non-overlapping observations.

Original study windows end November 23, 2026; their starts are November 23,
2023 (first session November 24) and November 24, 2021. There are 746 and
1,248 complete mature daily paths per stock; the final six signals remain
unmatured. The bootstrap uses the existing joint date blocks, PCG64 seed,
5,000 draws and block sensitivities, not independent pooling of four stocks.
Every original daily and non-overlap sample count, event count, risk frequency
and mean downside is reconciled to the retained fixed-study record.

The submission keeps the original production rules. This audit does not prove
the HV20 filter effective and cannot determine the option net-return effect
of removing it. Do not replace original research tables with this archive.
