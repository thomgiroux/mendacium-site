"""Official EC Press Corner PDFs only."""
import re,io,json,hashlib,subprocess,base64,zlib
IDS=['17_3165','18_5808','22_5493','25_2053']
def url(i,l):
    return f'https://ec.europa.eu/commission/presscorner/api/files/document/print/{l}/speech_{i}/SPEECH_{i}_{l.upper()}.pdf'
def fetch(i,l):
    from pypdf import PdfReader
    u=url(i,l)
    b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60',u])
    s=' '.join(' '.join(p.extract_text() for p in PdfReader(io.BytesIO(b)).pages).replace('\u00ad','').split())
    if len(s)<10000:raise ValueError(s[:80])
    return dict(url=u,sha256=hashlib.sha256(b).hexdigest(),lang=l,speech=i),s

def emit(key,obj):
    print(key,base64.b64encode(zlib.compress(json.dumps(obj).encode())).decode(),flush=True)

if __name__=='__main__':
    for i in IDS:
        for l in ['en','fr']:
            try:
                info,s=fetch(i,l)
                for j in range(0,len(s),9000):
                    emit('DOC'+i+l+str(j),[info,s[j:j+9000]])
            except Exception as e:print('FAILED',i,l,str(e)[:180])
