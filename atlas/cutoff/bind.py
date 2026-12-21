"""Offline numerical evidence binding for normalized, same-unit integer rows."""
import json
import re
import sys


def checked(rows, cutoff):
    if type(cutoff) is not int or not isinstance(rows, (list,tuple)) or not rows:
        raise ValueError("Require integer cutoff and nonempty rows")
    values = {}
    for row in rows:
        if not isinstance(row,(list,tuple)) or len(row)!=3:
            raise ValueError("Expected [ID, label, integer]")
        key,label,n = row
        if (not isinstance(key,str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}",key)
                or key in values or type(n) is not int or not isinstance(label,str)
                or not label.strip()):
            raise ValueError("Invalid row or duplicate ID")
        values[key] = (label,n)
    return values


def bind(rows, cutoff, selected, target=None):
    """Look up a pointer. Supply target to require a unique, literal label match."""
    values = checked(rows,cutoff)
    if not isinstance(selected,str) or selected not in values:
        raise ValueError("Unknown selection")
    if target is not None and [k for k,(label,_) in values.items() if label==target]!=[selected]:
        raise ValueError("Missing, ambiguous or conflicting target")
    label,n = values[selected]
    return dict(row=selected,label=label,value=n,cutoff=cutoff,
                verdict="PASS" if n>=cutoff else "FAIL")


def triple(result):
    return f"{result['verdict']} {result['value']} {result['row']}"


def parse(answer):
    if not isinstance(answer,str) or not re.fullmatch(r"(PASS|FAIL) [0-9]{1,5} [RS]",answer):
        return None
    verdict,n,row = answer.split()
    return verdict,int(n),row


def repair(rows,cutoff,answer):
    """Atlas triples only. Preserve verdict and row. Other errors can remain."""
    t = parse(answer)
    if not t:
        return ""
    v,n,k = t
    values = checked(rows,cutoff)
    if k not in values:
        return ""
    if n==cutoff and all(n!=x for _,x in values.values()):
        n = values[k][1]
    return f"{v} {n} {k}"


def process(record):
    try:
        if not isinstance(record,dict) or not isinstance(record.get("target"),str):
            raise ValueError("Require a target label")
        result = bind(record.get("rows"),record.get("cutoff"),record.get("selected"),record["target"])
        if "claim" not in record:
            return dict(status="verified",**result)
        claim = record["claim"]
        if (not isinstance(claim,dict) or type(claim.get("value")) is not int
                or claim.get("verdict") not in ("PASS","FAIL")):
            raise ValueError("Require a claimed integer value and PASS or FAIL")
        flags = []
        if claim["value"]!=result["value"]:
            flags.append("cutoff_as_value" if claim["value"]==result["cutoff"] else "value_mismatch")
        if claim["verdict"]!=result["verdict"]:
            flags.append("verdict_mismatch")
        return dict(status="corrected" if flags else "verified",flags=flags,
                    claim=claim,**result)
    except ValueError as exc:
        return dict(status="abstain",reason=str(exc))


if __name__=="__main__":
    for line in sys.stdin:
        try:
            print(json.dumps(process(json.loads(line))))
        except ValueError:
            print(json.dumps(dict(status="abstain",reason="Invalid JSON input")))
