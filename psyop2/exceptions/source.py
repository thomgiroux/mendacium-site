"""Read official historical consolidated exports. No unofficial mirrors."""
import hashlib,re,subprocess,json
from html.parser import HTMLParser
DOCS={'privacy':'02016R0679-20160504','consumer':'02011L0083-20220528'}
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
            for m in re.finditer(r'\b(?:unless|sauf|à moins|excepté|hormis|à défaut|à condition que|à l.exception)\b',s,re.I):
                left=s.rfind('. ',0,m.start())+2
                right=s.find('. ',m.end())+1
                print('CASE',json.dumps([key,lang,left,s[left:right][:900]],ensure_ascii=False))
