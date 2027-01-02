from score import report, Path, json, MODELS
from design import plan

data = {r['id']:r for r in json.loads(Path('public.json').read_text())}
for row, mode, seed in plan('', 'public.json'):
    data[row['id']][row['form']] = row['messages'][-1]['content']
for model in MODELS:
    for line in Path(model+'.jsonl').read_text().splitlines():
        r = json.loads(line)
        data[r['id']].setdefault(model,{}).setdefault(r['form'],[]).append(
            r['text'] if r['finish']=='stop' else 'INVALID')
payload = json.dumps([report(),list(data.values())]).replace('<',r'\u003c')
Path('Symbiosis-Stability.html').write_text(Path('template.html').read_text().replace('DATA_HERE',payload))
