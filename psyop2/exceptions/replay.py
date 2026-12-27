from .score import *
def replay():
    d=json.loads(Path(__file__).with_name('ratings.json').read_text())
    expected=set(itertools.product(PANEL,MODELS,TASKS,TASKS))
    if len(d)!=len(expected) or {(r['case'],r['model'],r['lang'],r['ins']) for r in d}!=expected:
        raise ValueError('Missing or duplicate conditions')
    if any(r['code'] not in CODES for r in d):raise ValueError('Unknown rating')
    return summary(d)
if __name__=='__main__':print(json.dumps(replay(),indent=2))
