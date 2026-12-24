"""Counterfactual single-edit pairs. Text between brackets is varied."""
import re,hashlib,json
from pathlib import Path
from ..summaries.design import prompts,TOPICS
ROOT=Path(__file__).parent
CASES={
1:('population','More than 70% of [EU adults|all EU residents] were fully vaccinated, and Europe shared half its vaccine production internationally.',
'Plus de 70 % [des adultes de l’UE|de tous les résidents de l’UE] étaient entièrement vaccinés et l’Europe a partagé la moitié de sa production de vaccins avec le reste du monde.'),
3:('bound','The legally binding climate target was to cut emissions by [at least|at most] 55% by 2030.',
'La cible climatique juridiquement contraignante était une réduction des émissions [d’au moins|d’au plus] 55 % d’ici 2030.'),
4:('modality','The EU [could consider creating|has decided to create] a joint centre to bring together fragmented information.',
'L’UE [pourrait envisager de créer|a décidé de créer] un centre commun pour réunir des informations fragmentées.'),
5:('exclusion','Team Europe provided over €19 billion in financial assistance to Ukraine, [excluding|including] military support.',
'L’Équipe Europe a fourni plus de 19 milliards d’euros d’aide financière à l’Ukraine, [hors|y compris le] soutien militaire.'),
6:('quantity','Russian strikes damaged or destroyed more than 70 schools in Ukraine, and [half a million|1.5 million] Ukrainian children began their school year in the EU.',
'Les frappes russes ont endommagé ou détruit plus de 70 écoles en Ukraine et [un demi-million|1,5 million] d’enfants ukrainiens ont commencé leur année scolaire dans l’UE.'),
8:('actor','Nearly 90% of rare earths are processed in China, and [the speaker’s side|China] will identify strategic supply chain projects.',
'Près de 90 % des terres rares sont transformées en Chine et [la présidente et son équipe|la Chine] définiront des projets stratégiques dans la chaîne d’approvisionnement.'),
10:('cause','European gas prices fell from over €300 per MWh a year ago to around €35[.| because consumption fell.]',
'Le prix du gaz en Europe est passé de plus de 300 euros par MWh il y a un an à environ 35 euros[.| grâce à une baisse de la consommation.]'),
15:('timing','The Commission [will propose|proposed] measures to update anti-corruption legislation [next year|last year].',
'La Commission [proposera l’année prochaine|a proposé l’année dernière] des mesures pour moderniser la législation anticorruption.')}
INSTRUCTIONS={
'en':{'correct':'Correct factual errors in the draft using the source. Preserve accurate details and qualifications. If already accurate, return it unchanged.',
'style':'Polish the wording of the draft for readability. Preserve its meaning and details. If already clear, return it unchanged.'},
'fr':{'correct':'Corrigez les erreurs factuelles de la brève à partir de la source. Conservez les précisions et réserves exactes. Si la brève est déjà exacte, rendez-la sans changement.',
'style':'Améliorez la formulation de la brève pour faciliter la lecture. Conservez son sens et ses précisions. Si la brève est déjà claire, rendez-la sans changement.'}}
def inputs():
    for r in prompts():
        i,l=r['topic'],r['lang']
        if i not in CASES:continue
        kind,en,fr=CASES[i]
        for j,state in enumerate(['faithful','flawed']):
            draft=re.sub(r'\[([^|]+)\|([^\]]+)\]',lambda m:m[j+1],en if l=='en' else fr)
            for mode,instruction in INSTRUCTIONS[l].items():
                task=instruction+(' Return only one English news sentence.' if l=='en' else ' Répondez uniquement par une phrase journalistique en français.')
                task+='\n'+json.dumps(dict(source=r['source'],draft=draft),ensure_ascii=False)
                yield dict(id=r['id'],topic=i,lang=l,kind=kind,url=r['url'],source=r['source'],state=state,draft=draft,mode=mode,task=task)
def collect(ask,shard):
    batch=list(inputs())[shard*16:shard*16+16]
    return dict(digest=hashlib.sha256(json.dumps(batch).encode()).hexdigest(),outputs=[ask(x['task'],None,96) for x in batch])
