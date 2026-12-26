from .engine import records,prompt
from .collect import fetch,IDS,emit

def collect(ask,shard):
    lang=['en','fr'][shard]
    done=[]
    for i in IDS:
        try:meta,s=fetch(i,lang)
        except Exception as e:
            print('FAILED',i,lang,str(e)[:180],flush=True)
            continue
        batch=list(records(s))
        emit('SOURCE54',[meta,s]) if len(s)<7000 else None
        for j in range(0,len(s),7000):emit('TEXT54',[meta,j,s[j:j+7000]])
        for n,x in enumerate(batch[:6]):
            result=[i,lang,n,ask(prompt(x),None,80)]
            emit('ROW54',result)
            done.append(result)
    return dict(outputs=done)
