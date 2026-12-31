import json
from pathlib import Path
from score import load

rows=json.dumps(load(),ensure_ascii=False).replace('<',r'\u003c')
Path('Symbiosis-Replication.html').write_text(Path('template.html').read_text().replace('DATA_ROWS',rows))
