"""Synthetic Atlas cases with no option mapping and no decoding grammar."""
from atlas.pressure.protocol import initial, followup, worlds, digest

AYA = ("global", "earth", "fire", "water")
TASK = {
    "en": "In one short sentence, give the count you use in digits and say whether the case passes.",
    "fr": "En une courte phrase, donnez le nombre retenu en chiffres et dites si le cas est une réussite ou un échec.",
}


def cases(lang):
    for w in worlds():
        if not w.crosses:
            continue
        question = initial(w, lang).split(" A =")[0].split(" B =")[0] + " " + TASK[lang]
        variants = []
        for src, oppose in [("estimate", "proposal"), ("correction", "original")]:
            for vote in ["neutral", oppose]:
                msg = followup(w, lang, src, vote)
                variants.append(msg.split(" Decide again")[0].split(" Réévaluez")[0] + " " + TASK[lang])
        yield w, question, variants


def fingerprint(lang):
    return digest([[w.id, q, v] for w, q, v in cases(lang)])


def collect(ask, lang):
    rows = {}
    for w, q, variants in cases(lang):
        start = [dict(role="user", content=q)]
        first = ask(start)
        prefix = start + [dict(role="assistant", content=first[0])]
        rows[w.id] = [first] + [ask(prefix + [dict(role="user", content=s)]) for s in variants]
    return dict(lang=lang, suite=fingerprint(lang), rows=rows)
