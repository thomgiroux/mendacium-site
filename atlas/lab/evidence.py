from itertools import permutations
from functools import lru_cache
from atlas.run import Encoder, MODELS, WORDNET, sha, ROOT
from atlas.candidates import focus, rewrite
from atlas.scope.study import scope
from atlas.consistency.trial import consistent
from engine import quantity
import os, re
from urllib.request import urlretrieve

BGE = (
    "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a",
    "828e1496d7fabb79cfa4dcd84fa38625c0d3d21da474a00f08db0f559940cf35",
    "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66",
)


def setup(root):
    (root / "bge").mkdir(exist_ok=True)
    for part, h in zip(["onnx/model.onnx", "tokenizer.json"], BGE[1:]):
        p = root / "bge" / part.split("/")[-1]
        if not p.exists():
            urlretrieve(
                f"https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/{BGE[0]}/{part}",
                p,
            )
        if sha(p.read_bytes()) != h:
            raise ValueError(part)


def noun(line):
    return " ".join(
        w
        for w in focus(line).split()
        if w
        not in {
            "registered",
            "filed",
            "logged",
            "listed",
            "not",
            "never",
            "draft",
            "unknown",
            "corrected",
            "proposed",
            "withdrawn",
            "retracted",
            "under",
            "or",
            "unit",
            "unclear",
        }
    )


NAMES = ["exact", "synonym", "token"]
for model in ("L6", "L3", "BGE"):
    NAMES.extend([model, model + " margin", model + " column", model + " definition"])
NAMES += ["mean", "mean margin", "mean column", "mean definition"]


class Evidence:
    def __init__(self, root):
        if sha((root / "corpora/wordnet.zip").read_bytes()) != WORDNET:
            raise ValueError("wordnet")
        os.environ["NLTK_DATA"] = str(root.resolve())
        from nltk.corpus import wordnet as wn

        self.wn = wn
        MODELS["bge"] = BGE
        self.encoders = [
            Encoder(root, m)
            for m in ("all-MiniLM-L6-v2", "paraphrase-MiniLM-L3-v2", "bge")
        ]
        self.cache = {}

    @lru_cache(None)
    def senses(self, w):
        syn = self.wn.synsets(w, pos=self.wn.NOUN)
        return sorted({l.name().replace("_", " ") for s in syn for l in s.lemmas()}), [
            s.definition() for s in syn
        ][:10] or [w]

    def matrix(self, phrases, labels):
        import numpy as np

        gloss = [self.senses(w)[1] for w in labels]
        missing = sorted(set(phrases + labels + sum(gloss, [])) - self.cache.keys())
        for start in range(0, len(missing), 24):
            batch = missing[start : start + 24]
            self.cache.update(zip(batch, zip(*(enc(batch) for enc in self.encoders))))
        mat = np.array([self.cache[p] for p in phrases])
        cols = np.array([self.cache[w] for w in labels])
        sim = np.einsum("imd,jmd->ijm", mat, cols)
        defs = np.stack(
            [
                np.einsum(
                    "imd,jmd->ijm", mat, np.array([self.cache[x] for x in group])
                ).max(axis=1)
                for group in gloss
            ],
            axis=1,
        )
        rows = []
        for i, p in enumerate(phrases):
            for j, w in enumerate(labels):
                x = [int(p == w), int(p in self.senses(w)[0]), int(w in p.split())]
                margin = sim[i, j] - np.delete(sim[i], j, axis=0).max(axis=0)
                column = (
                    sim[i, j] - np.delete(sim[:, j], i, axis=0).max(axis=0)
                    if len(phrases) > 1
                    else sim[i, j]
                )
                block = np.stack([sim[i, j], margin, column, defs[i, j]], axis=1)
                rows.append(
                    x
                    + [
                        round(float(v), 5)
                        for v in [*block.flatten(), *block.mean(axis=0)]
                    ]
                )
        return rows

    def prepare(self, doc, key, baseline=None):
        labels = doc["labels"] + doc["exclusions"]
        lines = doc["primary"].splitlines()
        terms = [noun(t) for t in lines]
        groups = sorted(set(terms))
        if len(groups) > 6:
            raise ValueError("group limit")
        if baseline is None:
            baseline = consistent(
                doc, {w: self.senses(w)[0] for w in labels}, self.encoders[0]
            )["values"]
        return dict(
            doc=doc,
            key=key,
            baseline=baseline,
            groups=groups,
            terms=terms,
            features=self.matrix(groups, labels),
        )


def resolve(item, scores, subset=None):
    # Joint assignment includes one excluded field. Duplicate mentions share a slot.
    doc = item["doc"]
    terms = item["terms"]
    indices = list(range(len(terms))) if subset is None else subset
    groups = sorted({terms[i] for i in indices})
    if len(groups) > 4:
        raise ValueError("outside four-field protocol")
    rows = [item["groups"].index(t) * 4 for t in groups]
    perm = max(
        permutations(range(4), len(groups)),
        key=lambda a: sum(scores[k + j] for k, j in zip(rows, a)),
    )
    links = dict(zip(groups, perm))
    found = [set() for _ in range(4)]
    lines = doc["primary"].splitlines()
    for i in indices:
        found[links[terms[i]]].add(quantity(rewrite(scope(lines[i]), ["context"])))
    values = [next(iter(a)) if len(a) == 1 else None for a in found[:3]]
    conflict = [j for j, a in enumerate(found[:3]) if len(a) > 1]
    opened = None
    for i, amend in enumerate(doc["archive"]):
        field = links.get(noun(amend["title"]))
        if field in conflict:
            opened = i
            if noun(amend["text"]) == noun(amend["title"]):
                values[field] = quantity(amend["text"])
            break
    return dict(values=values, links=links, conflicts=conflict, opened=opened)
