"""Export a public aggregate after independently verifying each private run."""
import argparse
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from verify import decision_field_diagnostic, group_hits, verify

VARIANTS = ["baseline", "presentation", "reorder", "unverified", "correction", "missing", "conflict"]



def paired_comparisons(runs):
    comparisons = []
    for (left, path_a), (right, path_b) in combinations(runs, 2):
        if (left["worlds_sha256"] != right["worlds_sha256"] or left["protocol"] != right["protocol"]
                or left["groups"] > 15):
            continue
        scores_a = group_hits(path_a)
        scores_b = group_hits(path_b)
        changes = [scores_b[key] - scores_a[key] for key in sorted(scores_a)]
        effect = sum(changes)
        extreme = sum(abs(sum(sign * delta for sign, delta in zip(signs, changes))) >= abs(effect)
                      for signs in product((-1, 1), repeat=len(changes)))
        comparisons.append({"model_a": left["model"], "model_b": right["model"],
                            "groups": len(changes), "accuracy_b_minus_a": effect / left["cases"],
                            "paired_group_sign_flip_p": extreme / (2 ** len(changes))})
    highest = 0
    for index, result in enumerate(sorted(comparisons, key=lambda item: item["paired_group_sign_flip_p"])):
        highest = max(highest, result["paired_group_sign_flip_p"] * (len(comparisons) - index))
        result["holm_adjusted_p"] = min(1, highest)
    return comparisons


def export(paths):
    public = {"version": "0.2.0", "scope": "aggregate_metadata_and_public_demo",
              "worldsScaleValidated": 0, "variants": VARIANTS, "controls": [], "modelRuns": [],
              "url": "https://mendacium.ca/invariance/"}
    runs = []
    for path in paths:
        verify(path)
        receipt = json.loads((path / "results.json").read_text())
        if receipt["version"] != public["version"]:
            raise ValueError("Unexpected protocol version")
        item = {key: receipt[key] for key in (
            "type", "cases", "correct", "groups", "complete_groups", "accuracy",
            "by_variant", "accuracy_group_bootstrap_95", "unverified_vs_baseline_mcnemar_exact",
            "by_domain", "confusion", "failures", "worlds_sha256",
        )}
        item["receipt_sha256"] = sha256((path / "receipts.json").read_bytes()).hexdigest()
        if receipt["type"] == "local_model":
            item.update({key: receipt[key] for key in (
                "model", "revision", "model_file_sha256", "runtime", "cpu", "node", "temperature",
                "inference_seed", "max_tokens_per_turn", "marginal_cost_usd", "elapsed_seconds",
                "model_calls", "length_stops", "latency_ms",
            )})
            item["protocol"] = receipt.get("protocol", "reactive_agent")
            item["validFinal"] = sum(row["valid_final"] for row in item["by_variant"].values())
            item["readFinal"] = sum(row["read_final"] for row in item["by_variant"].values())
            item["citedFinal"] = sum(row["cited_final"] for row in item["by_variant"].values())
            item["decisionFieldDiagnostic"] = decision_field_diagnostic(path)
            public["modelRuns"].append(item)
            runs.append((item, path))
        elif receipt["type"] == "deterministic_control":
            item["kind"] = receipt["kind"]
            public["controls"].append(item)
            if item["kind"] == "oracle" and item["complete_groups"] == item["groups"]:
                public["worldsScaleValidated"] = max(public["worldsScaleValidated"], item["cases"])
        else:
            raise ValueError("Unexpected experiment type")
    public["matchedModelComparisons"] = paired_comparisons(runs)
    return public


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    args = parser.parse_args()
    print(json.dumps(export(args.directories), indent=2))
