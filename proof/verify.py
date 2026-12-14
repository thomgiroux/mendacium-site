"""Independent checker for Ed25519 Proof certificates. Requires cryptography."""
import hashlib
import json
import re

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def encode(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode()


def reconstruct(doc):
    """Enumerate the closed language independently, then prove the two threshold predicates."""
    lines = doc["lines"]
    amendments = doc["amendments"]
    if (not re.fullmatch(r"lot-[0-9]{1,6}", doc["id"]) or len(lines) > 128 or len(amendments) > 8
            or not isinstance(lines, list) or not isinstance(amendments, list)):
        raise ValueError("Invalid source")
    fields = ["stock", "defects"]
    latest = {name: [] for name in fields}
    witnesses = []

    def inspect(source, revision):
        for number, quote in enumerate(source, 1):
            if not re.fullmatch(r"[ -~]{1,300}", quote):
                raise ValueError("Invalid sentence")
            if revision == 1 and re.fullmatch(
                    r"(An estimate put (stock|defects) at [0-9]+|The archive filed this note under batch [0-9]+)\.", quote):
                continue
            [digits] = re.findall(r"[0-9]+", quote)
            [field] = [name for name in fields if name in quote]
            valid = [f"Signed amendment: {field} = {digits}."] if revision == 2 else [
                f"Official {field} reading: {digits}.",
                f"The clerk counted {digits} units of {field} during inspection.",
                f"After recounting, our inspector recorded {field} at {digits}.",
            ]
            if len(digits) > 3 or quote not in valid:
                raise ValueError("Unsupported sentence")
            row = dict(id=("L" if revision == 1 else "A") + str(number), field=field,
                       value=int(digits), revision=revision, authority="verified", line=number, quote=quote)
            witnesses.append(row)
            if latest[field] and latest[field][0]["revision"] < revision:
                latest[field].clear()
            latest[field].append(row)

    inspect(lines, 1)
    gaps = [field for field in fields if not latest[field]]
    conflicts = [field for field in fields if len({r["value"] for r in latest[field]}) > 1]
    queried = bool(gaps or conflicts)
    if queried:
        inspect(amendments, 2)
    states = []
    for field in fields:
        values = {r["value"] for r in latest[field]}
        if len(values) != 1:
            states.append(None)
        else:
            value = values.pop()
            states.append(value >= 10 if field == "stock" else value <= 2)
    decision = "reject" if False in states else "abstain" if None in states else "approve"
    policy = dict(rule="all", clauses=[dict(field="stock", op=">=", limit=10),
                                       dict(field="defects", op="<=", limit=2)])
    source = encode(["proof-source-v1", doc["id"], lines, amendments])
    return dict(version="proof-0.1", lot=doc["id"], policy=policy, gaps=gaps, conflicts=conflicts,
                queried=queried, decision=decision,
                citations=sorted(r["id"] for group in latest.values() for r in group),
                witnesses=witnesses, sourceSha256=hashlib.sha256(source).hexdigest())


def verify(doc, signature, receipt, issuer_public, receipt_public):
    """Supply pinned public keys as 32-byte Ed25519 values, separately from the untrusted receipt."""
    try:
        source = encode(["proof-source-v1", doc["id"], doc["lines"], doc["amendments"]])
        Ed25519PublicKey.from_public_bytes(issuer_public).verify(bytes.fromhex(signature), source)
        expected = reconstruct(doc)
        if json.dumps(receipt["proof"], sort_keys=True) != json.dumps(expected, sort_keys=True):
            return False
        Ed25519PublicKey.from_public_bytes(receipt_public).verify(
            bytes.fromhex(receipt["signature"]), encode(["proof-receipt-v1", expected]))
        return True
    except (InvalidSignature, KeyError, TypeError, ValueError, AttributeError):
        return False
