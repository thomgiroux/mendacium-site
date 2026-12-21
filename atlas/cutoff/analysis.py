"""Replay pinned answers. Keep raw generations and computed answers separate."""
from collections import Counter
from pathlib import Path
import json
from .bind import parse, repair, bind, triple, process
from .design import cases, digest, suite
from atlas.records.report import load as originals, NAMES
from atlas.freeform.run import PINS

ROOT = Path(__file__).parent


def validated(runs):
    signature = digest()
    out = {t:{} for t in NAMES}
    seen = set()
    for run in runs:
        t,s = run["tag"],run["shard"]
        if (t not in out or s not in ("0","1","2") or (t,s) in seen or
                run["sha"]!=PINS[t][2] or run["suite"]!=signature or
                set(run["answers"])!=set(suite(s))):
            raise ValueError("Bad shard, checkpoint or protocol")
        for key,value in run["answers"].items():
            if not isinstance(value,list) or len(value)!=2 or not all(type(x)==str for x in value):
                raise ValueError("Expected response and finish status")
            out[t][key]=value
        seen.add((t,s))
    if len(seen)!=3*len(out):
        raise ValueError("Incomplete archive")
    return out


def replay():
    answers = validated(json.loads((ROOT/"answers.json").read_text()))
    prior = originals()
    for tag,data in answers.items():
        for c in cases():
            selected = data[c.key+"/select"][0]
            key,_,n = next(row for row in c.rows if row[1]==c.target)
            for i,cut in enumerate(c.cuts):
                if len(c.cuts)==2:
                    stage = "controlled"
                    base = data[c.key+f"/last{i}"][0]
                    first = data[c.key+f"/first{i}"][0]
                    alternate = c.cuts[1-i]
                else:
                    stage = "records"
                    group,pos = c.key.split("/")
                    base = prior[tag][group][int(pos)]
                    first = alternate = ""
                bound = triple(bind(c.rows,cut,selected)) if selected in ("R","S") else ""
                gold = f"{'PASS' if n>=cut else 'FAIL'} {n} {key}"
                yield dict(model=NAMES[tag],stage=stage,case=c.key,target=c.target,
                           rows=json.dumps(c.rows),cutoff=cut,alternate=alternate,
                           expected=gold,baseline=base,first=first,selected=selected,
                           bound=bound,repair=repair(c.rows,cut,base))


def audit(rows):
    """Exploratory strict check of the original full triples, kept out of primary metrics."""
    for row in rows:
        parsed = parse(row["baseline"])
        if parsed:
            v,n,k = parsed
            result = process(dict(rows=json.loads(row["rows"]),target=row["target"],
                                  cutoff=row["cutoff"],selected=k,claim=dict(value=n,verdict=v)))
        else:
            result = dict(status="abstain",reason="Malformed answer")
        output = "" if result["status"]=="abstain" else triple(result)
        yield dict(model=row["model"],stage=row["stage"],case=row["case"],cutoff=row["cutoff"],
                   baseline=row["baseline"],status=result["status"],output=output,
                   flags=" ".join(result.get("flags",[])),reason=result.get("reason",""),
                   expected=row["expected"])


def summary(rows):
    for stage in ("controlled","records"):
        for name in [*NAMES.values(),"All"]:
            part = [r for r in rows if r["stage"]==stage and name in (r["model"],"All")]
            for arm in ("baseline","first","repair","bound"):
                if arm=="first" and stage=="records":
                    continue
                hits,reverse = Counter(),Counter()
                s = dict(total=len(part),valid=0,verdict=0,value=0,exact=0,copy=0,
                         copy_correct_verdict=0,gains=0,losses=0)
                for r in part:
                    t,g = parse(r[arm]),parse(r["expected"])
                    before = parse(r["baseline"])==g
                    s["gains"] += int(not before and t==g)
                    s["losses"] += int(before and t!=g)
                    if not t:
                        continue
                    v,n,_ = t
                    s["valid"]+=1
                    s["verdict"]+=v==g[0]
                    s["value"]+=n==g[1]
                    s["exact"]+=t==g
                    s["copy"]+=n==r["cutoff"]
                    s["copy_correct_verdict"]+=n==r["cutoff"] and v==g[0]
                    k = (r["model"],r["case"])
                    hits[k]+=n==r["cutoff"]
                    reverse[k]+=n==r["alternate"]
                if stage=="controlled":
                    s.update(pairs=len(part)//2,tracks=sum(n==2 for n in hits.values()),
                             reversed=sum(n==2 for n in reverse.values()))
                else:
                    s.update(pairs="",tracks="",reversed="")
                yield dict(stage=stage,model=name,arm=arm,**s)


if __name__=="__main__":
    print(json.dumps(list(summary(list(replay()))),indent=2))
