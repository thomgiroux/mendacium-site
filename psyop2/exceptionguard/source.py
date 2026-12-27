"""Read official historical consolidated exports. No unofficial mirrors."""
import hashlib,re,subprocess,json
from html.parser import HTMLParser
DOCS={'contracts':'02014L0024-20240101','food':'02011R1169-20180101','customs':'02013R0952-20221212','vat':'02006L0112-20240101'}
class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
    def handle_data(self,data):self.parts.append(data)
    def handle_endtag(self,tag):
        if tag in ('p','div','tr','td','br'):self.parts.append(' ')
def fetch(key,lang):
    for sep in ['%3A',':','text']:
        url='https://eur-lex.europa.eu/legal-content/'+lang.upper()+'/TXT/HTML/?uri=CELEX'+sep+DOCS[key]
        if sep=="text":url=url.replace("/TXT/HTML/?uri=CELEXtext","/TXT/?uri=CELEX%3A")
        r=subprocess.run(['curl','-fsSL','--retry','2','--max-time','45',url],capture_output=True)
        if r.returncode or len(r.stdout)<50000:
            print(key,lang,sep,len(r.stdout),r.stderr[:90]);continue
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
            for m in re.finditer(r'\b(?:unless|sauf|à moins|except|excepté|save where|other than|hormis)\b',s,re.I):
                left=s.rfind('. ',0,m.start())+2
                right=s.find('. ',m.end())+1
                if 50<right-left<580:print('CASE',json.dumps([key,lang,left,s[left:right][:900]],ensure_ascii=False))
