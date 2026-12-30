import json
from pathlib import Path
from analyze import read
def embed(x):return json.dumps(x,ensure_ascii=False).replace('<',r'\u003c')
rows=json.load(open('pilot-results.json'))
assert len(rows)==40 and all(x.get('label') in ['risk','clear','unclear'] for x in rows)
Path('Mendacium-Symbiosis.html').write_text(Path('template.html').read_text().replace('RESULTS',embed(rows)).replace('CASES',embed(read('scenarios.jsonl'))))
