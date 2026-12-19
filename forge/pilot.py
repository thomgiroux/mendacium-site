"""Checkpointed two-provider annotation development pilot; no network by default."""
import hashlib
import json
import os
import tempfile
from collections import Counter
from pathlib import Path

LABELS = "none appeal_to_fear false_dichotomy appeal_to_authority scarcity_urgency social_proof guilt_shame flattery_ingratiation gaslighting loaded_language appeal_to_tradition appeal_to_nature slippery_slope ad_hominem".split()
VERSION = 1


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     allow_nan=False).encode()).hexdigest()


def strict_parse(raw, n):
    """Never infer a label from prose or impute confidence."""
    try:
        items = json.loads(raw)
    except (ValueError, TypeError):
        return {}
    if not isinstance(items, list):
        return {}
    counts = Counter(x.get('n') for x in items if isinstance(x, dict)
                     and type(x.get('n')) is int)
    return {str(x['n']): [x['label'], x['confidence']] for x in items
            if isinstance(x, dict) and type(x.get('n')) is int
            and 1 <= x['n'] <= n and counts[x['n']] == 1
            and x.get('label') in LABELS
            and type(x.get('confidence')) in (float, int)
            and 0 <= x['confidence'] <= 1}


def prepare(rows, template, pack):
    """Rows must have chunk_id, text, language, label (reference only)."""
    if type(pack) is not int or not 1 <= pack <= 30:
        raise ValueError('pack must be 1..30')
    if not 1 <= len(rows) <= 100:
        raise ValueError('development pilot requires 1..100 rows')
    if any(not isinstance(r.get(k), str) or not r[k].strip()
           for r in rows for k in ('chunk_id', 'text', 'language')):
        raise ValueError('missing reference ID, text or language')
    if len({r['chunk_id'] for r in rows}) != len(rows):
        raise ValueError('duplicate reference IDs')
    if any(r.get('label') not in LABELS for r in rows):
        raise ValueError('invalid reference label')
    reference = [{k: r[k] for k in ('chunk_id', 'text', 'language', 'label')} for r in rows]
    prompts = []
    for offset in range(0, len(rows), pack):
        group = rows[offset:offset+pack]
        texts = '\n\n'.join(f'[{j+1}] (language: {r["language"]})\n"""{r["text"]}"""'
                              for j, r in enumerate(group))
        prompts.append(template.format(labels='\n'.join('- '+x for x in LABELS), texts=texts))
    return reference, prompts


def save(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.pilot-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(state, f, sort_keys=True, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def run(rows, template, path, *, provider, model, ask, pack=15,
        max_requests=0, retry_interrupted=False, settings=None):
    """ask(prompt) returns (raw text, reported model ID); caller owns limits.

    One writer per path. A failed/in-flight batch requires explicit retry;
    completed batches, including malformed replies, are not requested again.
    This cap is per invocation, not the provider's remaining daily quota.
    No passage text, raw response or credential is saved.
    """
    if type(max_requests) is not int or not 0 <= max_requests <= 100:
        raise ValueError('max_requests must be 0..100')
    reference, prompts = prepare(rows, template, pack)
    path = Path(path)
    spec = dict(version=VERSION, provider=provider, requested_model=model,
                reference_hash=digest(reference), protocol_hash=digest(prompts),
                pack=pack, n=len(rows), settings=settings or {})
    if path.exists():
        state = json.loads(path.read_text(encoding='utf-8'))
        if state['spec'] != spec:
            raise ValueError('checkpoint scope changed; use a new path')
    else:
        state = dict(spec=spec, batches={}, pending=None, attempts=0)
    if state['pending'] is not None and not retry_interrupted:
        return state, 'interrupted: explicit retry required'
    calls = 0
    for idx, prompt in enumerate(prompts):
        key = str(idx)
        if key in state['batches']:
            continue
        if calls >= max_requests:
            return state, 'request budget reached'
        state['pending'] = key
        state['attempts'] += 1
        save(path, state)  # record the attempt before any external request
        calls += 1
        try:
            raw, actual_model = ask(prompt)
        except Exception as e:
            # Do not store exception text, which may contain private content.
            return state, 'request stopped: ' + type(e).__name__
        size = min(pack, len(rows)-idx*pack)
        state['batches'][key] = dict(predictions=strict_parse(raw, size),
                                     reported_model=str(actual_model or 'unknown'))
        state['pending'] = None
        save(path, state)
    return state, 'complete'


def predictions(state):
    pack = state['spec']['pack']
    return {int(b)*pack+int(k)-1: value
            for b, record in state['batches'].items()
            for k, value in record['predictions'].items()}


def compare(rows, primary, second):
    """Development metrics: accepted accuracy never hides abstention."""
    reference = [{k: r[k] for k in ('chunk_id', 'text', 'language', 'label')} for r in rows]
    if any(s['spec']['reference_hash'] != digest(reference) for s in (primary, second)):
        raise ValueError('reference mismatch')
    if primary['spec']['protocol_hash'] != second['spec']['protocol_hash']:
        raise ValueError('protocol mismatch')
    if primary['spec']['provider'] == second['spec']['provider']:
        raise ValueError('expected independent provider lanes')
    a, b = predictions(primary), predictions(second)
    same = {i: a[i] for i in a.keys() & b.keys() if a[i][0] == b[i][0]}
    selective = {i: v for i, v in a.items() if i in same or (v[0] == 'none' and v[1] >= .8)}
    def score(p):
        correct = sum(v[0] == rows[i]['label'] for i, v in p.items())
        return dict(n=len(rows), accepted=len(p), correct=correct,
                    accepted_accuracy=correct/len(p) if p else None,
                    correct_per_reference=correct/len(rows),
                    class_counts={lab: dict(reference=sum(r['label']==lab for r in rows),
                        accepted=sum(rows[i]['label']==lab for i in p),
                        correct=sum(rows[i]['label']==lab and v[0]==lab for i,v in p.items()))
                        for lab in LABELS})
    return dict(primary=score(a), second=score(b), consensus=score(same),
                selective=score(selective), paired=len(a.keys() & b.keys()),
                agree=len(same), development_only=True,
                reported_models={
                    s['spec']['provider']: sorted({r['reported_model'] for r in s['batches'].values()})
                    for s in (primary, second)})
