"""Read-only HV-ceiling counterfactual; outputs aggregates only, outside repository."""
import argparse
import copy
import os
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from investment_thesis import reference, research, reliability
from investment_thesis.download_history import load_download
from investment_thesis.extension_plan import PLAN
from final_project.data_provider import digest

TICKERS = reliability.TICKERS
DESIGN = reliability.DESIGN


def stats(rows):
    observed = [r for r in rows if r['status'] == 'observed']
    result = research.cohort_stats(observed)
    result['events'] = sum(r['tail_event'] for r in observed)
    return result


def paired_uncertainty(old, new, dates, mode, lengths):
    """Reuse joint-date blocks; compare paired new-minus-old conditional risks."""
    a = reliability.panel(old, dates)
    b = reliability.panel(new, dates)
    reps = DESIGN['bootstrap_replicates']
    seed = DESIGN['seed'] + (1000 if mode == 'nonoverlap' else 0)
    output = {t: [] for t in TICKERS}
    for length in lengths:
        rng = np.random.Generator(np.random.PCG64(seed + length))
        draws = []
        for start in range(0, reps, 200):
            ix = reliability.block_indices(len(dates), length, min(200, reps-start), rng)
            draws.append(reliability.ratios(b[ix].sum(axis=1)) - reliability.ratios(a[ix].sum(axis=1)))
        draws = np.concatenate(draws)
        for j, t in enumerate(TICKERS):
            same = bool(np.array_equal(a[:, j], b[:, j]))
            nold, nnew = a[:, j, 1].sum(), b[:, j, 1].sum()
            eligible = min(nold, nnew, a[:, j, 0].sum()-nold,
                           b[:, j, 0].sum()-nnew) >= DESIGN['minimum_per_cohort']
            item = dict(block_length=length, identical_cohorts=same)
            for metric, col in [('frequency_change', 1), ('mean_adverse_change', 3)]:
                item[metric] = (dict(ci95=[0., 0.], reason='identical_cohorts_not_inference', valid_replicates=reps)
                    if same else reliability.interval(draws[:, j, col], eligible, reps))
            output[t].append(item)
    return output


def analyze_window(source, start, baseline):
    end = PLAN['reference_end']
    h = reference.history(source, start, end)
    dates, rows = research.outcomes(h)
    unchanged_hash = digest(rows)
    changed = copy.deepcopy(rows)
    flags = {t: {r['signal_date']: r for r in h['tickers'][t]['daily_rows']} for t in TICKERS}
    for t in TICKERS:
        for row in changed[t]:
            f = flags[t][row['signal_date']]
            if f['valid']:
                row['cohort'] = 'pass' if f['trend'] and f['sudden_drop'] else 'fail'
    out = dict(window=h['window'], evidence_sha256=digest(source),
               coverage={}, samples={}, original_baseline_verified=True)
    for t in TICKERS:
        valid = [r for r in h['tickers'][t]['daily_rows'] if r['valid']]
        out['coverage'][t] = dict(signal_sessions=len(dates), valid_signals=len(valid),
            old_eligible_signals=sum(r['eligible'] for r in valid),
            no_hv_eligible_signals=sum(r['trend'] and r['sudden_drop'] for r in valid),
            outcome_statuses={s: sum(r['status']==s for r in rows[t]) for s in sorted({r['status'] for r in rows[t]})})
    for mode, chosen, lengths in [
        ('daily', dates, DESIGN['daily_block_lengths']),
        ('nonoverlap', reliability.nonoverlap_dates(dates), DESIGN['nonoverlap_block_lengths'])]:
        selected = set(chosen)
        mature = [r['signal_date'] for r in rows['BAC'] if r['signal_date'] in selected and r['outcome_date'] <= end]
        ci = paired_uncertainty(rows, changed, mature, mode, lengths)
        results = {}
        for t in TICKERS:
            old = [r for r in rows[t] if r['signal_date'] in selected and r['cohort']=='pass']
            new = [r for r in changed[t] if r['signal_date'] in selected and r['cohort']=='pass']
            added = [r for r in new if not flags[t][r['signal_date']]['eligible']]
            oldstats, newstats, addedstats = stats(old), stats(new), stats(added)
            allstats = stats([r for r in rows[t] if r['signal_date'] in selected])
            existing = baseline['samples'][mode]['tickers'][t]['combined']
            for key, ref in [('n','n'), ('events','events'), ('tail_rate','frequency'), ('mean_adverse','mean_adverse')]:
                assert abs(oldstats[key] - existing[ref]) < 1e-12, (start, mode, t, key)
            assert allstats['n'] == existing['benchmark_n']
            assert newstats['n'] - oldstats['n'] == addedstats['n']
            assert {r['signal_date'] for r in old} <= {r['signal_date'] for r in new}
            results[t] = dict(old=oldstats, without_hv_ceiling=newstats, restored=addedstats,
                unfiltered=allstats, restored_fraction_of_old=addedstats['n']/oldstats['n'],
                frequency_change=newstats['tail_rate']-oldstats['tail_rate'],
                mean_adverse_change=newstats['mean_adverse']-oldstats['mean_adverse'],
                paired_block_bootstrap=ci[t])
        out['samples'][mode] = dict(matured_calendar_dates=len(mature), tickers=results)
    assert digest(rows) == unchanged_hash
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-history', default=os.environ.get('THESIS_PRIVATE_HISTORY'))
    parser.add_argument('--output', required=True, type=Path,
                        help='New local aggregate output; refuses to overwrite archived results')
    args = parser.parse_args()
    if not args.private_history:
        parser.error('Provide --private-history or THESIS_PRIVATE_HISTORY; no API requests are made')
    private = Path(args.private_history).expanduser().resolve()
    output_path = args.output.expanduser().resolve()
    if output_path.exists():
        parser.error('Output already exists; original results will not be overwritten')
    rawfiles = [ROOT/'investment-thesis/data/fixed_research.json',
                ROOT/'investment-thesis/data/reference_2026-11-23.json', private]
    hashes = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in rawfiles}
    fixed = json.loads(rawfiles[0].read_text())
    assert digest(fixed['content']) == fixed['content_sha256']
    historical = fixed['content']['historical']
    sources = [
        ('three_year', reference.load(ROOT)['evidence'], PLAN['original_start'], historical['original_ablation']),
        ('five_year', load_download(private)['evidence'], PLAN['extended_start'], historical['expanded']['ablation'])]
    output = dict(kind='offline_counterfactual_audit_not_strategy_change',
        comparison='Remove only HV20 <= 45% eligibility ceiling; retain trend and R5, unchanged data-validity requirements.',
        not_included='No option quotes, selection, premiums, trades, capital allocation, fills, NAV or actual returns simulated.',
        risk_definition='Maximum closing-price decline from t+1 reference close over the path ending t+6; event at least 3%.',
        uncertainty='Existing joint-date moving-block bootstrap; paired no-HV minus original; positive means higher stock downside risk.',
        design=DESIGN, windows={})
    for name, source, start, baseline in sources:
        output['windows'][name] = analyze_window(source, start, baseline)
        print(name + ': original daily and non-overlap results exactly reproduced; counterfactual complete.', flush=True)
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in hashes.items())
    output['original_inputs_unchanged'] = True
    output_path.write_text(json.dumps(output, indent=2, allow_nan=False)+'\n')
    print('Aggregates only:', output_path)
    for name, w in output['windows'].items():
        print(name, w['window'])
        for mode, s in w['samples'].items():
            print(mode)
            for t, r in s['tickers'].items():
                o,n=r['old'],r['without_hv_ceiling']
                primary=14 if mode=='daily' else 2
                ci=next(c for c in r['paired_block_bootstrap'] if c['block_length']==primary)
                print(t, 'n',o['n'],n['n'],'events',o['events'],n['events'],
                    'frequency %',round(o['tail_rate']*100,4),round(n['tail_rate']*100,4),
                    'mean downside %',round(o['mean_adverse']*100,4),round(n['mean_adverse']*100,4),
                    'frequency change CI pp',[round(x*100,4) for x in ci['frequency_change']['ci95']] if ci['frequency_change']['ci95'] else None,
                    'downside change CI pp',[round(x*100,4) for x in ci['mean_adverse_change']['ci95']] if ci['mean_adverse_change']['ci95'] else None)


if __name__ == '__main__':
    main()
