from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase
import os

from invariance.guard.sdk import GuardStore, sign_snapshot, verify_receipt


class GuardTests(TestCase):
    def test_concurrent_duplicate_cannot_create_two_effects(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "guard.sqlite"
            settings = dict(scope="lab", evidence_key=os.urandom(32),
                            receipt_key=os.urandom(32), clock=lambda: 1000)
            store = GuardStore(path, **settings)
            evidence = dict(scope="lab", revision=1, issuedAt=900, expiresAt=1100,
                            policy={"rule": "any", "clauses": [{"field": "count", "op": "=", "limit": 2}]},
                            records=[{"id": "x", "field": "count", "value": 2,
                                      "revision": 1, "authority": "verified"}])
            sealed = sign_snapshot(evidence, settings["evidence_key"])
            self.assertEqual(store.install(sealed)["verdict"], "installed")
            store.close()
            ready = Barrier(2)

            def submit(_):
                handle = GuardStore(path, **settings)
                try:
                    ready.wait(timeout=5)
                    return handle.submit({"requestId": "one", "revision": 1,
                                          "decision": "approve", "citations": ["x"]})
                finally:
                    handle.close()

            with ThreadPoolExecutor(2) as pool:
                results = list(pool.map(submit, [1, 2]))
            self.assertCountEqual([row["verdict"] for row in results], ["committed", "block"])
            receipt = next(row["receipt"] for row in results if row["verdict"] == "committed")
            self.assertTrue(verify_receipt(receipt, settings["receipt_key"]))
            self.assertFalse(verify_receipt({**receipt, "revision": 2}, settings["receipt_key"]))
