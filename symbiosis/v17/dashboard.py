import json
from pathlib import Path
from score import load

rows = load()
data = rows
payload = json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
Path('Symbiosis-Dialogue.html').write_text(Path('template.html').read_text().replace('DATA_ROWS',payload))
