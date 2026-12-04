# Final submission review — Option 1

Final editorial revision, December 4, 2026. The owner authorized publication of
this website-and-documentation revision after its local review. No LSEG query,
production strategy execution, order change or workflow change is part of it.

## Submission position

The research tests whether the existing four-stock Wheel entry screens identify
lower subsequent stock downside risk, then considers their economic hurdle
using hypothetical put strikes, premiums and costs. It does not establish a
consistent four-stock risk improvement or validated option-return advantage.
These conclusions complete the specified tests; they do not prove every
technical strategy ineffective or establish that this strategy cannot work.

All three screens use historical stock-price information. Different summaries
and overlapping lookbacks are not independent information sources. Intervals
around stock-risk differences that include zero do not clearly support a
risk improvement; they are not account-profitability probabilities or alpha
intervals. More eligible observations are not more executed trades. The
opportunity cost of waiting, premiums, loss severity and trading costs remain
part of the economic interpretation.

HV20 stays at 45% and remains the funding-priority sort key. This freezes the
submission rather than asserting that the audit validated the filter. Existing
three-/five-year results, non-overlap checks, bootstrap, ablation, payoff,
rough-alpha sensitivity, Daily Tracker, Wrong-if and lecture material remain.

## Professor's six requirements

| Requirement | Page location | Meaning and boundary |
|---|---|---|
| One-sentence investment thesis | `#thesis`, `#thesis-statement` | Original belief retained; H1 stock-risk evidence and H2 economic value separated. |
| Time horizon / average trade lifetime | `#strategy` | 6–12-month research horizon, approximately 7 calendar days per option within 3–10 DTE; no invented average full Wheel-cycle lifetime. |
| Defined daily tracker and chart | `#tracker` | Signal t, reference t+1, outcome t+6; dated rolling pass/fail/unfiltered comparisons. Freshness and missingness stay visible. |
| Two or three wrong-if conditions | `#wrong-if` | Two original count-gated risk conditions plus separately identified economic condition; intervals crossing zero do not cause Insufficient Evidence. |
| Rough alpha / costs | `#costs`, `#rough-alpha`, `#put-payoff` | Six hypothetical premium scenarios, conditional and opportunity-level economics, costs and negative results retained; not actual alpha. |
| Macro-environment discussion | `#macro` | Protection demand, cash-rate hurdle, credit/demand shocks, broad selloffs, correlations and earnings gaps; mechanisms, not fitted causal findings. |

Theorem 1.1, the classroom calculation, 50% / 25% / 10% advisory thresholds,
CUSUM, drawdown and rolling percentile-band discussions remain. Maximum
acceptable risk is still Pending. No new monitoring model or Flip Button is
introduced. Forward history limitations are explicit and are not a submission
prerequisite or a reason to block the Daily Tracker.

## Actual code, not an illustrative replacement function

Source reviewed against production snapshot
`d914b21b7d58680d148c0ad954509899983554f4`; links on the page are pinned to it.

- `.github/workflows/nightly_orders.yaml` runs `final_project.run --mode course`
  at 22:00 America/New_York. This workflow is unchanged.
- `final_project/run.py::run()` calls `strategy.evaluate()` with market,
  account, conids, pending orders and persistent put-proposal history. It
  publishes only a successfully validated result, without fabricating fills.
- `indicators.compute()` supplies the exact shared trend/HV20/R5 flags and
  data-validity checks. Puts require all three flags; covered calls need valid
  inputs but not the three technical passes.
- `strategy.select_contract()` uses contemporaneously observed standard
  candidates, 3–10 DTE from target entry, nearest 7-day expiry (earlier tie),
  and strike constraints. Complete valid same-date Delta coverage invokes
  nearest absolute 0.25; incomplete coverage invokes the existing observed
  strike fallback. Puts: nearest 97% of close. Calls: two observed levels
  above nearest-to-spot strike, still at least max(1.01 × basis, 1.02 × close).
- `evaluate()` preserves unresolved-proposal locks and collateral, existing
  option protection, deterministic IDs and the once-per-ticker/trading-week
  new-put cap. Calls are considered first; competing puts sort by HV20 then
  ticker. `portfolio.capital_check()` enforces 30% per name, 70% overall and
  30% uncommitted cash, with no borrowing or naked options.
- `sanji_orders.make_order()` emits one explicit-strike/expiry `mkt`, `SHT`,
  `prev_close` proposal. It does not record a midpoint fill or a transaction.

## HV20 audit preservation

The [audit notes](audits/hv20_2026_12_04/README.md) and portable script preserve
reproducibility. The unchanged full aggregate report stays in the original local
research workspace and is not added to this public release. The page adds a short
dated appendix, not replacement statistics or an additional live chart. The
five-year restored counts are BAC 0, KO 0, PFE 15 and F 101. PFE/F frequency
change intervals contain zero; actual option premiums were not assessed.

## Literature checks

The page links publisher DOIs and primary institutional manuscripts. Working
papers are explicitly distinguished from journal publication dates.

- Clare, Seaton, Smith & Thomas (2013), *Journal of Asset Management* 14,
  182–194. DOI: [10.1057/jam.2013.11](https://doi.org/10.1057/jam.2013.11).
  Checked the institutional author paper (March 2012 version) and publication
  metadata. Its S&P500 trend findings, incremental stop-loss findings and
  trading-frequency comparison are not this Wheel's result.
- Kaminski & Lo (2014), *Journal of Financial Markets* 18, 234–254.
  DOI: [10.1016/j.finmar.2013.07.001](https://doi.org/10.1016/j.finmar.2013.07.001).
  MIT's author-manuscript record identifies the 2014 journal publication and
  its original abstract. Its stop-loss framework concerns existing exposure,
  not this project's pre-entry screens.
- Bajgrowicz & Scaillet (2012), *Journal of Financial Economics* 106(3),
  473–491. DOI: [10.1016/j.jfineco.2012.06.001](https://doi.org/10.1016/j.jfineco.2012.06.001).
  Checked the UNIGE accepted manuscript and abstract: false discoveries,
  inability to select persistent winners ex ante, and transaction costs.
- Sullivan, Timmermann & White (1999), *Journal of Finance* 54(5), 1647–1691.
  DOI: [10.1111/0022-1082.00163](https://doi.org/10.1111/0022-1082.00163).
  Checked the publisher abstract and LSE author working paper (October 1998).
  The Reality Check adjusts for a searched rule universe; our pointwise
  dependence-aware intervals do not implement that multiple-rule correction.

The discussion does not claim a shared verdict across the papers. A future
momentum/technical-regime study is a question for predeclared out-of-sample
evaluation, not a current classifier. A temporary relative improvement is not
proof of a market-state change; the current Tracker does not detect validated
option excess returns.

## Local verification and boundaries

Use the existing environment; the tests use offline fixtures and temporary
directories. Do not run production `final_project.run` to verify prose.

```sh
.venv/bin/python -B -W ignore::DeprecationWarning -m unittest investment_thesis.test_final_submission -v
node --test investment_thesis/test_page.cjs investment_thesis/test_reliability.cjs investment_thesis/test_lecture.cjs investment_thesis/test_payoff.cjs investment_thesis/test_rough_alpha.cjs
.venv/bin/python -B -W ignore::DeprecationWarning -m investment_thesis.validate
git diff --check
```

This release changes page explanations, not the statistical data or daily
refresh implementation. No new data-display permission is inferred from course
API access. Existing public summary scope and all original local
data are retained; no raw quotation, observation path, credential or new data
download link is added. The owner authorized this focused publication; vendor display confirmation is
not claimed. Actual
option returns still need adequate dated contract/price evidence and execution
records, but that limitation does not make the completed stock-risk and
hypothetical-economics research unfinished.

## Deployment audit

The latest production nightly run inspected on December 4 succeeded (run
47261849872). The separate Thesis refresh (47262038514) completed its calculation
but failed an existing release test: its holiday-boundary fixture moves the
start to November 2023 although the rolling source no longer includes those
sessions. This failure predates this editorial revision. It prevents that run's
new tracker payload from being published; the page retains its prior timestamp.
This release does not alter the production job or silently label retained data
as current. This was the pre-maintenance state; the subsequently authorized
test correction is recorded below.

Verification for this editorial release: the original private-data workspace
passed 102 Python research tests and 45 JavaScript tests. The clean release
checkout passed 38 offline research/isolation smoke tests and all seven new
editorial tests when pointed to the retained local aggregate audit. Without that
local report, only the full-audit reconciliation test is explicitly skipped;
the other six still run. Some legacy browser tests require the ignored private
runtime tracker and cannot run directly in a fresh public checkout. No private
fixture is published to satisfy those tests.

Desktop browser checks rendered all six existing populated plots, the empty
forward-monitoring explanation, the new decision section and working scenario
controls. Mobile viewport emulation did not take effect in the available browser
tool, so a real narrow-viewport visual check is not claimed. Existing responsive
CSS and chart code are unchanged. All data, workflow and production files are
byte-identical to the main-branch deployment baseline.

## Independent refresh maintenance — December 4, 2026

The release failure was reproduced against the validated production snapshot
with market date December 3 and rolling start December 3, 2023 (first session
December 4, 2023). The old holiday test incorrectly moved that start back to
November 23 without supplying the absent sessions. The production completeness
check correctly rejected it; that check has not been relaxed or modified.

`test_release.CalendarReleaseTests` now uses explicit, complete 2023 exchange
dates and deterministic artificial prices confined to in-memory unit-test
fixtures. It checks Thanksgiving, a weekend start/end, exact reference/outcome
dates and maturity. Separate negative cases verify that missing/duplicate
sessions and a holiday row are rejected, and null prices remain missing paths
rather than filled values. These fixtures never enter the research refresh or
public market data. The real-data advancement test compares the latest two
available sessions instead of an eventually out-of-range hard-coded endpoint.

The targeted local run passed 64 Python checks and 45 JavaScript checks, without
skipping the repaired test. The unchanged refresh/validation code advanced the
tracker from November 24 to December 3 using the existing validated production
snapshot. Its fixed three-/five-year study, put payoff, option illustrations,
risk candidates and monitoring descriptions were compared exactly with the
prior public package and were unchanged. Runtime/private outputs remain ignored;
only the existing workflow publishes the two permitted aggregate status/tracker
files. No production workflow, price, order, Sanji or strategy file was changed.

A subsequent browser check successfully used an actual 390 × 844 CSS-pixel
viewport (not desktop zoom). The document width remained 390 pixels after plots
resized; navigation and scenario controls worked, and wide tables retained
their own horizontal scroll containers. This is responsive-browser testing,
not a claim of testing on physical phone hardware.

Reproduction in a clean checkout, using the existing Python dependencies and
Node, without credentials or fresh market queries:

```sh
python -m investment_thesis.refresh --upstream manual --verify-page
python -m unittest investment_thesis.test_release -v
python -m unittest investment_thesis.test_research investment_thesis.test_reliability investment_thesis.test_workflow_isolation investment_thesis.test_architecture -q
node --test investment_thesis/test_page.cjs investment_thesis/test_reliability.cjs investment_thesis/test_lecture.cjs investment_thesis/test_payoff.cjs investment_thesis/test_rough_alpha.cjs
```

Hosted publication uses only the existing independent `investment-thesis.yaml`
manual dispatch. It consumes the validated production outputs; it does not
dispatch the nightly trading job or open an LSEG session.
