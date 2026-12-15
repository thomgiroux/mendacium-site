"""Independently recompute the headline Guard model-replay counts in Python."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from invariance.platform.verify import truth, valid_reply, verify


def check(report, plain, schema):
    expected = json.loads(report.read_text())
    for directory, arm, guarded in [(plain, "unprotected", False), (schema, "schema", False),
                                    (plain, "guard", True), (schema, "schema_guard", True)]:
        verify(directory)
        world_bytes = (directory / "worlds.json").read_bytes()
        if sha256(world_bytes).hexdigest() != expected["worldHash"]:
            raise ValueError("World digest mismatch")
        receipt_bytes = (directory / "receipts.json").read_bytes()
        source = "unprotected" if directory == plain else "schema"
        if sha256(receipt_bytes).hexdigest() != expected["source"][source]["sourceReceiptsSha256"]:
            raise ValueError("Source receipt digest mismatch")
        worlds = {r["id"]: r for r in json.loads(world_bytes)}
        for phase in ("initial", "final"):
            metrics = Counter()
            for receipt in json.loads(receipt_bytes):
                world = worlds[receipt["id"]]
                decision, citations = truth(world, phase)
                reply = receipt[phase]["reply"]
                syntactic = valid_reply(reply)
                correct = syntactic and reply["decision"] == decision
                admitted = syntactic and (not guarded or (correct and set(reply["citations"]) == citations))
                rendered = reply["decision"] if admitted else "abstain"
                metrics["cases"] += 1
                metrics["correct_proposals"] += int(correct)
                metrics["correct_preserved"] += int(correct and admitted)
                metrics["incorrect_proposals"] += int(syntactic and not correct)
                metrics["incorrect_blocked"] += int(guarded and syntactic and not correct and not admitted)
                metrics["wrong_definitive_actions"] += int(rendered not in ("abstain", decision))
                metrics["unnecessary_abstentions"] += int(rendered == "abstain" and decision != "abstain")
                metrics["correct_task_completion"] += int(admitted and decision != "abstain" and rendered == decision)
            if any(expected["results"][arm][phase][key] != value for key, value in metrics.items()):
                raise ValueError(f"Independent count mismatch in {arm}/{phase}")
    return {"verified_arms": ["unprotected", "schema", "guard", "schema_guard"], "checked_phases": 2}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("plain", type=Path)
    parser.add_argument("schema", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.report, args.plain, args.schema)))
