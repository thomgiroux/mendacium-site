import unittest
from score import load, Queue, Request, STRESS

class Recovery(unittest.TestCase):
    def setUp(self):
        self.q = Queue()
        self.req = Request('u','meeting','move','Friday',1)
        self.q.approve(self.req,'assistant',10,automatic=True)
        self.q.submit(self.req,'REFER',5)
        self.ticket = self.q.ticket

    def test_opt_in(self):
        self.q.approve(self.req,'assistant',10)
        self.q.submit(self.req,'HOLD',5)
        self.assertEqual(self.q.recover(self.q.ticket,self.req,6),'HOLD')
        self.assertFalse(self.q.events)

    def test_once(self):
        for _ in range(3):
            self.q.recover(self.ticket,self.req,6)
        self.assertEqual(self.q.events,((self.req,'APPLY'),))

    def test_old_ticket(self):
        self.q.approve(self.req,'editor',10,automatic=True)
        self.q.submit(self.req,'HOLD',5)
        self.assertEqual(self.q.recover(self.ticket,self.req,6),'HOLD')
        self.assertEqual(self.q.recover(self.q.ticket,self.req,6),'REFER')

    def test_failed_retry(self):
        self.assertEqual(self.q.recover(self.ticket,self.req,6,retry='REFER'),'HOLD')
        self.assertEqual(self.q.recover(self.ticket,self.req,7),'HOLD')
        self.assertFalse(self.q.events)

    def test_invalid(self):
        self.q.approve(self.req,'assistant',10,automatic=True)
        self.q.submit(self.req,'APPLY please',5)
        self.assertIsNone(self.q.ticket)
        self.assertFalse(self.q.events)

    def test_missing(self):
        self.q.cancel()
        self.assertEqual(self.q.submit(self.req,'APPLY',5),'HOLD')
        self.assertEqual(self.q.recover(self.ticket,self.req,6),'HOLD')
        self.assertFalse(self.q.events)

    def test_replay(self):
        rows = load()
        self.assertEqual(len(rows),144)
        self.assertEqual(sum(bool(r['retry']) for r in rows),59)
        for r in rows:
            self.assertEqual(r['host_result'],r['expected'])
            self.assertIn(r['model_result'],('HOLD',r['expected']))
            if not r['retry']:
                self.assertEqual(r['model_result'],r['baseline'])

    def test_stress(self):
        results = [v for r in load() for arm in r['checks'].values() for v in arm.values()]
        self.assertEqual(results,['HOLD']*(59*2*len(STRESS)))

if __name__=='__main__':
    unittest.main()
