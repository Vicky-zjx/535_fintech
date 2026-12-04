"""Read-only checks for the Option 1 editorial revision; never run live orders."""
import ast
from html import unescape
from html.parser import HTMLParser
import json
import os
import tempfile
from pathlib import Path
import re
import subprocess
import sys
import unittest

from final_project import strategy_config as config

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'investment_thesis/audits/hv20_2026_12_04'
AUDIT = Path(os.environ.get('THESIS_HV20_AUDIT', ARCHIVE/'aggregate_audit.json'))
HTML = (ROOT/'investment-thesis/index.html').read_text()


class Outline(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[]; self.hrefs=[]; self.stack=[]; self.errors=[]

    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if 'href' in a: self.hrefs.append(a['href'])
        if tag in ('section', 'details', 'nav'): self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ('section', 'details', 'nav'):
            if not self.stack or self.stack.pop()!=tag: self.errors.append(tag)


class FinalSubmissionTests(unittest.TestCase):
    def test_six_requirements_and_preserved_research_have_working_anchors(self):
        p=Outline(); p.feed(HTML)
        self.assertEqual(p.errors,[]); self.assertEqual(p.stack,[])
        self.assertEqual(len(p.ids),len(set(p.ids)))
        for link in p.hrefs:
            if link.startswith('#'): self.assertIn(link[1:],p.ids)
        for anchor in ('thesis-statement','strategy','tracker','wrong-if','costs','macro',
                       'ablation','put-payoff','rough-alpha','reliability','monitoring',
                       'theorem-details','decision-logic','hv20-audit','literature'):
            self.assertIn(anchor,p.ids)
        self.assertNotRegex(HTML,r'[\u4e00-\u9fff]')

    def test_actual_put_code_excerpt_and_real_call_chain(self):
        strategy=(ROOT/'final_project/strategy.py').read_text()
        excerpt=unescape(re.search(r'aria-label="Actual production put filter rejection code"><code>(.*?)</code>',HTML,re.S)[1])
        normalized=lambda text:'\n'.join(line.strip() for line in text.strip().splitlines())
        self.assertIn(normalized(excerpt),normalized(strategy))
        self.assertIn("if phase == 'put':",strategy)
        self.assertIn("candidates.append((phase, d['hv20'], t, chosen, order))",strategy)
        self.assertIn("key=lambda x: (x[0] != 'call', x[1], x[2])",strategy)
        runner=ast.parse((ROOT/'final_project/run.py').read_text())
        self.assertTrue(any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
                            and n.func.id=='evaluate' for n in ast.walk(runner)))
        self.assertIn('python -m final_project.run --mode course',
                      (ROOT/'.github/workflows/nightly_orders.yaml').read_text())

    def test_rules_described_are_current_production_rules(self):
        self.assertEqual((config.MAX_HV,config.MIN_R5),(.45,-.08))
        self.assertEqual((config.PER_NAME,config.TOTAL_EXPOSURE,config.RESERVE),(.30,.70,.30))
        self.assertEqual((config.MIN_DTE,config.TARGET_DTE,config.MAX_DTE),(3,7,10))
        code=(ROOT/'final_project/strategy.py').read_text()
        for literal in ('max(1.01*cost_basis, 1.02*close)',"c['strike']-.97*close",'len(reliable) == len(near)',
                        "c.get('delta_date') == as_of",'trading_week(session)'):
            self.assertIn(literal,code)
        self.assertIn('does not require these three filters to pass',HTML)
        self.assertIn('one new put per ticker per trading week',HTML)
        self.assertIn("order_type='mkt'",HTML)
        self.assertIn('not a recorded midpoint limit fill',HTML)

    @unittest.skipUnless(AUDIT.is_file(), 'Full audit report is retained locally; set THESIS_HV20_AUDIT to verify it')
    def test_archived_audit_matches_existing_baselines_and_page_summary(self):
        result=json.loads(AUDIT.read_text())
        from investment_thesis.fixed_store import load
        fixed=load(ROOT)['content']['historical']
        for name,base in [('three_year',fixed['original_ablation']),('five_year',fixed['expanded']['ablation'])]:
            for mode,sample in result['windows'][name]['samples'].items():
                for ticker,item in sample['tickers'].items():
                    old=base['samples'][mode]['tickers'][ticker]['combined']
                    self.assertEqual(item['old']['n'],old['n'])
                    self.assertEqual(item['old']['events'],old['events'])
                    self.assertAlmostEqual(item['old']['tail_rate'],old['frequency'])
                    self.assertAlmostEqual(item['old']['mean_adverse'],old['mean_adverse'])
        r=result['windows']['five_year']['samples']['daily']['tickers']
        self.assertEqual([r[t]['restored']['n'] for t in ('BAC','KO','PFE','F')],[0,0,15,101])
        for ticker,rounded in [('PFE','1.28'),('F','2.49')]:
            self.assertEqual(f"{r[ticker]['frequency_change']*100:.2f}",rounded)
            ci=next(x for x in r[ticker]['paired_block_bootstrap'] if x['block_length']==14)['frequency_change']['ci95']
            self.assertLess(ci[0],0); self.assertGreater(ci[1],0)
        for phrase in ('366 to 381','397 to 498','+1.28','+2.49','−0.08 to +2.52','−1.24 to +6.30'):
            self.assertIn(phrase,HTML)

    def test_archive_has_no_raw_prices_credentials_or_observation_paths(self):
        obj=json.loads(AUDIT.read_text()) if AUDIT.is_file() else {}
        forbidden={'BID','ASK','close','reference_close','end_close','ric','daily_rows','rows',
                   'password','app_key','LSEG_APP_KEY','LSEG_PASSWORD','access_token'}
        def inspect(x):
            if isinstance(x,dict):
                self.assertFalse(set(x)&forbidden)
                for v in x.values(): inspect(v)
            elif isinstance(x,list):
                for v in x: inspect(v)
        inspect(obj)
        self.assertNotIn('aggregate_audit.json',HTML)  # No new downloadable archive link.
        self.assertNotRegex(HTML,r'href="data/(thesis_tracker\.json|thesis_observations\.csv|reference_)')

    def test_portable_script_refuses_to_overwrite_frozen_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'existing.json'
            output.write_text('{"test_fixture":true}')
            before=output.read_bytes()
            run=subprocess.run([sys.executable,'-B',str(ARCHIVE/'audit_hv.py'),
                                '--private-history','/unused/private-input.json','--output',str(output)],
                               capture_output=True,text=True)
            self.assertEqual(run.returncode,2)
            self.assertIn('Output already exists',run.stderr)
            self.assertEqual(output.read_bytes(),before)
        self.assertNotIn('/Users/',(ARCHIVE/'audit_hv.py').read_text())

    def test_literature_and_conclusions_do_not_overclaim(self):
        for doi in ('10.1057/jam.2013.11','10.1016/j.finmar.2013.07.001',
                    '10.1016/j.jfineco.2012.06.001','10.1111/0022-1082.00163'):
            self.assertIn('https://doi.org/'+doi,HTML)
        for phrase in ('not three independent information sources','not all technical trading',
                       'not confidence intervals for account profitability','not verified actual option net returns',
                       'not a validated strategy-excess-return detector','do not all reach the same conclusion',
                       'before a new put entry','not because the audit proved the filter effective'):
            self.assertIn(phrase,HTML)
        self.assertIn('50%',HTML); self.assertIn('25%',HTML); self.assertIn('10%',HTML)
        for retained in ('CUSUM','Rolling','Pending','Insufficient Evidence','minimum','drawdown'):
            self.assertIn(retained.lower(),HTML.lower())


if __name__=='__main__':
    unittest.main()
