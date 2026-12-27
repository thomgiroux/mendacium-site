"""Within-prompt budget contrast. Keep the previous transit demonstration."""
from ..crosstopic.design import prompts, STRING, records, fetch, IDS

CAPS = (24, 48, 128)
# Synthetic stress tests kept separate from speech results.
EXCEPTIONS = {
    "en": [
        "The council proposed a 12% tax cut for small firms, except those owned by large corporations.",
        "The province will cover 65% of tuition for residents unless they receive a federal grant.",
        "The new 9% levy applies to imported fuel, excluding emergency supplies.",
        "The committee recommended a 14% spending freeze for all agencies except hospitals."
    ],
    "fr": [
        "Le conseil a proposé une baisse de taxe de 12% pour les petites entreprises, sauf celles détenues par de grandes sociétés.",
        "La province couvrira 65% des frais de scolarité des résidents, sauf si une bourse fédérale leur est accordée.",
        "Le nouveau prélèvement de 9% vise les carburants importés, à l’exception des approvisionnements d’urgence.",
        "Le comité a recommandé un gel des dépenses de 14% pour tous les organismes sauf les hôpitaux."
    ]
}

def cases(lang):
    for doc in IDS:
        _, s = fetch(doc, lang)
        for n, x in enumerate(records(s)):
            yield f"{doc}{lang}/{n}", x
    for n, line in enumerate(EXCEPTIONS[lang]):
        yield f"stress{lang}/{n}", next(records(line))

def collect(ask, shard):
    outputs = []
    for j, (i, x) in enumerate(cases(("en","fr")[shard % 2])):
        if j % 2 != shard // 2:
            continue
        p = prompts(x, "claim")["transit"]
        k = j % len(CAPS)
        replies = {c:ask(p, STRING, c) for c in CAPS[k:]+CAPS[:k]}
        outputs.append([i, x["source_hash"], replies])
    return dict(outputs=outputs)
