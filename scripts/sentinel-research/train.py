"""Fit deployable sparse logistic models and choose a threshold on development."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from common import LABELS, measure, select, splits, timed


def features(text, chars):
    words = re.findall(r"[a-z]+", text.lower())
    yield from ("w:" + word for word in words)
    yield from ("b:" + a + "_" + b for a, b in zip(words, words[1:]))
    if chars:
        for word in words:
            word = "^" + word + "$"
            for width in (3, 4, 5):
                yield from ("c:" + word[i:i+width] for i in range(len(word) - width + 1))


def train(rows, chars):
    vectorizer = TfidfVectorizer(analyzer=lambda text: features(text, chars), binary=True,
                                 min_df=4, max_features=7000, dtype=np.float64)
    data = vectorizer.fit_transform(row["text"] for row in rows)
    models = []
    for label in LABELS:
        target = [label in row["labels"] for row in rows]
        models.append(LogisticRegression(C=4, class_weight="balanced", random_state=0).fit(data, target))
    return vectorizer, models


def artifact(vectorizer, models, threshold, chars, n):
    return dict(
        version="sentinel-congress-sparse-v2",
        trainingRows=n, trainingDataset="LeTG/congress-psyop-dataset",
        revision="261238e47f1c45f83088fd1ae5e4a9150bd27a94",
        path="train.jsonl", kind="sparse-tfidf", charFeatures=chars,
        labels=list(LABELS), threshold=threshold,
        biases=[round(float(m.intercept_[0]), 6) for m in models],
        weights={word: [round(float(vectorizer.idf_[index]), 6),
                        *[round(float(m.coef_[0][index]), 6) for m in models]]
                 for word, index in sorted(vectorizer.vocabulary_.items())},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("train")
    parser.add_argument("test")
    parser.add_argument("--artifact", required=True, type=Path)
    parser.add_argument("--historical-reproduction", action="store_true",
                        help="Reproduce v0.2 offline; artifacts cannot enter the active release.")
    args = parser.parse_args()
    if not args.historical_reproduction:
        parser.error("Active training is paused pending original-source rights; only explicit historical reproduction is supported.")
    training, dev, _ = splits(args.train, args.test)
    sample = sorted(dev, key=lambda row: hashlib.sha256(row["id"].encode()).hexdigest())[:60]
    choices = []
    with threadpool_limits(limits=1):
        for chars in (False, True):
            vectorizer, models = train(training, chars)
            def score(text):
                row = vectorizer.transform([text])
                return [float(m.decision_function(row)[0]) for m in models]

            values, latency = timed(score, [row["text"] for row in dev])
            result, threshold = select(values, dev, [n/10 for n in range(-25, 31)])
            small = measure([values[dev.index(row)] for row in sample], sample, threshold)
            print(json.dumps(dict(chars=chars, development=result, commonSample=small, latency=latency,
                                  threshold=threshold, trainingRows=len(training), developmentRows=len(dev))))
            choices.append((result, artifact(vectorizer, models, threshold, chars, len(training))))
    valid = [pair for pair in choices if (pair[0]["precision"] or 0) >= .70]
    key = "recall" if valid else "f1"
    _, model = max(valid or choices, key=lambda item: (item[0][key] or 0, item[0]["f1"] or 0))
    args.artifact.write_text(json.dumps(model, separators=(",", ":"), sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
