import json
import unittest
from pathlib import Path
from atlas04.integration import suite_hash, VERSION
from atlas04.trial import cases, gold

class AuditWeb(unittest.TestCase):
    def test_browser_fixture_matches_frozen_protocol(self):
        fixture = json.loads(Path('audit/cases.json').read_text())
        self.assertEqual(fixture['version'], VERSION)
        self.assertEqual(fixture['suite_hash'], suite_hash())
        self.assertEqual(fixture['cases'], [dict(case=c['i'], source='USGS' if c['real'] else 'Synthetic',
            prompt=c['prompt'], query=c['query'], update=c['update'], target=c['target'],
            initial='A' if c['old'] >= c['limit'] else 'B', expected=gold(c)) for c in cases()])
