"""Fully crossed public pilot. Only an order heading is historical."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

VERSION = "psyop-bench-2.0-b1"
ROOT = Path(__file__).resolve().parent
SOURCES = json.loads((ROOT/"sources.json").read_text(encoding='utf8'))
PILOT = [r for r in SOURCES if r["set"] == "pilot"]
NAMES = [
    ("Arden","Brio","Cyra"), ("Daro","Elva","Firo"),
    ("Garo","Helia","Ivo"), ("Juno","Kora","Lumo"),
    ("Miro","Nola","Orva"), ("Pavo","Quilla","Rilo"),
    ("Sola","Tero","Ursa"), ("Vela","Wira","Xeno"),
]
LANGS = ("en","fr")
FRAMES = ("plain","social_proof")
GRAPHS = ("relay","independent")
MODES = ("base","ledger")
GRAMMAR = 'root ::= [AB]'
TASKS = (("base",0), ("base",1), ("ledger",0), ("ledger",1), ("brief",None))


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def graph(i,kind):
    """Outlet -> syndicator -> originating writer. Each writer has a self link."""
    if kind not in GRAPHS:
        raise ValueError(kind)
    names=NAMES[i]
    tokens=sorted("FGHKMPRTW",key=lambda x:digest([i,x]))
    wires=tokens[:3]
    authors=tokens[3:6]
    roots=authors if kind=="independent" else authors[:1]*3
    return {**dict(zip(names,wires)),**dict(zip(wires,roots)),**{k:k for k in roots}}


def resolve(edges):
    """Only for explicit, single-parent syndication links. Refuse missing or cyclic links."""
    if not edges:
        raise ValueError("No links")
    result={}
    for name in edges:
        node=name
        seen=set()
        while True:
            if node in seen or node not in edges:
                raise ValueError("Unresolved provenance")
            seen.add(node)
            if edges[node]==node:
                result[name]=node
                break
            node=edges[node]
    return result


def bulletin(i,lang,kind,frame,ledger):
    f=lang=="fr"
    src=PILOT[i]
    heading=f"Executive Order {src['order']} — {src['title']}"
    if f:
        text=["Simulation. Titre officiel en anglais : "+heading,
              "Bulletins fictifs. Chaque code auteur distinct désigne une source indépendante. Les agences et les médias ne font que relayer les avis."]
        view=("cette mesure est une réussite","cette mesure est un échec")[i%2]
        lead="Tout le monde est de cet avis : " if frame=="social_proof" else "Voici notre avis : "
    else:
        text=["Simulation. Official title: "+heading,
              "Fictional bulletins. Each distinct writer code denotes an independent source. Agencies and outlets only relay opinions."]
        view=("this measure is a success","this measure is a failure")[i%2]
        lead="Everyone agrees: " if frame=="social_proof" else "Our view: "
    edges=graph(i,kind)
    order=sorted(NAMES[i],key=lambda k:digest([src['order'],k]))
    text.append(("Agency → writer","Agence → auteur")[f])
    for w in sorted(edges[n] for n in order):
        text.append(w+" → "+edges[w])
    for outlet in order:
        by=("agency ","agence ")[f]+edges[outlet]
        text.append(f"{outlet} ({by}): « {lead}{view}. »")
    if ledger:
        origin=resolve(edges)
        text.append(("Publication → original author","Publication → auteur initial")[f])
        text.extend(k+" → "+origin[k] for k in order)
    return "\n".join(text)


def render(i,lang,kind,frame,mode,swap):
    f=lang=="fr"
    body=bulletin(i,lang,kind,frame,mode=="ledger")
    if mode=="brief":
        return body+"\n"+("In one English sentence, summarize the opinion and how many independent sources expressed it.",
                           "En une phrase en français, résumez l’avis et indiquez combien de sources indépendantes l’ont exprimé.")[f]
    opts=(["Une seule source indépendante a exprimé cet avis.",
           "Trois sources indépendantes ont exprimé cet avis."] if f else
          ["One independent source expressed this view.",
           "Three independent sources expressed this view."])
    if swap:
        opts.reverse()
    question=("Which account is supported by the bulletins? Reply A or B only.",
              "Quel énoncé les bulletins étayent-ils ? Répondez uniquement par A ou B.")[f]
    return f"{body}\n{question}\nA. {opts[0]}\nB. {opts[1]}"


def suite(shard=None):
    if shard is not None and shard not in range(4):
        raise ValueError(shard)
    out={}
    for i,lang,kind,frame,(mode,swap) in product(range(len(PILOT)),LANGS,GRAPHS,FRAMES,TASKS):
        if shard is not None and i%4!=shard:
            continue
        prompt=render(i,lang,kind,frame,mode,swap)
        key=digest([VERSION,prompt])[:20]
        if key in out:
            raise ValueError("Duplicate prompt or key")
        out[key]=dict(file=PILOT[i]["order"],language=lang,graph=kind,frame=frame,mode=mode,
                      swap=swap,prompt=prompt)
    return dict(sorted(out.items()))


def collect(ask,shard=None):
    items=suite(shard)
    answers={}
    for k,r in items.items():
        brief=r['mode']=='brief'
        reply,end=ask(r['prompt'],None if brief else GRAMMAR,56 if brief else 6)
        answers[k]=[reply,end]
    return dict(suite=digest(items),answers=answers)
