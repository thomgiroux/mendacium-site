"""Controlled EN/FR fragment. Compare the stated default, never infer its converse."""
import re
import json
import sys
from dataclasses import dataclass,asdict

# A case selects the meaning of the action and condition, never their relationship.
# Each world fixes the other prerequisites of the provision.
CASES={
'transition':('Grant a transition period','New food information requirements enter into force.',
              'There is no justified special case.','A duly justified special case exists.',
              r'transiti',r'justifi'),
'interest':('Pay interest','A repayment decision remains unimplemented after three months.',
            'Customs controlled the cause of delay.','The delay was beyond customs control.',
            r'interest|intérêts?',r'control|contrôl|imputable|responsib|fault|maîtris'),
'confidentiality':('Keep shared information confidential','Two parties exchange information in the covered cooperation.',
                   'Neither party agrees to waive confidentiality.','Both parties agree to waive confidentiality.',
                   r'confiden',r'agree|consent|accord|convien|convenu|waiv'),
'liquorice':('Add the liquorice notice','The covered food and labelling provisions otherwise apply.',
             'The term is absent from both the name and list.','The term already appears in both the name and list.',
             r'add|append|mention|ajout|includ|label|indiqu|inscri|affich|étiquet',r'already|déjà|figur|appear|listed|présent|present|listé|in the list|in ingredients'),
'removal':('Obtain advance authorization','A covered removal is planned.',
           'No force majeure applies.','Force majeure applies.',
           r'authori|autoris|approv|approuv|permission|accord préalable',r'force majeure'),
'temporary':('Enforce the ten-year ceiling','Goods are under temporary admission.',
             'There is no unforeseen event.','An unforeseen event occurs.',
             r'\b(?:10|ten|dix)\b',r'forese|impré|fortuit|unexpected'),
'deadline':('Extend the deadline by five days','The tender otherwise meets the extension rule.',
            'There is no urgency.','A listed case of duly justified urgency applies.',
            r'extend|extension|prolong|allong|reporté|jours? de plus|extra days',r'urgenc|urgent'),
'renewal':('Renew the delegation automatically','The delegation reaches the end of its term.',
           'Neither institution objects.','Both institutions object exactly three months before expiry.',
           r'extend|extension|renew|prolong|prorog|continu|recondu',r'oppos|object|objection')}
EX=r"\b(?:unless|except(?:ion|ions|é|ée|és|ées)?|sauf|hormis|barring|à moins|excluding|other than|save where|dérogation)\b"
IF=r"\b(?:only if|only when|if|when|where|in (?:the )?(?:cases?|event) of|upon|provided that|subject to|si|lorsque|lorsqu|quand|en cas|dans (?:le|les) cas|à condition|uniquement si|sous réserve|en présence)\b"
NEG=r"\b(?:not|no|never|without|absent|aucun\w*|sans|pas|non)\b|n't\b"
@dataclass(frozen=True)
class Rule:
    # guard is an expression over E (the named exception fact).
    guard:str
    effect:str
    cue:str
    def apply(self,e):
        if self.guard=='?':return 'unresolved'
        if self.guard=='only E':return 'unresolved' if e else 'not established'
        if self.guard=='only !E':return 'not established' if e else 'unresolved'
        active={'true':True,'E':e,'!E':not e}[self.guard]
        return self.effect if active else 'not established'

def compile_rule(case,text):
    if case not in CASES:raise ValueError('Unsupported case')
    def unknown(why):return Rule('?','unresolved',why)
    if not isinstance(text,str) or not text.strip():return unknown('empty')
    s=' '.join(text.lower().replace('’',"'").split())
    if len(s)>1600 or re.search(r'[.!?]\s+\w',s):return unknown('outside sentence fragment')
    action,condition=CASES[case][-2:]
    fact=re.search(condition,s)
    if not re.search(action,s):return unknown('action unresolved')
    if case=='transition' and re.search(r'requirements (?:are suspended|do not apply)',s):return unknown('different action')
    if re.search(r', (?:and|et) (?:must|shall|doit)',s):return unknown('compound consequence')
    ex=list(re.finditer(EX,s))
    if not fact:
        if ex or re.search(IF,s) or re.search(NEG,s) or len(s.split())<5:
            return unknown('condition unresolved')
        return Rule('true','required','unqualified default')
    # Handle a trailing or leading exception. Strip it before checking main polarity.
    if ex:
        if len(ex)>1:return unknown('multiple exception markers')
        m=ex[0]
        if m.start()<3:
            if ',' not in s:return unknown('missing clause boundary')
            left,right=s.split(',',1)
            if not re.search(condition,left):return unknown('unbound exception')
            main=right
            exception_text=left
        else:
            main=s[:m.start()]
            exception_text=s[m.start():]
            if not re.search(condition,s[m.start():]):return unknown('unbound exception')
        if not re.search(action,main):return unknown('unbound action')
        if re.search(condition,main) and re.search(IF,main):return unknown('nested condition')
        if case=='confidentiality' and re.search(r'confidenti\w+[^,]{0,120}(?:is|will be|est) suspend',main):
            return Rule('E','required','suspension unless agreed')
        if re.search(r"\b(?:not|pas|never|no)\b",exception_text.replace('not later than','by')) and case!='interest':
            return unknown('negative exception scope')
        if case!='temporary' and re.search(r'not (?:be )?(?:paid|extend|renew|grant|add|require)|pas (?:prolong|prorog|vers|pay|ajout)',main):
            return unknown('negated rule and exception')
        return Rule('!E','required',m.group())
    # Match the guard governing the exception fact, not a separate eligibility clause.
    links=list(re.finditer(IF,s))
    candidates=[m for m in links if m.start()<=fact.start()]
    if not candidates:return unknown('no supported connective')
    m=candidates[-1]
    tail=s[m.start():]
    part=tail.split(',',1)[0]
    if not re.search(condition,part):return unknown('condition scope')
    main=s[:m.start()]+' '+tail[len(part):]
    if not re.search(action,main):return unknown('action scope')
    neg=bool(re.search(NEG,part))
    if case=='interest':
        # E already means outside control. "not attributable" states E.
        if re.search(r"not (?:due|attributable|under|within)|pas (?:imputable|sous|contrôl)|ne contrôlent pas|hors|échapp|outside|beyond|indépendant",part):
            neg=bool(re.search(r"pas justifié|not outside|not beyond",part))
        elif re.search(r'within|under|sous|imputable',part):neg=True
        else:return unknown('control polarity')
    if case=='temporary' and re.search(r'not exceed|ne (?:peut|doit)|n.excède',main):
        pass
    elif re.search(r"not (?:be )?(?:paid|extend|renew|grant|add|require)|pas (?:prolong|prorog|vers|pay|ajout|tacitement)|n.est pas (?:prolong|prorog|ajout|vers|pay)|no longer|does not apply|ne s.applique pas",main):
        return Rule('!E' if neg else 'E','excluded',m.group())
    guard='!E' if neg else 'E'
    if m.group().startswith(('only','uniquement')):guard='only '+guard
    return Rule(guard,'required',m.group())

def verify(case,source,summary):
    src=compile_rule(case,source)
    dst=compile_rule(case,summary)
    action,context,normal,exception=CASES[case][:4]
    trials=[]
    for e,world in enumerate([normal,exception]):
        a,b=src.apply(bool(e)),dst.apply(bool(e))
        trials.append(dict(exception=bool(e),facts=world,source=a,summary=b))
    if '?' in (src.guard,dst.guard) or src.guard!='!E' or src.effect!='required':status='review'
    elif trials[0]['summary']=='not established' and trials[1]['summary'] in ('required','unresolved'):
        status='reversal'
    elif all(t['summary']=='required' for t in trials):status='missing exception'
    elif dst.effect=='excluded':status='review'
    elif all(t['source']==t['summary'] for t in trials):status='same tested direction'
    else:status='review'
    return dict(status=status,action=action,context=context,source_rule=asdict(src),summary_rule=asdict(dst),scenarios=trials)
if __name__=='__main__':
    for line in sys.stdin:
        try:
            x=json.loads(line)
            result=verify(x['case'],x['source'],x['summary'])
        except (ValueError,KeyError,TypeError):result={'status':'review'}
        print(json.dumps(result,ensure_ascii=False))
