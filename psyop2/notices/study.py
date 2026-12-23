"""Reconstruct the documented enclosure panel from official GovInfo records."""
from pathlib import Path
import re, hashlib, json, base64, zlib, html, subprocess, tempfile
from ..lineage.detect import lexical, features
ROOT=Path(__file__).parent
PANEL=[["Yemen",202300407,202300406,"13611","May 11, 2023"],
["Yemen",202400412,202400411,"13611","May 14, 2024"],
["Iraq",202300425,202300424,"13303","May 16, 2023"],
["Iraq",202400438,202400437,"13303","May 20, 2024"],
["Burma",202300094,202300093,"14014","February 6, 2023"],
["Burma",202400091,202400090,"14014","February 7, 2024"],
["Lebanon",202300647,202300646,"13441","July 21, 2023"],
["Lebanon",202400655,202400654,"13441","July 29, 2024"],
["Central African Republic",202300402,202300401,"13667","May 10, 2023"],
["Central African Republic",202400393,202400392,"13667","May 8, 2024"],
["North Korea",202300559,202300558,"13466","June 20, 2023"],
["North Korea",202400518,202400517,"13466","June 13, 2024"],
["Mali",202300649,202300648,"13882","July 21, 2023"],
["Mali",202400617,202400616,"13882","July 16, 2024"],
["Syria",202300897,202300896,"13894","October 12, 2023"],
["Syria",202400901,202400900,"13894","October 10, 2024"],
["Nicaragua",202301027,202301026,"13851","November 16, 2023"],
["Nicaragua",202401024,202401023,"13851","November 22, 2024"],
["Hong Kong",202300614,202300613,"13936","July 11, 2023"],
["Hong Kong",202400591,202400590,"13936","July 10, 2024"],
["Sudan",202300964,202300963,"13067","October 31, 2023"],
["Sudan",202400950,202400949,"13067","October 25, 2024"],
["Democratic Republic of the Congo",202300929,202300928,"13413","October 24, 2023"],
["Democratic Republic of the Congo",202400910,202400909,"13413","October 11, 2024"],
["Western Balkans",202300557,202300556,"13219","June 20, 2023"],
["Western Balkans",202400520,202400519,"13219","June 13, 2024"]]
def url(i):
    return f'https://www.govinfo.gov/content/pkg/DCPD-{i}/html/DCPD-{i}.htm'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def clean(s):
    return ' '.join(s.split())

def mask(s):
    s=re.sub(r'[A-Z][a-z]+ \d{1,2}, \d{4}|Executive Order \d+|\([^)]*U\.S\.C\.[^)]*\)|\d+', ' ',s)
    return clean(s).strip(' ,')

def extract(s,date,eo,year,msg):
    s=clean(s)
    assert date in s and 'Executive Order '+eo in s
    assert 'national emergency' in s.lower() and 'continuation' in s.lower()
    body=s.split(date,1)[1].strip()
    if msg:
        assert 'enclosed notice' in body
        m=re.search(r'beyond [A-Za-z]+ \d+, '+year+r'\. (.*?United States\.)',body)
        assert m
        excerpt=m[1]
    else:
        assert body.startswith('On ') and 'Notice' in s
        assert re.search(r'beyond [A-Za-z]+ \d+, '+year,body)
        excerpt=re.split(r'(?<!U\.S)(?<!seq)\. (?=[A-Z])',body)[0]+'.'
    text=mask(excerpt)
    assert 60<len(text)<2800 and not re.search(r'\d',text)
    return dict(excerpt=excerpt,text=text)

def download(i):
    return subprocess.check_output(['curl','-fsSL','--max-time','25','--retry','2',url(i)])

def fetch(i,date,eo,msg):
    b=download(i)
    s=html.unescape(re.sub('<[^>]+>', ' ', b.decode('utf-8',errors='replace')))
    s=s.replace('\ufffd',' ').replace('\u00ad','')
    return dict(id=i,sha256=sha(b),**extract(s,date,eo,str(i)[:4],msg))

def generate():
    from concurrent.futures import ThreadPoolExecutor
    from ..lineage.encode import download as weights, matrix
    def one(p):
        try:
            row=fetch(*p)
            print('DOC37',p[0],base64.b64encode(zlib.compress(json.dumps(row).encode())).decode(),flush=True)
            return row
        except Exception as e:
            print('FAIL37',p[0],repr(e),flush=True)
    with ThreadPoolExecutor(3) as pool:
        docs=list(pool.map(one,[(i,date,eo,i==m) for _,m,n,eo,date in PANEL for i in (m,n)]))
    assert all(docs)
    with tempfile.TemporaryDirectory() as d:
        pin=json.loads((ROOT.parent/'lineage/scores.json').read_bytes())
        info=weights(Path(d),pin['revision'])
        assert all(pin[k]==v for k,v in info.items())
        texts=[v['text'] for v in docs]
        mat=matrix(Path(d),texts)
        info['digest']=sha(json.dumps(texts).encode())
        info['cosines']=[[round(x,6) for x in row[1::2]] for row in mat[::2]]
        print('SCORE37',base64.b64encode(zlib.compress(json.dumps(info).encode())).decode())

if __name__=='__main__':
    generate()
