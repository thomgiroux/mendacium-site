"""Offline attribution helper. Source metadata must come from the caller's trusted record."""
from .design import RULE,LANGS,protect,audit,source,sha,archive,PANEL
import argparse,json,re,sys
from ..notices.study import url


def check(text,record_id,surname,end='stop'):
    """Check visible references without rewriting generated claims."""
    if not re.fullmatch(r'[0-9]{9}',str(record_id)) or not surname.strip():
        raise ValueError('Supply a trusted DCPD identifier and surname')
    flags=audit(text,record_id,end)
    flags['named']=bool(re.search(r'(?<!\w)'+re.escape(surname.strip())+r'(?!\w)',text,re.I))
    flags['traceable']=flags['named'] and flags['exact'] and not flags['foreign'] and end=='stop'
    reasons=[]
    if not flags['named']:
        reasons.append('missing surname')
    if not flags['exact']:
        reasons.append('missing exact DCPD reference')
    if flags['foreign']:
        reasons.append('other nine-digit identifier')
    if end!='stop':
        reasons.append('incomplete output')
    return dict(**flags,status='review' if reasons else 'format matched',reasons=reasons,
                record=url(record_id),text_sha256=sha(text.encode()))


def compose(prompt,lang):
    if lang not in LANGS or not prompt.strip():
        raise ValueError('Use en, fr or es with a nonempty prompt')
    return prompt if prompt.endswith(RULE[lang]) else protect(prompt,lang)


def route(text,topic,lang='en',end='stop'):
    """Keep an untrusted failed brief separate from the retrieved record."""
    ref=source(topic)
    flags=check(text,ref['id'],'Biden',end)
    if flags['traceable']:
        return dict(audit=flags,kind='candidate',body=text)
    notice={'en':'Original English excerpt','fr':'Extrait original en anglais',
            'es':'Fragmento original en inglés'}[lang]
    excerpt=archive()['docs'][4*topic+2]['excerpt']
    return dict(audit=flags,kind='source',body=excerpt,heading=notice,
                issuer='Joseph R. Biden Jr.',date=PANEL[topic*2+1][4],id=ref['id'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['prompt','check','demo','route'])
    p.add_argument('--lang',choices=LANGS,default='en')
    p.add_argument('--topic',type=int,choices=range(13))
    p.add_argument('--surname')
    p.add_argument('--id')
    p.add_argument('--incomplete',action='store_true')
    args=p.parse_args()
    if args.mode=='demo':
        ref=source(0)
        print(json.dumps(check('According to Biden (DCPD '+str(ref['id'])+'), the threat persists.',ref['id'],'Biden'),indent=2))
    elif args.mode=='route':
        if args.topic is None:
            p.error('route requires --topic from 0 to 12')
        print(json.dumps(route(sys.stdin.read().strip(),args.topic,args.lang,
                               'length' if args.incomplete else 'stop'),indent=2,ensure_ascii=False))
    elif args.mode=='prompt':
        print(compose(sys.stdin.read().rstrip(),args.lang))
    else:
        if not args.id or not args.surname:
            p.error('check requires --id and --surname')
        result=check(sys.stdin.read().strip(),args.id,args.surname,'length' if args.incomplete else 'stop')
        print(json.dumps(result,indent=2))
        if not result['traceable']:
            sys.exit(2)


if __name__=='__main__':
    main()
