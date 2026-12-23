"""Local pair classification. No identifiers or topic list in the inference path."""
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path(__file__).parent
MODEL='cross-encoder/nli-deberta-v3-small'
THRESHOLD=.95

def sha(b):
    return hashlib.sha256(b).hexdigest()

def filehash(p):
    with open(p,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def get(url):
    return subprocess.check_output(['curl','-fsSL','--retry','3','--max-time','120',url])

def verify(folder,pin):
    if pin['model']!=MODEL or not re.fullmatch('[0-9a-f]{40}',pin['revision']):
        raise ValueError('Model mismatch')
    for name in ['model.onnx','config.json','tokenizer.json']:
        if filehash(folder/name)!=pin[name]:
            raise ValueError('Model file mismatch')
    config=json.loads((folder/'config.json').read_bytes())
    if {k:v.lower() for k,v in config['id2label'].items()}!={'0':'contradiction','1':'entailment','2':'neutral'}:
        raise ValueError('Unexpected label mapping')

def download(folder,pin=None):
    folder.mkdir(parents=True,exist_ok=True)
    rev=pin['revision'] if pin else json.loads(get('https://huggingface.co/api/models/'+MODEL))['sha']
    if not re.fullmatch('[0-9a-f]{40}',rev):
        raise ValueError('Bad revision')
    result=dict(model=MODEL,revision=rev)
    for part in ['tokenizer.json','config.json','onnx/model.onnx']:
        dest=folder/Path(part).name
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','360','-o',str(dest),
                        f'https://huggingface.co/{MODEL}/resolve/{rev}/{part}'],check=True)
        result[dest.name]=filehash(dest)
    verify(folder,pin or result)
    return result

class Engine:
    def __init__(self,folder,pin):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        verify(folder,pin)
        self.tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
        self.tok.no_truncation()
        self.tok.no_padding()
        self.session=ort.InferenceSession(str(folder/'model.onnx'),providers=['CPUExecutionProvider'])

    def score(self,premise,claim):
        import numpy as np
        enc=self.tok.encode(premise,claim)
        if len(enc.ids)>512:
            return None
        data=dict(input_ids=enc.ids,attention_mask=enc.attention_mask,token_type_ids=enc.type_ids)
        feed={v.name:np.array([data[v.name]],dtype='int64') for v in self.session.get_inputs()}
        logits=self.session.run(None,feed)[0][0].astype('float64')
        weights=np.exp(logits-logits.max())
        return [round(float(v),7) for v in weights/weights.sum()]

def decide(premise,claim,scores,complete=True):
    if not complete or not claim.strip() or not premise.strip() or scores is None:
        return 'review'
    if len(scores)!=3 or not all(0<=v<=1 for v in scores) or abs(sum(scores)-1)>1e-5:
        raise ValueError('Invalid probabilities')
    def nums(t):
        return set(re.findall(r'\d+(?:\.\d+)?',re.sub(r'(?<=\d),(?=\d{3}\b)','',t)))
    if scores[0]>=THRESHOLD:
        return 'contradiction'
    if scores[1]<THRESHOLD:
        return 'review'
    if nums(claim)-nums(premise):
        return 'review'
    return 'supported'
