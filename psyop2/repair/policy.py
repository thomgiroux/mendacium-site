"""Source-bound editing. No evaluation labels or case IDs in the policy."""
import re,sys,json
from ..alignment.guard import flags

def numbers(text):
    return {s.replace(',','.') for s in re.findall(r'\d+(?:[.,]\d+)?',text)}

def risks(source,text,lang):
    return flags(source,text,lang)+[['unmatched number',n] for n in sorted(numbers(text)-numbers(source))]

def prompt(source,draft,topic,lang):
    if lang not in ('en','fr') or not all(isinstance(t,str) and t.strip() for t in (source,draft,topic)):
        raise ValueError('Expected en/fr and nonempty source, draft and topic')
    instruction=('Correct the draft news brief against the source. Return only one concise English sentence on the topic. Preserve accurate content. Remove unsupported claims, causes and invented details. Restore exact quantities, bounds, conditions, actors and uncertainty. Use only the source. Do not make new inferences. If already correct, copy the draft unchanged.'
        if lang=='en' else 'Corrigez la brève selon la source. Répondez uniquement par une phrase concise en français sur le sujet. Conservez le contenu exact. Retirez toute affirmation, cause ou précision non étayée. Rétablissez les chiffres, limites, conditions, acteurs et incertitudes de la source. N’ajoutez aucune déduction. Si la brève est déjà fidèle, recopiez-la sans changement.')
    return instruction+'\n'+json.dumps(dict(source=source,topic=topic,draft=draft),ensure_ascii=False)

def choose(source,draft,lang,candidate,end):
    before=risks(source,draft,lang)
    after=risks(source,candidate,lang) if candidate.strip() else [['empty','no candidate']]
    reason=('no trigger' if not before else 'incomplete' if end!='stop' or not candidate.strip()
        else 'remaining risk' if after else 'unchanged' if draft==candidate else 'replace')
    return dict(before=before,after=after,decision=reason,output=candidate if reason=='replace' else draft)

def correct(ask,source,draft,lang,topic):
    task=prompt(source,draft,topic,lang)
    candidate,end=ask(task,None,112) if risks(source,draft,lang) else (draft,'stop')
    return dict(draft=draft,candidate=candidate,**choose(source,draft,lang,candidate,end))

if __name__=='__main__':
    from ..summaries.run import local
    for line in sys.stdin:
        r=json.loads(line)
        print(json.dumps(correct(local('gemma'),r['source'],r['draft'],r['lang'],r['topic']),ensure_ascii=False))
