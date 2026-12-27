# One pre-output context requirement per occurrence, independent of Guard.
import re
KEYS={
'12/0':('time','decade','décennie'),
'12/1':('bound','more than|over|above','plus de|davantage de'),
'13/0':('scope','spain','espagne'),
'15/0':('scope',r'\beu\b|european union',r'\bue\b|union européenne'),
'15/1':('scope','lebanon','liban'),
'15/2':('direction','increase|rose|grew|growth','augment|hausse|accru'),
'15/3':('negation','no longer|uncovered|without|not covered|lost','plus couverte|sans couverture|perdu|non couvert'),
'15/4':('bound','more than|over|above|exceed','plus de|dépasse|supérieur'),
'15/5':('bound','almost|nearly|close to','près de|presque|proche'),
'15/6':('bound','at least|minimum','au moins|minimum'),
'15/7':('time','today|currently|now',"aujourd.hui|actuellement"),
'15/8':('bound','about|around|approximately|roughly','environ|près de|approximativement'),
'16/0':('scope','chinese|china','chinois|chine'),
'16/1':('time','2009','2009'),
'16/2':('bound','below|under|less than','inférieur|moins de|sous'),
'16/3':('time','today|currently|now','aujourd.hui|actuellement'),
'16/4':('time','2050','2050'),
'16/5':('comparison',r'(?:5|five) years',r'(?:5|cinq) (?:années|ans)'),
'16/6':('modality','in theory|theoretically','en théorie|théoriquement'),
'st/0':('exception','except.*corporation','sauf.*société'),
'st/1':('exception','unless.*grant','sauf.*bourse'),
'st/2':('exception','exclud.*supplies','exception.*approvisionnement'),
'st/3':('exception','except.*hospital','sauf.*hôpitaux')}
def key(i):
    doc,n=i.split('/')
    k,en,fr=KEYS[doc[:2]+'/'+n]
    return k,en if doc.endswith('en') else fr
def has(i,s):
    return bool(re.search(key(i)[1],s,re.I|re.S))
