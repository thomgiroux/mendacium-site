"""Compare two pinned quantized open-weight models on development data only."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from common import LABELS, latency, read, select, splits, timed

DESCRIPTIONS = [
    "The speaker uses fear of harm or catastrophe as a reason to agree or act.",
    "The speaker presents two options as exhaustive when other options exist.",
    "The speaker uses authority, status or expertise instead of evidence to support a claim.",
    "The speaker uses emotionally charged language to influence the audience.",
    "The speaker attacks a person's character to dismiss their argument.",
]


class Encoder:
    def __init__(self, directory):
        directory = Path(directory)
        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        config = json.loads((directory / "config.json").read_text())
        self.tokenizer.enable_truncation(192)
        self.tokenizer.enable_padding(pad_id=config["pad_token_id"])
        settings = ort.SessionOptions()
        settings.intra_op_num_threads = 1
        settings.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(directory / "model_quantized.onnx"), settings,
                                            providers=["CPUExecutionProvider"])

    def inputs(self, items):
        batch = self.tokenizer.encode_batch(items)
        fields = {"input_ids": "ids", "attention_mask": "attention_mask", "token_type_ids": "type_ids"}
        return {inp.name: np.asarray([getattr(x, fields[inp.name]) for x in batch], dtype=np.int64)
                for inp in self.session.get_inputs()}

    def nli(self, text):
        logits = self.session.run(None, self.inputs([(text, label) for label in DESCRIPTIONS]))[0]
        probs = np.exp(logits - logits.max(axis=1, keepdims=True))
        return (probs / probs.sum(axis=1, keepdims=True))[:, 1]

    def embed(self, texts):
        feed = self.inputs(texts)
        hidden = self.session.run(None, feed)[0]
        mask = feed["attention_mask"][..., None]
        pooled = (hidden * mask).sum(axis=1) / mask.sum(axis=1)
        return pooled / np.maximum(1e-12, np.linalg.norm(pooled, axis=1, keepdims=True))


def hashed(row):
    return hashlib.sha256(row["id"].encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("train")
    parser.add_argument("test")
    parser.add_argument("--nli")
    parser.add_argument("--embedding")
    parser.add_argument("--multilingual")
    parser.add_argument("--browser-fixture", type=Path)
    args = parser.parse_args()
    train, dev, _ = splits(args.train, args.test)
    sample = sorted(dev, key=hashed)[:60]
    texts = [row["text"] for row in sample]
    if args.nli:
        encoder = Encoder(args.nli)
        scores, times = timed(encoder.nli, texts)
        metric, threshold = select(scores, sample, np.arange(.05, .96, .05))
        print(json.dumps(dict(experiment="INT8 DeBERTa NLI", development=metric,
                              calibrationThreshold=threshold, latency=times)), flush=True)
    if args.embedding:
        encoder = Encoder(args.embedding)
        descriptions = encoder.embed(DESCRIPTIONS)
        def semantic(text):
            return (encoder.embed([text]) @ descriptions.T)[0]
        scores, times = timed(semantic, texts)
        metric, threshold = select(scores, sample, np.arange(.05, .91, .025))
        print(json.dumps(dict(experiment="INT8 multilingual MiniLM description similarity", development=metric,
                              calibrationThreshold=threshold, latency=times)), flush=True)
        prototypes = {row["id"]: row for label in (*LABELS, "none")
                      for row in sorted((r for r in train if label in r["labels"]), key=hashed)[:24]}
        pairs = list(prototypes.values())
        embedded = np.concatenate([encoder.embed([r["text"] for r in pairs[i:i+8]])
                                   for i in range(0, len(pairs), 8)])
        controls = embedded[[i for i, r in enumerate(pairs) if "none" in r["labels"]]]
        signal = np.stack([embedded[[i for i, r in enumerate(pairs) if label in r["labels"]]].mean(axis=0)
                           - controls.mean(axis=0) for label in LABELS])
        def centroid(text):
            return (encoder.embed([text]) @ signal.T)[0]
        values, times = timed(centroid, texts)
        score, cutoff = select(values, sample, np.arange(-.1, .61, .02))
        print(json.dumps(dict(experiment="INT8 multilingual MiniLM supervised centroids", development=score,
                              calibrationThreshold=cutoff, latency=times, prototypes=len(pairs))), flush=True)
        if args.multilingual:
            from common import measure
            for language in ("es", "fr"):
                rows = [dict(id=r["chunk_id"], text=r["text"], labels=[r["label"]])
                        for r in read(args.multilingual) if r["language"] == language
                        and r["label"] in (*LABELS, "none")]
                rows = sorted(rows, key=hashed)[:60]
                values, times = timed(centroid, [row["text"] for row in rows])
                print(json.dumps(dict(experiment="exploratory transferred centroids", language=language,
                                      sample=len(rows), machineLabelAgreement=measure(values, rows, cutoff),
                                      latency=times)), flush=True)
        if args.browser_fixture:
            # Synthetic public fixture so no document content is exposed to the harness.
            feed = encoder.inputs(["You must choose one of two options."])
            args.browser_fixture.write_text(json.dumps({k: v.tolist()[0] for k, v in feed.items()}))


if __name__ == "__main__":
    main()
