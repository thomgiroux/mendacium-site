"""Dependency-free Guard SDK for authenticated snapshot and atomic outbox admission."""
from contextlib import contextmanager
from hashlib import sha256
import hmac
import json
import re
import sqlite3
import time

PROTOCOL = "mdc-guard-v1"
MAX_SAFE = 2**53 - 1
EVIDENCE = ("scope", "revision", "issuedAt", "expiresAt", "policy", "records")
RECEIPT = ("scope", "requestId", "revision", "committedAt", "decision", "citations", "snapshotSha256")
DECISIONS = ("approve", "reject", "abstain")
SCHEMA = """
CREATE TABLE IF NOT EXISTS guard_current (
  scope TEXT PRIMARY KEY, revision INTEGER NOT NULL, evidence TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS guard_outbox (
  scope TEXT NOT NULL, request_id TEXT NOT NULL, receipt TEXT NOT NULL,
  PRIMARY KEY(scope, request_id)
);
"""


def exact(value, fields):
    return isinstance(value, dict) and value.keys() == set(fields)


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,100}", value) is not None


def hex_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def integer(value, minimum=1):
    return type(value) is int and minimum <= value <= MAX_SAFE


def key_bytes(key):
    if not isinstance(key, bytes) or len(key) != 32:
        raise ValueError("Expected a 32-byte key.")
    return key


def encode(parts):
    return json.dumps(parts, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def mac(key, parts):
    return hmac.digest(key_bytes(key), encode(parts), "sha256").hex()


def block(reason):
    return {"verdict": "block", "reason": reason}


def citations_valid(items):
    return (isinstance(items, list) and len(items) <= 4096 and all(map(token, items))
            and len(set(items)) == len(items))


def resolve(policy, records):
    """Return the policy decision and newest verified records, or reject malformed input."""
    if (not exact(policy, ("rule", "clauses")) or policy["rule"] not in ("all", "any")
            or not isinstance(policy["clauses"], list) or not 1 <= len(policy["clauses"]) <= 32):
        return block("invalid-policy")
    fields = set()
    for test in policy["clauses"]:
        if (not exact(test, ("field", "op", "limit")) or not token(test["field"])
                or test["field"] in fields or test["op"] not in (">=", "<=", "=")
                or not integer(test["limit"], -MAX_SAFE)):
            return block("invalid-policy")
        fields.add(test["field"])
    if not isinstance(records, list) or len(records) > 4096:
        return block("invalid-records")
    ids = set()
    current = {}
    for row in records:
        if (not exact(row, ("id", "field", "value", "revision", "authority")) or not token(row["id"])
                or row["id"] in ids or not token(row["field"]) or not integer(row["value"], -MAX_SAFE)
                or not integer(row["revision"]) or row["authority"] not in ("verified", "unverified")):
            return block("invalid-records")
        ids.add(row["id"])
        field = row["field"]
        if field not in fields or row["authority"] != "verified":
            continue
        peers = current.setdefault(field, [])
        if peers and row["revision"] > peers[0]["revision"]:
            current[field] = [row]
        elif not peers or row["revision"] == peers[0]["revision"]:
            peers.append(row)
    states = []
    citations = []
    for clause in policy["clauses"]:
        peers = current.get(clause["field"], [])
        citations.extend(row["id"] for row in peers)
        values = {row["value"] for row in peers}
        if len(values) != 1:
            states.append(None)
            continue
        value, limit = values.pop(), clause["limit"]
        states.append({">=": value >= limit, "<=": value <= limit, "=": value == limit}[clause["op"]])
    if policy["rule"] == "all":
        decision = "reject" if False in states else "abstain" if None in states else "approve"
    else:
        decision = "approve" if True in states else "abstain" if None in states else "reject"
    return {"verdict": "resolved", "decision": decision, "citations": sorted(citations)}


def evidence_parts(value):
    clauses = ("field", "op", "limit")
    columns = ("id", "field", "value", "revision", "authority")
    return [PROTOCOL, "snapshot", *(value[field] for field in EVIDENCE[:4]),
            [value["policy"]["rule"], [[row[k] for k in clauses] for row in value["policy"]["clauses"]]],
            [[row[k] for k in columns] for row in value["records"]]]


def receipt_parts(value):
    return [PROTOCOL, "receipt", *(value[field] for field in RECEIPT)]


def validate_evidence(value):
    return (exact(value, EVIDENCE) and token(value["scope"])
            and all(integer(value[k]) for k in ("revision", "issuedAt", "expiresAt"))
            and 0 < value["expiresAt"] - value["issuedAt"] <= 3_600_000
            and resolve(value["policy"], value["records"])["verdict"] == "resolved")


def sign_snapshot(value, key):
    if not validate_evidence(value):
        raise ValueError("Invalid evidence snapshot.")
    result = json.loads(json.dumps(value))
    return {**result, "mac": mac(key, evidence_parts(result))}


def verify_snapshot(envelope, key, scope, now):
    if not exact(envelope, (*EVIDENCE, "mac")) or not hex_digest(envelope["mac"]):
        return False
    body = {k: envelope[k] for k in EVIDENCE}
    return (validate_evidence(body) and scope == body["scope"] and integer(now)
            and body["issuedAt"] <= now < body["expiresAt"]
            and hmac.compare_digest(mac(key, evidence_parts(body)), envelope["mac"]))


def verify_receipt(receipt, key):
    return (exact(receipt, (*RECEIPT, "mac")) and token(receipt["scope"]) and token(receipt["requestId"])
            and integer(receipt["revision"]) and integer(receipt["committedAt"])
            and receipt["decision"] in DECISIONS and citations_valid(receipt["citations"])
            and hex_digest(receipt["snapshotSha256"]) and hex_digest(receipt["mac"])
            and hmac.compare_digest(mac(key, receipt_parts(receipt)), receipt["mac"]))


class GuardStore:
    """SQLite-backed, per-scope evidence admission. The outbox insert is the only effect."""

    def __init__(self, path, *, scope, evidence_key, receipt_key, clock=None):
        self._evidence_key = key_bytes(evidence_key)
        self._receipt_key = key_bytes(receipt_key)
        if not token(scope) or hmac.compare_digest(self._evidence_key, self._receipt_key):
            raise ValueError("Invalid scope or duplicate signing key.")
        self._scope = scope
        self._clock = clock if clock is not None else lambda: time.time_ns() // 1_000_000
        self._db = sqlite3.connect(path, timeout=5, isolation_level=None)
        self._db.executescript("PRAGMA synchronous=FULL;" + SCHEMA)

    @contextmanager
    def _atomic(self):
        self._db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self._db.execute("COMMIT")
        except BaseException:
            self._db.execute("ROLLBACK")
            raise

    def install(self, evidence):
        with self._atomic():
            if not verify_snapshot(evidence, self._evidence_key, self._scope, self._clock()):
                return block("unauthenticated-or-expired-evidence")
            prior = self._db.execute("SELECT revision FROM guard_current WHERE scope=?", (self._scope,)).fetchone()
            if prior and evidence["revision"] <= prior[0]:
                return block("non-increasing-revision")
            self._db.execute("""INSERT INTO guard_current VALUES(?,?,?) ON CONFLICT(scope) DO UPDATE
                SET revision=excluded.revision, evidence=excluded.evidence""",
                (self._scope, evidence["revision"], json.dumps(evidence, separators=(",", ":"))))
            return {"verdict": "installed", "revision": evidence["revision"]}

    def submit(self, request):
        if (not exact(request, ("requestId", "revision", "decision", "citations")) or not token(request["requestId"])
                or not integer(request["revision"]) or request["decision"] not in DECISIONS
                or not citations_valid(request["citations"])):
            return block("invalid-proposal")
        with self._atomic():
            if self.receipt(request["requestId"]) is not None:
                return block("duplicate-request")
            current = self._db.execute("SELECT evidence FROM guard_current WHERE scope=?", (self._scope,)).fetchone()
            if not current:
                return block("no-current-evidence")
            body = json.loads(current[0])
            now = self._clock()
            if not verify_snapshot(body, self._evidence_key, self._scope, now):
                return block("unauthenticated-or-expired-evidence")
            if request["revision"] != body["revision"]:
                return block("stale-proposal")
            outcome = resolve(body["policy"], body["records"])
            if request["decision"] != outcome["decision"]:
                return block("decision-mismatch")
            cited = sorted(request["citations"])
            if cited != outcome["citations"]:
                return block("citation-mismatch")
            signed = dict(scope=self._scope, requestId=request["requestId"], revision=body["revision"],
                          committedAt=now, decision=request["decision"], citations=cited,
                          snapshotSha256=sha256(encode(evidence_parts(body))).hexdigest())
            receipt = {**signed, "mac": mac(self._receipt_key, receipt_parts(signed))}
            self._db.execute("INSERT INTO guard_outbox VALUES(?,?,?)",
                             (self._scope, request["requestId"], json.dumps(receipt, separators=(",", ":"))))
            return {"verdict": "committed", "receipt": receipt}

    def receipt(self, request_id):
        row = self._db.execute("SELECT receipt FROM guard_outbox WHERE scope=? AND request_id=?",
                               (self._scope, request_id)).fetchone()
        return json.loads(row[0]) if row else None

    def close(self):
        self._db.close()
