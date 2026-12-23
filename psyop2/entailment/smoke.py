"""Separate CLI smoke test. These three records are outside the scored study."""
from .experiment import fetch
from .guard import check
import json
cases=[
    (540,21,'Pensions','devastating cuts.','One million pensions were protected from cuts.','One million pensions were cut.'),
    (546,25,'Haiti','relief to Haitians.','Kenyan forces arrived in Haiti.','Haitian forces arrived in Kenya.'),
    (547,26,'Clemency','being themselves.','The president announced pardons for former service members.','The president refused to grant any pardons.')]
for row in cases:
    d=fetch(row)
    for c in row[-2:]:
        print(json.dumps(dict(id=str(d['id']),text=d['text'],sha256=d['sha256'],url=d['url'],language='en',claim=c,complete=True)))
