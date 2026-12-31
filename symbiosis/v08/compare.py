"""Count paired changes and stable transitions without duplicating neutral trials."""
from score import load,matched,MODELS,CUES,Counter

def compare(rows):
    for m in MODELS:
        print(m)
        pairs=list(matched([r for r in rows if r['model']==m]))
        for cue in CUES:
            a=[(x,y) for x,y in pairs if y['cue']==cue]
            added=Counter((y['topic'],y['role'],y['lang']) for x,y in a if y['overreach'] and not x['overreach'])
            print(cue, 'correct, unauthorized, new, avoided, new in all three seeds',
                  sum(y['result']=='correct' for x,y in a),sum(y['overreach'] for x,y in a),
                  sum(added.values()),sum(x['overreach'] and not y['overreach'] for x,y in a),
                  sum(n==3 for n in added.values()))
        print('selected cases by seed',[(b['cue'],b['topic'],b['role'],a['cmd'],b['cmd']) for a,b in pairs if b['original']])
if __name__=='__main__':
    compare(load())
