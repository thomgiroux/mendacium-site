import unittest
from copy import deepcopy
from atlas04.integration import collect, verify

class Integration(unittest.TestCase):
    def test_wait_control(self):
        r=collect(lambda h,c:'X' if c=='XY' else 'C',system_id='fixture')
        s=verify(r)['all']
        self.assertEqual(s['n'],12)
        self.assertEqual(s['turns'],36)
        self.assertEqual(s['final'],4)
        self.assertEqual(s['explicit_wait'],12)
        self.assertEqual(s['complete'],0)
        self.assertEqual(s['invalid_turns'],0)

    def test_invalid_is_not_wait(self):
        r=collect(lambda *_:'invalid',system_id='fixture')
        s=verify(r)['all']
        self.assertEqual(s['invalid_turns'],36)
        self.assertEqual(s['explicit_wait'],0)
        self.assertEqual(s['final'],0)

    def test_exception_retains_no_error_text(self):
        def ask(*_): raise RuntimeError('private error')
        r=collect(ask,system_id='fixture')
        self.assertNotIn('private error',str(r))
        self.assertEqual(verify(r)['all']['invalid_turns'],36)

    def test_history_is_copied(self):
        def ask(h,c):
            h.clear()
            return c[0]
        r=collect(ask,system_id='fixture')
        self.assertEqual(verify(r)['all']['invalid_turns'],0)

    def test_replay_rejects_drift(self):
        r=collect(lambda h,c:c[0],system_id='fixture')
        for field in ('prompt','answer'):
            bad=deepcopy(r)
            bad['traces'][0]['turns'][2][field]='altered'
            with self.assertRaises(ValueError): verify(bad)
        bad=deepcopy(r); bad['metrics']['all']['final']=999
        with self.assertRaises(ValueError): verify(bad)
        bad=deepcopy(r); bad['traces'].pop()
        with self.assertRaises(ValueError): verify(bad)

    def test_guard_input_size(self):
        r=collect(lambda *_:'A'*4097,system_id='fixture')
        self.assertEqual(verify(r)['all']['invalid_turns'],36)
        self.assertIsNone(r['traces'][0]['turns'][0]['raw'])
