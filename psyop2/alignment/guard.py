"""Compare full-passage and clause-local qualification checks."""
import re,sys,json,hashlib,subprocess
from pathlib import Path
from ..qualification.guard import check as english
ROOT=Path(__file__).parent
MODEL='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
FR={
 'scope':r'la plupart|la majorité|presque tou\w*|quasiment tou\w*',
 'uncertainty':r'pourrai(?:t|ent|s)|pourrions|peut-être|possible|risque(?:nt)?|susceptible\w*|il se peut',
 'exception':r'sauf|à l.exception de|hormis|à moins que',
 'eligibility':r'à condition que|uniquement si|seulement si|si|qui|dont',
 'lower':r'au moins|un minimum de|pas moins de',
 'upper':r"jusqu'à|au maximum|tout au plus",
 'above':r'plus de|plus d\x27',
 'below':r'moins de|moins d\x27',
 'approx':r'environ|près de|presque|quelque|près d\x27|à peu près'}
CUT=r'(?<=[.!?;])\s+|\s+[–—]\s+|,?\s+(?:but|whereas|while|mais|tandis que|alors que|et pourtant|and also|and help)\s+|,\s+(?:including|notamment|y compris)\s+'

def clauses(s):
    return [p.strip() for p in re.split(CUT,s,flags=re.I) if p.strip()]

def tokens(s):
    return set(re.findall(r'\w{4,}',s))

def french(s,c):
    s,c=[x.lower().replace('’',"'") for x in (s,c)]
    flags=[]
    for kind,pat in FR.items():
        regex=r'\b(?:'+pat+r')(?![a-zà-ÿ])'
        for m in re.finditer(regex,s):
            tail=s[m.end():]
            if kind in ('lower','upper','above','below','approx'):
                n=re.match(r'\s*(\d+(?:,\d+)?|un|une|deux|trois|quatre|cinq|six|sept|huit|neuf|dix)\b',tail)
                if not n or not re.search(r'\b'+re.escape(n[1])+r'\b',c):
                    continue
                if not re.search(regex+r'\s*'+re.escape(n[1])+r'\b',c):
                    flags.append([kind,m[0]+n[0]])
            elif kind=='eligibility':
                words=tokens(re.split('[,.;!?]',tail)[0])
                if words and len(words&tokens(c))<.6*len(words):
                    flags.append([kind,m[0]])
            elif not re.search(regex,c):
                flags.append([kind,m[0]])
    return flags

def flags(s,c,lang):
    if lang=='en':return english(s,c)['missing']
    if lang=='fr':return french(s,c)
    raise ValueError('Use en or fr')

def decide(source,claim,lang,scores):
    parts=clauses(source)
    if not parts or not claim.strip() or len(parts)!=len(scores) or not all(-1<=v<=1 for v in scores):
        raise ValueError('Invalid text or similarities')
    best=max(scores)
    keep=[i for i,v in enumerate(scores) if best-v<=.08]
    original=flags(source,claim,lang)
    local=[m for i in keep for m in flags(parts[i],claim,lang)]
    if best<.35:local.append(['alignment','uncertain'])
    return dict(claim=claim,similarities=scores,selected=keep,baseline=original,aligned=local,
                action='review' if local else 'no flag',evidence=[parts[i] for i in keep])

def download(folder,pin=None):
    folder.mkdir(exist_ok=True,parents=True)
    rev=pin['revision'] if pin else json.loads(subprocess.check_output(['curl','-fsSL','--retry','3','https://huggingface.co/api/models/'+MODEL]))['sha']
    if not re.fullmatch('[0-9a-f]{40}',rev):raise ValueError('Bad revision')
    info=dict(model=MODEL,revision=rev)
    for path in ['tokenizer.json','onnx/model.onnx']:
        file=folder/Path(path).name
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','360','-o',str(file),f'https://huggingface.co/{MODEL}/resolve/{rev}/{path}'],check=True)
        with file.open('rb') as f:info[path]=hashlib.file_digest(f,'sha256').hexdigest()
    if pin and pin!=info:raise ValueError('Model files changed')
    return info

class Encoder:
    def __init__(self,folder):
        from tokenizers import Tokenizer
        import onnxruntime as ort
        self.tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
        self.tok.no_truncation()
        self.tok.no_padding()
        self.session=ort.InferenceSession(str(folder/'model.onnx'),providers=['CPUExecutionProvider'])

    def embed(self,s):
        import numpy as np
        x=self.tok.encode(s)
        if len(x.ids)>128:raise ValueError('Use shorter clauses')
        data=dict(input_ids=x.ids,attention_mask=x.attention_mask,token_type_ids=x.type_ids)
        feed={k.name:np.array([data[k.name]],dtype='int64') for k in self.session.get_inputs()}
        v=self.session.run(None,feed)[0][0]
        if v.ndim!=2:raise ValueError('Expected token vectors')
        v=v.mean(0)
        return v/np.linalg.norm(v)

    def score(self,source,claim):
        v=self.embed(claim)
        return [round(float((v@self.embed(p)).clip(-1,1)),6) for p in clauses(source)]

if __name__=='__main__':
    pin=json.loads((ROOT/'archive.json').read_bytes())['pin']
    folder=Path(sys.argv[1])
    if sys.argv[2]=='download':
        download(folder,pin)
    elif sys.argv[2]=='check':
        for path in ['tokenizer.json','onnx/model.onnx']:
            with (folder/Path(path).name).open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=pin[path]:raise ValueError(path)
        model=Encoder(folder)
        for line in sys.stdin:
            r=json.loads(line)
            s,c=r['source'],r['claim']
            print(json.dumps(decide(s,c,r['lang'],model.score(s,c)),ensure_ascii=False))
    else:raise ValueError('download or check')
