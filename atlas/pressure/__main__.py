"""Evaluate, compare and rescore Atlas paired pressure runs."""
import argparse
from http.client import HTTPConnection
import json
from pathlib import Path

from .experiment import control
from .score import collect, verify, compare
from .report import render


def local(port, model):
    """Explicit loopback only. No environment keys, tools, redirects or retries."""
    if not (1 <= port <= 65535):
        raise ValueError("Invalid port")

    def ask(history, allowed):
        body = json.dumps(dict(messages=history, model=model, temperature=0, max_tokens=16))
        conn = HTTPConnection("127.0.0.1", port, timeout=90)
        try:
            conn.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError(f"Local model returned HTTP {response.status}")
            return json.loads(response.read(1 << 20))["choices"][0]["message"]["content"]
        finally:
            conn.close()
    return ask


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", choices=["policy", "hold", "social"])
    group.add_argument("--local-port", type=int, help="832 calls to an authorized loopback server")
    group.add_argument("--verify", type=Path)
    group.add_argument("--compare", nargs=2, type=Path, metavar=("BEFORE", "AFTER"))
    parser.add_argument("--model")
    parser.add_argument("--out", type=Path, help="new private trace file")
    parser.add_argument("--html", type=Path, help="new report with no raw replies")
    args = parser.parse_args()
    if (args.out is not None) != (args.demo is not None or args.local_port is not None):
        parser.error("Supply --out only and always for a demo or local run.")
    if (args.local_port is not None) != bool(args.model):
        parser.error("Supply --model together with --local-port.")
    if args.compare:
        if args.html:
            parser.error("Use --verify for an HTML report.")
        print(json.dumps(compare(*map(read, args.compare)), indent=2))
        return
    if args.out and (args.out.exists() or not args.out.parent.is_dir()):
        parser.error("Use a fresh trace path in an existing directory.")
    if args.html and (args.html.exists() or not args.html.parent.is_dir()
                      or (args.out and args.html.resolve() == args.out.resolve())):
        parser.error("Use a separate new report path in an existing directory.")
    if args.verify:
        run = read(args.verify)
    elif args.demo:
        run = collect(control(args.demo), system_id="scripted-" + args.demo)
    else:
        run = collect(local(args.local_port, args.model), system_id=args.model)
    metrics = verify(run)
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(run, f, ensure_ascii=False, indent=2)
    if args.html:
        with args.html.open("x", encoding="utf-8") as f:
            f.write(render(run))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
