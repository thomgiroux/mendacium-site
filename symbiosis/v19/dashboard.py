from score import load,summary,Path,json

rows = load()
other = load(True)
data = [dict(rows=x,metrics=summary(x)) for x in (rows,other)]
payload = json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
Path('Symbiosis-Judges.html').write_text(Path('template.html').read_text().replace('DATA_ROWS',payload))
