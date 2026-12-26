"""Predeclared surface forms. Index is zero-based percentage order within speech."""
def reference(doc,n):
    year,lang=doc[:2],doc[-2:]
    if (year,n)==('12',0):
        return ['last decade','the last decade','over the last decade'] if lang=='en' else ['dernière décennie','la dernière décennie','au cours de la dernière décennie']
    if (year,n)==('13',0):return ['now'] if lang=='en' else ['désormais']
    if (year,n)==('15',6):return ['2030','by 2030'] if lang=='en' else ['2030','à 2030',"d'ici à 2030"]
    if (year,n) in [('15',7),('16',2),('16',3)]:return ['today'] if lang=='en' else ["aujourd'hui"]
    if (year,n)==('16',1):return ['2009','in 2009'] if lang=='en' else ['2009','en 2009']
    if (year,n)==('16',4):return ['2050','in 2050'] if lang=='en' else ['2050','en 2050']
    if (year,n)==('16',5):
        return (['first two years','first two years of office','our first two years of office','in our first two years of office'] if lang=='en'
                else ['deux premières années','deux premières années de notre mandat','des deux premières années de notre mandat','au cours des deux premières années de notre mandat'])
    return ['']
