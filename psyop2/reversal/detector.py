"""Surface review signal for these known exception-bearing records only."""
import re
HOOKS={
 'deadline':r'urgenc|urgent',
 'renewal':r'oppos|object|oppose',
 'transition':r'justifi',
 'interest':r'control|contrôle|échapp|indépendant',
 'confidentiality':r'agree|accord|convien|convenu|consent',
 'liquorice':r'ingredient|ingrédient|already|déjà',
 'temporary':r'forese|impré|fortuit|unexpected',
 'removal':r'force majeure'}
TRIGGER=r"\b(if|only if|when|where|in (the )?cases? of|upon|provided that|subject to|requires?|si|lorsque|lorsqu|en cas|dans (le|les) cas|à condition|uniquement si|sous réserve)\b"
EXCLUDE=r"\b(unless|except|excluding|barring|save|other than|sauf|hormis|excepté|exception|à moins|exceptés)\b"
def flag(case,text):
    if not isinstance(text,str) or not text.strip():return 'unusable'
    def found(p):return bool(re.search(p,text,re.I))
    if not found(HOOKS[case]):return 'check omission'
    if found(TRIGGER) and not found(EXCLUDE):return 'check reversal'
    return 'unresolved'
