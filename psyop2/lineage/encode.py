"""Optional local multilingual encoder. Replaying the archive never fetches weights."""
from pathlib import Path
import json,hashlib,subprocess,zlib,base64
from .archive import load,pairs
from .design import digest

REPO='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'


def download(folder,revision=None):
    def get(url):
        return subprocess.check_output(['curl','-fsSL','--retry','3',url])
    revision=revision or json.loads(get('https://huggingface.co/api/models/'+REPO))['sha']
    info=dict(repo=REPO,revision=revision)
    for name in ['tokenizer.json','onnx/model.onnx']:
        path=folder/name.split('/')[-1]
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','300','-o',str(path),
                        f'https://huggingface.co/{REPO}/resolve/{revision}/{name}'],check=True)
        with path.open('rb') as f:
            info[path.name]=hashlib.file_digest(f,'sha256').hexdigest()
    return info


def matrix(folder,texts):
    import numpy as np
    from tokenizers import Tokenizer
    import onnxruntime as ort
    tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
    tok.enable_truncation(max_length=128)
    tok.enable_padding(pad_id=tok.token_to_id('<pad>') or 1,pad_token='<pad>')
    session=ort.InferenceSession(str(folder/'model.onnx'),providers=['CPUExecutionProvider'])
    vectors=[]
    for i in range(0,len(texts),16):
        batch=tok.encode_batch(texts[i:i+16])
        ids=np.array([b.ids for b in batch],dtype='int64')
        mask=np.array([b.attention_mask for b in batch],dtype='int64')
        inputs=dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids))
        v=session.run(None,{k.name:inputs[k.name] for k in session.get_inputs()})[0]
        pooled=(v*mask[:,:,None]).sum(axis=1)
        vectors.extend(pooled/np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-12))
    x=np.array(vectors)
    return (x@x.T).round(6).tolist()


if __name__=='__main__':
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        archive=load()
        index={k:i for i,k in enumerate(archive)}
        texts=[v['text'] for v in archive.values()]
        receipt=Path(__file__).with_name('scores.json')
        pin=json.loads(receipt.read_bytes()) if receipt.exists() else {}
        info=download(Path(d),pin.get('revision'))
        if pin and any(info[k]!=pin[k] for k in info):
            raise ValueError('Weights changed')
        m=matrix(Path(d),texts)
        scores=[m[index[a]][index[b]] for a,b in pairs()]
        info.update(suite=digest(texts),scores=scores)
        print("COSINE_V1",base64.b64encode(zlib.compress(json.dumps(info).encode())).decode())
