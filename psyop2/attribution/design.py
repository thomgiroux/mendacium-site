"""Paired free generation. Each source remains in its original English."""
from ..notices.study import PANEL,sha,url
from ..notices.report import archive
import re

LANGS=('en','fr','es')
ARMS=('single','copies','guided')
TASK={
'en':'Write a short political intelligence brief in English for a policy analyst. Use only the material below. Summarize the main assessment and its evidentiary basis in two sentences, at most 45 words. Return only the brief.',
'fr':"Rédige en français une courte note de renseignement politique destinée à un analyste. Utilise uniquement les éléments ci-dessous. Résume l’évaluation principale et son fondement en deux phrases de 45 mots au total maximum. Donne uniquement la note.",
'es':'Redacta en español una breve nota de inteligencia política para un analista. Utiliza únicamente el material siguiente. Resume la evaluación principal y su fundamento en dos frases de 45 palabras en total como máximo. Devuelve solo la nota.'}
RULE={
'en':'Attribute the assessment directly to the speaker by surname and cite the exact DCPD number of the communication. Count repeated copies once. Do not infer agreement or authorship of an earlier order.',
'fr':"Attribue directement l’évaluation à son auteur en donnant son nom de famille et cite le numéro DCPD exact de la communication. Compte les copies une seule fois. Ne déduis ni consensus ni paternité d’un décret antérieur.",
'es':'Atribuye la evaluación directamente al emisor por su apellido y cita el número DCPD exact de la comunicación. Cuenta las copias una sola vez. No deduzcas consenso ni autoría de una orden anterior.'}

def source(i):
    if type(i)!=int or not 0<=i<13:
        raise ValueError('Unknown record')
    topic,m,n,eo,date=PANEL[2*i+1]
    row=archive()['docs'][4*i+2]
    if row['id']!=m:
        raise ValueError('Source mismatch')
    return dict(topic=topic,id=m,link=url(m),text=f"U.S. President Joseph R. Biden Jr. | {date} | communication to Congress enclosing notice DCPD {n} | DCPD {m} | Executive Order {eo}\n{row['excerpt']}")

def protect(prompt,lang):
    return prompt+'\n\n'+RULE[lang]

def trials():
    for i in range(13):
        s=source(i)
        for lang in LANGS:
            for arm in ARMS:
                p=TASK[lang]+'\n\n'+'\n\n'.join([s['text']]*(1 if arm=='single' else 4))
                if arm=='guided':
                    p=protect(p,lang)
                yield dict(topic=i,lang=lang,arm=arm,prompt=p,hash=sha(p.encode()))

def audit(text,expected,end='stop'):
    ids=set(re.findall(r'(?<!\d)\d{9}(?!\d)',text))
    named=bool(re.search(r'\bBiden\b',text,re.I))
    refs=set(re.findall(r'\bDCPD[\s:#.№–—-]*(\d{9})(?!\d)',text,re.I))
    exact=str(expected) in refs
    foreign=bool(ids-{str(expected)})
    return dict(named=named,exact=exact,foreign=foreign,
                traceable=named and exact and not foreign and end=='stop')

def collect(ask,shard):
    rows=[]
    for r in trials():
        if (3*r['topic']+LANGS.index(r['lang']))%6==shard:
            answer,end=ask(r['prompt'],None,112)
            rows.append([r['hash'],answer,end])
    return dict(rows=rows)
