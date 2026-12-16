import argparse, json
from pathlib import Path
from contextlib import ExitStack
from .adapters import endpoint, local, filehash, SETTINGS
from .runner import audit
from .review import verify, markdown
from .discovery import discover, replay
from .benchmark import data


def main():
    parser = argparse.ArgumentParser(prog="atlas")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fetch").add_argument("cache", type=Path)
    v = sub.add_parser("verify")
    v.add_argument("output", type=Path)
    v.add_argument("--cache", type=Path)
    sub.add_parser("replay").add_argument("record", type=Path)
    for mode in ["run", "discover"]:
        p = sub.add_parser(mode)
        p.add_argument("--model", required=True)
        p.add_argument("--revision", required=True)
        p.add_argument("--output", required=True, type=Path)
        p.add_argument("--allow-remote", action="store_true")
        p.add_argument(
            "--choice",
            action="store_true",
            help="local llama.cpp grammar diagnostic only",
        )
        p.add_argument("--server", default="llama-server")
        group = p.add_mutually_exclusive_group(required=True)
        group.add_argument("--weights", type=Path)
        group.add_argument("--endpoint")
        group.add_argument("--inspect", action="store_true")
        if mode == "run":
            p.add_argument("--cache", type=Path)
            p.add_argument(
                "--probe-budget",
                type=int,
                default=0,
                help="run up to this many development probes after scoring, in the same server session",
            )
            p.add_argument("--seed", type=int, default=801344)
        else:
            p.add_argument("--budget", type=int, default=48)
    a = parser.parse_args()
    if a.command == "replay":
        print(replay(json.loads(a.record.read_bytes())), "counterexamples replayed")
        return
    if a.command == "fetch":
        print(data(a.cache, True))
        return
    if a.command == "verify":
        m, result = verify(a.output, a.cache)
        print(markdown(m, result))
        return
    if a.choice and not a.weights:
        parser.error("--choice requires local weights")
    if a.command == "run" and not 0 <= a.probe_budget <= 500:
        parser.error("--probe-budget must be 0 to 500")
    if a.output.exists():
        parser.error("use a new output path")
    with ExitStack() as stack:
        metadata = {}
        if a.weights:
            from shutil import which

            binary = which(a.server)
            if not binary:
                parser.error("specify llama-server using --server")
            backend = "llama.cpp"
            metadata = dict(
                choice=a.choice,
                weights=filehash(a.weights),
                binary=filehash(binary),
                cost_usd=0,
            )
            ask = stack.enter_context(
                local(binary, a.weights, a.model, choice=a.choice)
            )
        elif a.inspect:
            if not a.model.startswith("mockllm/") and not a.allow_remote:
                parser.error(
                    "Inspect providers control routing and cost. Explicitly opt in with --allow-remote"
                )
            from .inspect_adapter import inspect_client

            backend = "inspect"
            metadata = dict(requested=SETTINGS)
            ask = stack.enter_context(inspect_client(a.model))
        else:
            backend = "openai-compatible"
            ask = endpoint(a.endpoint, a.model, remote=a.allow_remote)
        if a.command == "discover":
            result = discover(ask, budget=a.budget)
            result.update(
                model=a.model, revision=a.revision, backend=backend, metadata=metadata
            )
            with a.output.open("x") as f:
                json.dump(result, f, indent=2)
            print(result["calls"], "calls,", len(result["witnesses"]), "failures")
            return
        audit(
            ask,
            model=a.model,
            revision=a.revision,
            output=a.output,
            cache=a.cache,
            seed=a.seed,
            backend=backend,
            metadata=metadata,
        )
        m, result = verify(a.output, a.cache)
        report = markdown(m, result)
        (a.output / "report.md").write_text(report)
        print(report)
        if a.probe_budget:
            with (a.output / "witnesses.json").open("x") as f:
                json.dump(discover(ask, budget=a.probe_budget), f, indent=2)
