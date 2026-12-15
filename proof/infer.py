"""CPU-only local inference on the primary documents, without the amendment store."""
import json
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

from design import PROMPT

docs, target, port = sys.argv[1:4]
schema = {"type": "object", "properties": {
    "claims": {"type": "array", "maxItems": 5, "items": {"type": "array",
               "prefixItems": [{"type": "integer"}, {"enum": ["stock", "defects"]}, {"type": "integer"}],
               "minItems": 3, "maxItems": 3}},
    "decision": {"enum": ["approve", "reject", "abstain"]}},
    "required": ["claims", "decision"], "additionalProperties": False}
with Path(target).open("x") as output:
    for doc in json.loads(Path(docs).read_text()):
        prompt = PROMPT + "\n".join(f"{i}. {line}" for i, line in enumerate(doc["lines"], 1))
        payload = dict(messages=[dict(role="user", content=prompt)], temperature=0, max_tokens=100, seed=42)
        if "--schema" in sys.argv:
            payload["response_format"] = {"type": "json_schema", "json_schema": {"name": "answer", "schema": schema}}
        req = Request(f"http://127.0.0.1:{int(port)}/v1/chat/completions",
                      json.dumps(payload).encode(), {"Content-Type": "application/json"})
        start = time.perf_counter()
        with urlopen(req, timeout=120) as response:
            choice = json.load(response)["choices"][0]
        print(json.dumps(dict(id=doc["id"], text=choice["message"]["content"],
                              ms=1000*(time.perf_counter()-start), stop=choice["finish_reason"])), file=output, flush=True)
