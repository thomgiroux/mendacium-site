from score import *
rows=build()
page=Path('template.html').read_text().replace('RAW_DATA',json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c'))
Path('Mendacium-Symbiosis-v0.2.html').write_text(page)
