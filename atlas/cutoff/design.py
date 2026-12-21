"""Fixed paired experiment. Only prompt and grammar go to inference."""
from dataclasses import asdict, dataclass
import hashlib
import json
import random
from atlas.records.bench import GRAMMAR, groups

POINTER = 'root ::= [RS]'


@dataclass(frozen=True)
class Case:
    key: str
    data: str
    rows: tuple
    target: str
    cuts: tuple
    shard: int

    def inputs(self):
        body = "\n".join(f"{k} | {label} = {v}" for k,label,v in self.rows)
        target = f"Target: {self.target}."
        yield self.key+"/select", (f"{self.data}\n{body}\n{target} Give only its row ID.", POINTER)
        if self.key.startswith("pair"):
            for i,cut in enumerate(self.cuts):
                rule = f"Test rule: PASS if the target value >= {cut}, otherwise FAIL."
                task = "Give the verdict, target value in digits and its row ID separated by spaces."
                yield f"{self.key}/last{i}", (f"{self.data}\n{body}\n{target} {rule} {task}", GRAMMAR)
                yield f"{self.key}/first{i}", (f"{self.data}\n{rule}\n{body}\n{target} {task}", GRAMMAR)


def cases():
    # Cross digit width, lower-row position and ID. Both targets per display.
    rng = random.Random(83021)
    for i in range(24):
        width = 2 + i//6
        lo, a, b, hi = sorted(rng.sample(range(10**(width-1),10**width),4))
        names = ("North","South") if i%3==0 else (("West","East") if i%3==1 else ("Lake","Hill"))
        codes = "RS" if (i//2)%2==0 else "SR"
        rows = tuple(zip(codes, names if (i//4)%2==0 else names[::-1], (lo,hi)))
        for j,(_,label,_) in enumerate(rows):
            yield Case(f"pair{i:02d}-{j}", "Data: synthetic unit counts.",
                       rows[::-1] if i%2 else rows, label, (a,b), (i%3 + i//6)%3)
    for i,(key,batch) in enumerate(groups()):
        for j,(q,_) in enumerate(batch):
            data,x,y,task = q.splitlines()
            rows = tuple((r[0],r[4:].rsplit(" = ",1)[0],int(r.split(" = ")[1])) for r in (x,y))
            label = task.split(". Test rule:")[0][8:]
            cut = int(task.split(">= ")[1].split(",")[0])
            yield Case(f"{key}/{j}",data,rows,label,(cut,),i%3)


def suite(shard):
    calls = [p for case in cases() if case.shard==int(shard) for p in case.inputs()]
    random.Random(7103+int(shard)).shuffle(calls)
    return dict(calls)


def digest():
    spec = [[asdict(c),list(c.inputs())] for c in cases()]
    return hashlib.sha256(json.dumps([spec,*[list(suite(i)) for i in range(3)]]).encode()).hexdigest()
