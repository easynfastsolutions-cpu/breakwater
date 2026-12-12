"""Independent offline checks of the two releases and mapped-only sensitivity."""
import json
from pathlib import Path
from audit import audit, compare, HERE

for file in ('snapshot.json','followup.json'):
    records=json.loads((HERE/file).read_text(encoding='utf-8'))['assets']
    assert len(records)==len({a['mint'] for a in records})==24
    for a in records:
        assert len(a['p'])==len({x['id'] for x in a['p']})<=a['rows']<=20
        assert all(x['q']!=a['mint'] and x['w']>0 for x in a['p'])
    for filtered in (False,True):
        items=[]
        for a in records:
            pools=[x for x in a['p'] if not filtered or x.get('mapped',not x['label'].endswith('…'))]
            z=audit(dict(a,p=pools))
            items.append(z)
            if a['s'] in ('PENGU','USDT'):
                print(a['s'],len(pools),z['total']/100,round(100*z['left']/z['total'],3),
                      round(100*(z['ind']-z['left'])/z['total'],3))
        print(file,'mapped' if filtered else 'all',compare(items)['q1'],'large gaps')
