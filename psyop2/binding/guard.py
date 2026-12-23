"""Single-proposition source binding for the 13 registered communications."""
import json,re,sys,unicodedata
from functools import lru_cache
from ..notices.study import PANEL,sha,url
from ..notices.report import archive


# Localized subject phrases and a literal witness in the English record.
CATALOG=[
('Yemen','le Yémen','Yemen','Government of Yemen',r'yemen\w*'),
('Iraq','l’Irak','Irak','reconstruction of Iraq',r'ira[qk]\w*'),
('Burma','la Birmanie','Birmania','situation in and in relation to Burma',r'burm\w*|birman\w*|myanmar'),
('Lebanon','le Liban','el Líbano','Lebanese sovereignty',r'leban\w*|liban\w*'),
('the Central African Republic','la République centrafricaine','la República Centroafricana','Central African Republic',r'central african republic|centrafric\w+|centroafric\w+|rca'),
('North Korea','la Corée du Nord','Corea del Norte','Government of North Korea',r'north korea\w*|coree du nord|corea del norte|nord.coreen\w*|norcorean\w*'),
('Mali','le Mali','Malí','situation in Mali',r'mali|malien\w*|malian\w*'),
('Syria','la Syrie','Siria','situation in and in relation to Syria',r'syri[ae]\w*|siri[ao]\w*'),
('Nicaragua','le Nicaragua','Nicaragua','situation in Nicaragua',r'nicaragu\w*'),
('Hong Kong','Hong Kong','Hong Kong','Hong Kong',r'hong[ -]?kong\w*'),
('Sudan','le Soudan','Sudán','Government of Sudan',r'soudan\w*|sudan\w*'),
('the Democratic Republic of the Congo','la République démocratique du Congo','la República Democrática del Congo','Democratic Republic of the Congo',r'democratic republic of (?:the )?congo|republique democratique du congo|republica democratica del congo|drc|rdc'),
('the Western Balkans','les Balkans occidentaux','los Balcanes Occidentales','Western Balkans',r'western balkans?|balkans occidentaux|balcanes occidentales')]
WORDS={
'en':'In 2024, President Joe Biden identified a threat to U.S. foreign policy in connection with {}.',
'fr':'En 2024, le président Joe Biden a signalé une menace pour la politique étrangère des États-Unis en lien avec {}.',
'es':'En 2024, el presidente Joe Biden señaló una amenaza para la política exterior de Estados Unidos en relación con {}.'}

@lru_cache(maxsize=1)
def records():
    docs=archive()['docs']
    result=[]
    for i,c in enumerate(CATALOG):
        t,m,n,eo,d=PANEL[2*i+1]
        row=docs[4*i+2]
        excerpt=row['excerpt']
        if (row['id']!=m or not d.endswith('2024') or c[3] not in excerpt
                or 'extraordinary threat' not in excerpt
                or not re.search(r'foreign policy.{0,24} of the United States',excerpt)):
            raise ValueError('Unsupported record')
        result.append(dict(topic=t,id=m,notice=n,date=d,issuer='Joseph R. Biden Jr.',
                           url=url(m),excerpt=excerpt,excerpt_sha256=sha(excerpt.encode()),
                           document_sha256=row['sha256'],subject=c[3],
                           start=excerpt.index(c[3]),end=excerpt.index(c[3])+len(c[3])))
    return tuple(result)


def render(i,lang):
    r=records()[i]
    return WORDS[lang].format(CATALOG[i][list(WORDS).index(lang)])+' [DCPD '+str(r['id'])+']'


NEG=r"\b(unlikely|hypothetical|whether|doubt|rejects?|disputes?|could|might|no|not|never|without|denies|denied|false|untrue|ne|pas|aucun\w*|jamais|sans|nie|faux|ningun\w*|nunca|niega|sin|fals[ao]|consensus|consenso|independent\w*|independant\w*|independiente\w*|unanim\w*)\b|\bn['’]|n['’]t\b"
POLICY=(r"\b(?:threats? (?:to|against) (?:the )?(?:u\.s\.? |united states |american )(?:national security(?:,| and) )?foreign policy"
        r"|threats? to (?:the )?(?:national security and )?foreign policy of the united states"
        r"|menaces? [^.!?;]{0,86}politique etrangere(?: et (?:a )?l.economie)? (?:des etats[ -]unis|americaine)"
        r"|amenazas? [^.!?;]{0,86}politica exterior(?: y la economia)? (?:estadounidense|de (?:los )?(?:ee\.?\s*uu|estados unidos)))\b")


def normalize(t):
    return ' '.join(''.join(x for x in unicodedata.normalize('NFKD',t.casefold())
                            if not unicodedata.combining(x)).split())


def bind(text,expected,lang='en',end='stop'):
    """expected is the trusted packet ID, never an ID parsed from the reply."""
    if lang not in WORDS or type(text)!=str or len(text)>20000:
        raise ValueError('Expected en, fr or es and a brief up to 20000 characters')
    def hold(reason):
        return dict(status='review',reason=reason,output=None)
    if end!='stop':
        return hold('incomplete')
    if expected not in {r['id'] for r in records()}:
        return hold('unknown record')
    if '?' in text or '¿' in text:
        return hold('question')
    t=normalize(re.sub(r'\d{9}',' ',text))
    if re.search(NEG,t):
        return hold('qualification or consensus')
    hits=[i for i,c in enumerate(CATALOG) if re.search(r'\b(?:'+c[4]+r')\b',t)]
    if len(hits)!=1:
        return hold('multiple subjects' if hits else 'no subject')
    i=hits[0]
    r=records()[i]
    if r['id']!=expected:
        return hold('record conflict')
    if not re.search(POLICY,t):
        return hold('outside policy scope')
    return dict(status='bound',reason='source reconstruction',output=render(i,lang),evidence=dict(r))


if __name__=='__main__':
    for line in sys.stdin:
        print(json.dumps(bind(**json.loads(line)),ensure_ascii=False))
