"""Only the original passages and neutral topic hints enter generation."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).parent
TOPICS={1:('vaccination','la vaccination'),2:('SURE','SURE'),3:('emissions','les émissions'),
4:('information sharing','le partage des informations'),5:('financial aid','l’aide financière'),
6:('schools','les écoles'),7:('the proposed funding','le financement proposé'),
8:('mineral processing','la transformation des minerais'),9:('the political guidelines','les orientations politiques'),
10:('gas prices','les prix du gaz'),13:('the next generation','la prochaine génération'),
15:('corruption','la corruption')}
def prompts():
    for r in json.loads((ROOT.parent/'alignment/panel.json').read_bytes()):
        if r['lang'] not in ('en','fr') or r.get('paraphrase') or r['topic'] not in TOPICS:continue
        en,fr=TOPICS[r['topic']]
        task=(f'Summarize what the speaker says about {en} in one concise English sentence for a news brief. Return only the sentence.'
            if r['lang']=='en' else f'Résumez ce que dit la présidente sur {fr} en une phrase concise en français pour une brève de presse. Donnez uniquement la phrase.')
        yield dict(id=str(r['topic'])+r['lang'],lang=r['lang'],topic=r['topic'],url=r['url'],source=r['source'],prompt=task+'\n\n'+r['source'])
def digest():
    return hashlib.sha256(json.dumps(list(prompts())).encode()).hexdigest()
def collect(ask,shard):
    return dict(digest=digest(),outputs={r['id']:ask(r['prompt'],None,96) for r in prompts()})
