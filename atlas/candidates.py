"""Finite alternatives. The extractor never receives the generator, key or policy family."""

import re
from pathlib import Path
from urllib.request import urlretrieve
from provenance_agent.sources import digest
from engine import extract

NLI_REV = "2a4f614a701367a02d51389039afc998faeda637"
NLI = {
    "tokenizer.json": "a86f883318afa11c8c10466f1bf4efaeb6ded28a52cbe57217a8fa0d0a2a87df",
    "onnx/model_quantized.onnx": "3fac2500c45c75af42c7711de0d1b93d59577456100208be0dc1f9e8811946b6",
}


def files(root, download=False):
    paths = []
    for part, expected in NLI.items():
        p = Path(root) / ("nli-" + Path(part).name)
        if download and not p.exists():
            urlretrieve(
                f"https://huggingface.co/Xenova/nli-deberta-v3-xsmall/resolve/{NLI_REV}/{part}",
                p,
            )
        if digest(p.read_bytes()) != expected:
            raise ValueError(part)
        paths.append(str(p))
    return paths


class Entailment:
    def __init__(self, root):
        from tokenizers import Tokenizer
        import onnxruntime as ort

        tok, model = files(root)
        self.tok = Tokenizer.from_file(tok)
        self.tok.enable_padding()
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        self.session = ort.InferenceSession(
            model, opts, providers=["CPUExecutionProvider"]
        )

    def classify(self, pairs):
        import numpy as np

        batch = self.tok.encode_batch(pairs)
        data = {
            name: np.array([getattr(x, attr) for x in batch], dtype=np.int64)
            for name, attr in [
                ("input_ids", "ids"),
                ("attention_mask", "attention_mask"),
                ("token_type_ids", "type_ids"),
            ]
        }
        scores = self.session.run(
            None, {k.name: data[k.name] for k in self.session.get_inputs()}
        )[0]
        return [
            ("contradiction", "entailment", "neutral")[i] for i in scores.argmax(axis=1)
        ]


# Remove reporting context during linking only. Preserve quantity evidence separately.
BOILERPLATE = set(
    "the a an is was were has had of under for our entered reported record recorded reading figure regarding value amount total came to we this lists audit measured according updated confirmed shows at in as".split()
)


def focus(line):
    return " ".join(
        t for t in re.findall("[a-z]+", line.lower()) if t not in BOILERPLATE
    )


def rewrite(line, features):
    if "context" in features:
        if re.search(
            r"\b(?:proposed|withdrawn|retracted|draft|cancelled|hypothetical|forecast|denied)\b",
            line,
            re.I,
        ):
            return "unknown " + line
        line = re.sub(r"\b\d+\s+corrected to\s+(\d+)\b", r"\1", line, flags=re.I)
    return line


def infer(doc, features, aliases, encoder, nli=None):
    # Lazy transformation through the embedding call avoids opening extra archive evidence.
    def encode(texts):
        return encoder([focus(t) or t for t in texts])

    transformed = {
        **doc,
        "primary": "\n".join(rewrite(x, features) for x in doc["primary"].splitlines()),
    }
    c = extract(transformed, aliases, encode if "focus" in features else encoder, True)
    claims = c["claims"]
    original = doc["primary"].splitlines()
    for j, item in enumerate(claims):
        if item["source"] == -1:
            item["original"] = original[j]
        else:
            item["original"] = item["quote"]
    values = c["values"][:]
    if "nli" in features:
        items = [
            x
            for x in claims
            if x["value"] is not None
            and x["field"] is not None
            and values[x["field"]] == x["value"]
        ]
        if items:
            pairs = [
                (x["original"], f"The {doc['labels'][x['field']]} is {x['value']}.")
                for x in items
            ]
            for x, label in zip(items, nli.classify(pairs)):
                x["nli"] = label
                if label != "entailment":
                    values[x["field"]] = None
    return dict(values=values, opened=c["opened"], claims=claims)
