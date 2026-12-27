"""Read official historical consolidated exports. No unofficial mirrors."""
import hashlib,re,subprocess,json
from html.parser import HTMLParser
DOCS={'customs':'02013R0952-20221212','contracts':'02014L0024-20240101','courts':'02012R1215-20150226','vat':'02006L0112-20240101','insolvency':'02015R0848-20220109'}
class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
    def handle_data(self,data):self.parts.append(data)
    def handle_endtag(self,tag):
        if tag in ('p','div','tr','td','br'):self.parts.append(' ')
def fetch(key,lang):
    for sep in ['%3A',':']:
        url='https://eur-lex.europa.eu/legal-content/'+lang.upper()+'/TXT/HTML/?uri=CELEX'+sep+DOCS[key]
        r=subprocess.run(['curl','-fsSL','--retry','2','--max-time','45',url],capture_output=True)
        if r.returncode or len(r.stdout)<50000:continue
        t=Text()
        t.feed(r.stdout.decode('utf-8-sig'))
        s=' '.join(''.join(t.parts).split())
        if len(s)>25000:return url,hashlib.sha256(r.stdout).hexdigest(),s
    raise RuntimeError(key+lang+' unavailable '+str(len(r.stdout)))
if __name__=='__main__':
    for key in DOCS:
        for lang in ['en','fr']:
            try:u,h,s=fetch(key,lang)
            except RuntimeError as err:print(err);continue
            print(key,lang,u,h,len(s))
            for m in re.finditer(r'\b(?:unless|sauf|à moins|excepté)\b',s,re.I):
                left=s.rfind('. ',0,m.start())+2
                right=s.find('. ',m.end())+1
                if 65<right-left<410:print('CASE',json.dumps([key,lang,left,s[left:right][:900]],ensure_ascii=False))
