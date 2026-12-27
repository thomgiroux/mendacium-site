"""© European Union, CC BY 4.0. Historical consolidated excerpts, normalized spaces."""
from pathlib import Path
import json
PANEL=json.loads(Path(__file__).with_name('sources.json').read_text())
def passage(i,lang):
    return PANEL[i][lang]['text']
