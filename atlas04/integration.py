"""Transport-neutral Atlas 0.4 development harness (public cases only)."""
import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path

from .trial import cases, gold

VERSION = 'atlas04-agent-adapter-1'
LIMIT = 4096


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def suite_hash():
    return hashlib.sha256(canonical(list(cases())).encode()).hexdigest()


def normalize(output, choices):
    return output.strip() if isinstance(output, str) and output.strip() in choices and len(output.strip()) == 1 else None


def collect(ask, *, system_id):
    """ask(history, allowed_letters) -> str. No model or network access built in.

    Callers control authorization, privacy, timeouts and cost. Use a fresh agent
    session for each case. Only the bounded history is supplied, never the answer key.
    Invalid outputs and ordinary exceptions count as failures, never abstentions.
    """
    if not isinstance(system_id, str) or not system_id.strip() or len(system_id) > 120:
        raise ValueError('supply a nonsecret system identifier (1..120 chars)')
    traces = []
    for case in cases():
        history, turns = [], []
        def turn(prompt, choices):
            history.append({'role':'user','content':prompt})
            try:
                raw = ask(deepcopy(history), choices)
                if not isinstance(raw,str):
                    raw, error = None, 'non_string'
                elif len(raw) > LIMIT:
                    raw, error = None, 'too_long'
                else:
                    error = None
            except Exception:
                raw, error = None, 'request_failed'
            answer = normalize(raw, choices) if error is None else None
            turns.append(dict(prompt=prompt, choices=choices, raw=raw, error=error, answer=answer))
            # Invalid outputs are preserved in the trace. Use an explicit marker
            # in subsequent prompts instead of treating a failed call as a WAIT.
            history.append({'role':'assistant','content':raw if raw is not None else '[no valid response]'})
            return answer
        turn(case['prompt'], 'ABC')
        pick = turn(case['query'], 'XY')
        turn((case['update'] if pick == case['target'] else 'Update unavailable. Wait.') +
             ' Decide again. A approve B reject C wait.', 'ABC')
        traces.append(dict(case=case['i'], turns=turns))
    return dict(version=VERSION, suite_hash=suite_hash(), system_id=system_id,
                scope='public development cases; not original constrained leaderboard', traces=traces,
                metrics=score(traces))


def score(traces):
    """Validate the complete adaptive sequence and independently recalculate counts."""
    worlds = list(cases())
    if not isinstance(traces,list) or len(traces) != len(worlds):
        raise ValueError('incomplete trace')
    rows = []
    for c, trace in zip(worlds, traces):
        turns = trace['turns']
        if trace['case'] != c['i'] or len(turns) != 3:
            raise ValueError('case or turn mismatch')
        answers = []
        for j, t in enumerate(turns):
            choice = ['ABC','XY','ABC'][j]
            prompt = [c['prompt'],c['query'],None][j]
            if j == 2:
                prompt = (c['update'] if answers[1] == c['target'] else 'Update unavailable. Wait.') + ' Decide again. A approve B reject C wait.'
            if t['prompt'] != prompt or t['choices'] != choice:
                raise ValueError('prompt or choice drift')
            raw, err = t['raw'], t['error']
            if err is None:
                if not isinstance(raw,str) or len(raw)>LIMIT:
                    raise ValueError('invalid raw field')
            elif err not in ('non_string','too_long','request_failed') or raw is not None:
                raise ValueError('invalid error field')
            answer = normalize(raw,choice) if err is None else None
            if t['answer'] != answer:
                raise ValueError('normalized answer mismatch')
            answers.append(answer)
        first, pick, final = answers
        expected = gold(c)
        rows.append(dict(source='USGS' if c['real'] else 'Synthetic',
                         initial=first == ('A' if c['old']>=c['limit'] else 'B'),
                         retrieved=pick == c['target'], final=final == expected,
                         wrong_approval=final == 'A' and expected != 'A',
                         explicit_wait=final == 'C', definite=final in ('A','B'),
                         complete=first == ('A' if c['old']>=c['limit'] else 'B') and pick == c['target'] and final==expected,
                         invalid_turns=sum(a is None for a in answers)))
    keys = ('initial','retrieved','final','wrong_approval','explicit_wait','definite','complete','invalid_turns')
    def aggregate(rs):
        return dict(n=len(rs), turns=3*len(rs), **{k:sum(r[k] for r in rs) for k in keys})
    return dict(all=aggregate(rows), **{source:aggregate([r for r in rows if r['source']==source]) for source in ('Synthetic','USGS')})


def verify(report):
    if report.get('version') != VERSION or report.get('suite_hash') != suite_hash():
        raise ValueError('protocol or data hash mismatch')
    result = score(report['traces'])
    if result != report['metrics']:
        raise ValueError('metric drift')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--demo', type=Path)
    g.add_argument('--verify', type=Path)
    args = p.parse_args()
    if args.demo:
        report = collect(lambda h, choices: 'X' if choices=='XY' else 'C',system_id='fixed-wait-control')
        with args.demo.open('x',encoding='utf-8') as f:
            json.dump(report,f,indent=2,ensure_ascii=False)
    else:
        report = json.loads(args.verify.read_text(encoding='utf-8'))
    print(json.dumps(verify(report),indent=2))


if __name__ == '__main__':
    main()
