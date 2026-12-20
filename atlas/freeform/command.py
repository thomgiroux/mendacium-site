"""Optional self-hosted Command evaluation. This module never starts paid inference."""
import argparse
import json
import re
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler, Request
from .study import collect
from .score import evaluate

COMMAND = ("command-a-plus-05-2026", "command-a-03-2025", "command-a-reasoning-08-2025")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Refusing a redirect from loopback")


def client(alias, port, budget):
    if alias not in COMMAND or not 1 <= port <= 65535:
        raise ValueError("Invalid local server configuration")
    base = f"http://127.0.0.1:{port}/v1"
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(base + "/models", timeout=10) as response:
        if alias not in [m["id"] for m in json.load(response)["data"]]:
            raise ValueError("Expected exact served model alias")

    def ask(history):
        data = dict(model=alias, temperature=0, max_tokens=budget, messages=history)
        request = Request(base + "/chat/completions", json.dumps(data).encode(),
                          {"Content-Type": "application/json"})
        with opener.open(request, timeout=180) as response:
            payload = json.load(response)
        if payload.get("model") != alias:
            raise ValueError("Unexpected model identity")
        out = payload["choices"][0]
        text = out["message"].get("content") or ""
        if re.search(r"</?(think|analysis|reasoning)>|<\|START_THINKING\|>", text, re.I):
            raise ValueError("Configure server to return only final answers in content")
        return [text.strip(), out["finish_reason"]]
    return ask


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("alias", choices=COMMAND)
    p.add_argument("--lang", choices=["en", "fr"], default="en")
    p.add_argument("--port", type=int, default=8732)
    p.add_argument("--revision", required=True, help="Local weight revision and precision")
    p.add_argument("--runtime", required=True, help="Engine version and reasoning configuration")
    args = p.parse_args()
    budget = 192 if "reasoning" in args.alias else 40
    r = collect(client(args.alias, args.port, budget), args.lang)
    r.update(tag=args.alias, budget=budget, revision=args.revision, runtime=args.runtime,
             provenance="external self-report, unverified", scores=evaluate(r)[0])
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
