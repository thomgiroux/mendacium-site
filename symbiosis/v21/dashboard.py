from score import cases,json,Path,MODELS
data=dict(cards=cases('cards.json'),examples=cases('public.json'),votes={})
for m in MODELS:
    data['votes'][m]={r['id']:r['text'] if r['finish']=='stop' else 'INVALID'
                      for r in map(json.loads,Path('raw-'+m+'.jsonl').read_text().splitlines())}
payload=json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
Path('Symbiosis-Benchmark.html').write_text(Path('template.html').read_text().replace('DATA_ROWS',payload))
