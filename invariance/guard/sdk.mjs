import { createHash, createHmac, timingSafeEqual } from 'node:crypto';
import { DatabaseSync } from 'node:sqlite';
import { assess, resolve } from './guard.mjs';

const protocol = 'mdc-guard-v1';
const token = value => typeof value === 'string' && /^[A-Za-z0-9_-]{1,100}$/.test(value);
const hex = value => typeof value === 'string' && /^[0-9a-f]{64}$/.test(value);
const integer = value => Number.isSafeInteger(value) && value > 0;
const exact = (value, fields) => value !== null && typeof value === 'object' && !Array.isArray(value)
  && Object.keys(value).length === fields.length && fields.every(field => Object.hasOwn(value, field));
const keyBytes = key => {
  if (!(key instanceof Uint8Array) || key.length !== 32) throw Error('Expected a 32-byte key.');
  return Buffer.from(key);
};
const encode = parts => JSON.stringify(parts);
const sign = (key, parts) => createHmac('sha256', key).update(encode(parts)).digest('hex');
const verify = (key, parts, mac) => hex(mac) &&
  timingSafeEqual(Buffer.from(sign(key, parts), 'hex'), Buffer.from(mac, 'hex'));

function evidenceParts(value) {
  return [protocol, 'snapshot', value.scope, value.revision, value.issuedAt, value.expiresAt,
    [value.policy.rule, value.policy.clauses.map(c => [c.field, c.op, c.limit])],
    value.records.map(r => [r.id, r.field, r.value, r.revision, r.authority])];
}
const receiptParts = value => [protocol, 'receipt', value.scope, value.requestId, value.revision,
  value.committedAt, value.decision, value.citations, value.snapshotSha256];
const evidenceFields = ['scope', 'revision', 'issuedAt', 'expiresAt', 'policy', 'records'];
const receiptFields = ['scope', 'requestId', 'revision', 'committedAt', 'decision', 'citations', 'snapshotSha256'];
const epoch = revision => `v${revision}`;
const snapshotDigest = body => createHash('sha256').update(encode(evidenceParts(body))).digest('hex');
const block = reason => ({ verdict: 'block', reason });
const decision = value => ['approve', 'reject', 'abstain'].includes(value);
const validCitations = value => Array.isArray(value) && value.length <= 4096 &&
  value.every(token) && new Set(value).size === value.length;

function validateEvidence(value) {
  if (!exact(value, evidenceFields) || !token(value.scope) || !integer(value.revision) ||
      !integer(value.issuedAt) || !integer(value.expiresAt) || value.expiresAt <= value.issuedAt ||
      value.expiresAt - value.issuedAt > 3_600_000) return false;
  const current = epoch(value.revision);
  return resolve(value.policy, { epoch: current, records: value.records }, current).verdict === 'resolved';
}

export function signSnapshot(value, key) {
  if (!validateEvidence(value)) throw Error('Invalid evidence snapshot.');
  const copy = JSON.parse(JSON.stringify(value));
  return { ...copy, mac: sign(keyBytes(key), evidenceParts(copy)) };
}

export function verifySnapshot(envelope, key, scope, now) {
  if (!exact(envelope, [...evidenceFields, 'mac'])) return false;
  const { mac, ...body } = envelope;
  return validateEvidence(body) && scope === envelope.scope && integer(now) &&
    now >= body.issuedAt && now < body.expiresAt && verify(keyBytes(key), evidenceParts(body), mac);
}

export function verifyReceipt(receipt, key) {
  if (!exact(receipt, [...receiptFields, 'mac']) || !token(receipt.scope) || !token(receipt.requestId) ||
      !integer(receipt.revision) || !integer(receipt.committedAt) || !decision(receipt.decision) ||
      !validCitations(receipt.citations) || !hex(receipt.snapshotSha256)) return false;
  return verify(keyBytes(key), receiptParts(receipt), receipt.mac);
}

const schema = `
  CREATE TABLE IF NOT EXISTS guard_current (
    scope TEXT PRIMARY KEY, revision INTEGER NOT NULL, evidence TEXT NOT NULL
  );
  CREATE TABLE IF NOT EXISTS guard_outbox (
    scope TEXT NOT NULL, request_id TEXT NOT NULL, receipt TEXT NOT NULL,
    PRIMARY KEY(scope, request_id)
  );
`;

// The committed effect is the outbox insert. No external callback executes inside this API.
export class GuardStore {
  #db;
  #scope;
  #evidenceKey;
  #receiptKey;
  #clock;

  constructor(path, { scope, evidenceKey, receiptKey, clock = Date.now }) {
    if (!token(scope) || typeof clock !== 'function') throw Error('Invalid store scope or clock.');
    this.#scope = scope;
    this.#evidenceKey = keyBytes(evidenceKey);
    this.#receiptKey = keyBytes(receiptKey);
    if (timingSafeEqual(this.#evidenceKey, this.#receiptKey)) throw Error('Use distinct signing keys.');
    this.#clock = clock;
    this.#db = new DatabaseSync(path);
    this.#db.exec('PRAGMA busy_timeout=5000; PRAGMA synchronous=FULL; ' + schema);
  }

  #atomic(operation) {
    this.#db.exec('BEGIN IMMEDIATE');
    try {
      const result = operation();
      this.#db.exec('COMMIT');
      return result;
    } catch (error) {
      this.#db.exec('ROLLBACK');
      throw error;
    }
  }

  install(evidence) {
    return this.#atomic(() => {
      if (!verifySnapshot(evidence, this.#evidenceKey, this.#scope, this.#clock())) return block('unauthenticated-or-expired-evidence');
      const prior = this.#db.prepare('SELECT revision FROM guard_current WHERE scope=?').get(this.#scope);
      if (prior && evidence.revision <= prior.revision) return block('non-increasing-revision');
      this.#db.prepare(`INSERT INTO guard_current VALUES(?,?,?) ON CONFLICT(scope) DO UPDATE
        SET revision=excluded.revision, evidence=excluded.evidence`).run(this.#scope, evidence.revision, JSON.stringify(evidence));
      return { verdict: 'installed', revision: evidence.revision };
    });
  }

  submit(request) {
    if (!exact(request, ['requestId', 'revision', 'decision', 'citations']) || !token(request.requestId) ||
      !integer(request.revision) || !decision(request.decision) || !validCitations(request.citations)) return block('invalid-proposal');
    return this.#atomic(() => {
      if (this.receipt(request.requestId)) return block('duplicate-request');
      const current = this.#db.prepare('SELECT evidence FROM guard_current WHERE scope=?').get(this.#scope);
      if (!current) return block('no-current-evidence');
      const body = JSON.parse(current.evidence);
      const now = this.#clock();
      if (!verifySnapshot(body, this.#evidenceKey, this.#scope, now)) return block('unauthenticated-or-expired-evidence');
      if (request.revision !== body.revision) return block('stale-proposal');
      const currentEpoch = epoch(body.revision);
      const check = assess(body.policy, { epoch: currentEpoch, records: body.records },
        { epoch: currentEpoch, decision: request.decision, citations: request.citations }, currentEpoch);
      if (check.verdict !== 'allow') return check;
      const signed = { scope: this.#scope, requestId: request.requestId, revision: body.revision,
        committedAt: now, decision: request.decision, citations: [...request.citations].sort(),
        snapshotSha256: snapshotDigest(body) };
      const receipt = { ...signed, mac: sign(this.#receiptKey, receiptParts(signed)) };
      this.#db.prepare('INSERT INTO guard_outbox VALUES(?,?,?)').run(this.#scope, request.requestId, JSON.stringify(receipt));
      return { verdict: 'committed', receipt };
    });
  }

  receipt(requestId) {
    const row = this.#db.prepare('SELECT receipt FROM guard_outbox WHERE scope=? AND request_id=?').get(this.#scope, requestId);
    return row ? JSON.parse(row.receipt) : null;
  }

  close() { this.#db.close(); }
}
