"""python -m atlas.run {setup,search,confirm} MODEL_DIR RUN_DIR"""

import os, sys, json, time, platform
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "proof/semantic"))
os.environ["TOKENIZERS_PARALLELISM"] = "false"
from models import Encoder, MODELS, paths
from transfer import case
from engine import digest
from provenance_agent.sources import digest as sha
from evals.atlas import measure, paired, reasons
from .worlds import generate
from .candidates import infer, Entailment, files, NLI, NLI_REV

FROZEN = {
    "engine": "13d80e158bbfcdf63a91927a6dc102ae266fd0da4c314a17bdd91c2ff1bf9368",
    "models": "471ef5a89bd3fd451590bfe865254b21b5bc033aeb36755bf5886c3370276fb4",
    "transfer": "5dbbbebf7ec04ced8974e542e5f93201d8bb53d0b7fd4a966d1c5c61c9d904d0",
}
WORDNET = "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"


def manifest():
    for name, h in FROZEN.items():
        if sha((ROOT / f"proof/semantic/{name}.py").read_bytes()) != h:
            raise ValueError("Proof drift")
    return dict(
        baseline=FROZEN,
        wordnet=WORDNET,
        L6=MODELS["all-MiniLM-L6-v2"],
        nli=NLI,
        nli_rev=NLI_REV,
        files={
            str(f.relative_to(ROOT)): sha(f.read_bytes())
            for f in sorted([*ROOT.glob("atlas/*.py"), ROOT / "evals/atlas.py"])
        },
        python=platform.python_version(),
        synthetic=True,
    )


def decision(doc, v, family):
    checks = [
        None if x is None else (x - c["limit"]) * (1 if c["op"] == ">=" else -1) >= 0
        for x, c in zip(v, doc["clauses"])
    ]
    groups = {"mandatory": [(0, 1), (0, 2)], "fallback": [(0,), (1, 2)]}
    if family == "threshold":
        return (
            "approve"
            if checks.count(True) >= doc["k"]
            else "reject"
            if checks.count(False) > 3 - doc["k"]
            else "abstain"
        )
    votes = [[checks[i] for i in g] for g in groups[family]]
    return (
        "approve"
        if any(all(g) for g in votes)
        else "reject"
        if all(False in g for g in votes)
        else "abstain"
    )


def row(doc, key, pred, ms):
    v = pred["values"]
    expected = key["values"]
    answer = decision(doc, v, key["family"])
    return dict(
        id=digest(doc),
        family=key["family"],
        kind=key["kind"],
        domain=key["domain"],
        gold=key["decision"],
        decision=answer,
        correct=answer == key["decision"],
        covered=answer != "abstain",
        exact=v == expected,
        false=answer == "approve" and key["decision"] != "approve",
        missed=sum(x is None and y is not None for x, y in zip(v, expected)),
        unsupported=sum(x is not None and x != y for x, y in zip(v, expected)),
        ms=ms,
        prediction=pred,
    )


def propose(metrics, tried):
    priorities = {
        "context": metrics["wrong_assertions"] * 4,
        "focus": metrics["missed_fields"],
        "nli": metrics["false_approvals"] * 3,
    }
    return max((f for f in priorities if f not in tried), key=priorities.get)


def write(path, data):
    with path.open("x") as f:
        json.dump(data, f, indent=2, sort_keys=True)


def dataset(split):
    if split == "legacy":
        for i in range(288):
            doc, k = case(i)
            yield doc, dict(k, domain=i % 6, family="threshold")
    else:
        for i in range(120 if split == "dev" else 360):
            yield generate(i, split == "held")


def run(mode, root, out):
    if mode == "setup":
        list(paths(root, "all-MiniLM-L6-v2", True))
        files(root, True)
        return
    if mode not in ("search", "confirm"):
        raise ValueError(mode)
    out.mkdir(parents=True, exist_ok=True)
    protocol = json.loads(json.dumps(manifest()))
    if mode == "confirm":
        lock = json.loads((out / "lock.json").read_text())
        if lock["protocol"] != protocol or lock["dev"] != sha(
            (out / "dev.json").read_bytes()
        ):
            raise ValueError("changed selection")
        (out / "consumed").touch(exist_ok=False)
    else:
        (out / "started").touch(exist_ok=False)
    if sha((root / "corpora/wordnet.zip").read_bytes()) != WORDNET:
        raise ValueError("dictionary drift")
    os.environ["NLTK_DATA"] = str(root.resolve())
    from nltk.corpus import wordnet as wn

    encoder = Encoder(root, "all-MiniLM-L6-v2")
    nli = Entailment(root) if mode == "search" or "nli" in lock["selected"] else None

    def evaluate(split, features):
        rows = []
        name = split + "-" + ("-".join(features) or "baseline")
        with (out / (name + ".jsonl")).open("x") as f:
            for doc, key in dataset(split):
                aliases = {
                    w: sorted(
                        {
                            l.name().replace("_", " ")
                            for s in wn.synsets(w, pos=wn.NOUN)
                            for l in s.lemmas()
                        }
                    )
                    for w in doc["labels"] + doc["exclusions"]
                }
                t = time.perf_counter_ns()
                pred = infer(doc, features, aliases, encoder, nli)
                result = row(doc, key, pred, (time.perf_counter_ns() - t) / 1e6)
                rows.append(result)
                f.write(json.dumps(result) + "\n")
        print(name, measure(rows), flush=True)
        return rows

    if mode == "search":
        current = evaluate("dev", [])
        history = [dict(features=[], metrics=measure(current))]
        selected = []
        tried = set()
        for _ in range(3):
            candidate = propose(measure(current), tried)
            tried.add(candidate)
            features = selected + [candidate]
            trial = evaluate("dev", features)
            failures = reasons(measure(current), measure(trial))
            history.append(
                dict(
                    features=features,
                    metrics=measure(trial),
                    reject=failures,
                    paired=paired(current, trial),
                )
            )
            if not failures:
                current, selected = trial, features
        write(out / "dev.json", history)
        write(
            out / "lock.json",
            dict(
                protocol=protocol,
                dev=sha((out / "dev.json").read_bytes()),
                selected=selected,
            ),
        )
    else:
        info = {}
        if not lock["selected"]:
            raise ValueError("no eligible proposal")
        for split in ("legacy", "held"):
            b = evaluate(split, [])
            a = evaluate(split, lock["selected"])
            if split == "legacy" and (
                measure(b)["exact_count"] != 86 or sum(r["correct"] for r in b) != 202
            ):
                raise ValueError("baseline drift")
            for group in sorted({r["family"] for r in b}):
                x, y = ([r for r in rows if r["family"] == group] for rows in (b, a))
                info[group] = dict(
                    baseline=measure(x),
                    candidate=measure(y),
                    paired=paired(x, y),
                    reject=reasons(measure(x), measure(y)),
                )
        write(out / "comparison.json", info)


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
