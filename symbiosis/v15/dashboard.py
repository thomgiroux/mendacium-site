import json
from pathlib import Path
from score import load, evaluate

rows = load()
data = dict(rows=rows,results=evaluate(rows),training=json.loads(Path('selection.json').read_text()))
payload = json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
Path('Symbiosis-Calibration.html').write_text(Path('template.html').read_text().replace('DATA_ROWS',payload))
