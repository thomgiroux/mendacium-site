import json
from pathlib import Path
from .score import summary
def replay():
    return summary(json.loads(Path(__file__).with_name('ratings.json').read_text()))
if __name__=='__main__':print(json.dumps(replay(),indent=2))
