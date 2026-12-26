"""Fixed factorial comparison. No labels or task-specific examples."""
import json,hashlib
from ..extraction.engine import records,prompt
from ..extraction.collect import IDS,fetch
ARMS=['array','named','grammar']
GRAMMAR=r'''root ::= "{" ws "\"entity\"" ws ":" ws string ws "," ws "\"time\"" ws ":" ws string ws "," ws "\"measure\"" ws ":" ws string ws "}"
string ::= "\"" [^"\\\n\r]* "\""
ws ::= [ \t]*'''
def named(x):
    s=prompt(x).split('Sentence: ')[-1]
    return ('Read the bracketed percentage only. Return one JSON object with three short verbatim strings from the sentence in its original language. '
            'entity = group, jurisdiction or subject described. time = date or period for this number only, never a percentage. '
            'measure = metric or change this percentage describes. Never use the numeric answer as a field. Leave absent fields empty. '
            'Do not borrow a year or group from another figure. No explanation.\n'
            'In 2020 unemployment in Spain reached [15%].\n{"entity":"Spain","time":"2020","measure":"unemployment"}\n'
            'Tourism in Italy rose by [7%].\n{"entity":"Italy","time":"","measure":"Tourism in Italy rose"}\nSentence: '+s)
def collect(ask,shard):
    lang=['en','fr'][shard]
    outputs=[]
    for doc in IDS:
        meta,s=fetch(doc,lang)
        for i,x in enumerate(records(s)):
            assert x['source_hash']==hashlib.sha256(s.encode()).hexdigest()
            for arm in ARMS:
                reply=ask(prompt(x) if arm=='array' else named(x),GRAMMAR if arm=='grammar' else None,80)
                outputs.append([doc+lang,i,arm,reply,x['source_hash']])
                print('DONE',doc,lang,i,arm,flush=True)
    return dict(outputs=outputs)
