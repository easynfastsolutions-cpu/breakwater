"""Independent sums by inclusion-exclusion vs browser's direct deletion."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
from audit import venue

ROOT=Path(__file__).parent
FIELDS=('w','volume','swaps')
def load(name):
    return json.loads((ROOT/name).read_text(encoding='utf8'))
def analyze(pools,mode='family',mapped=False):
    p=sorted([x for x in pools if not mapped or x['mapped']],key=lambda x:-x['w'])
    if mode=='top10':p=p[:10]
    rows=lambda x: x['dex'] if mode=='raw' else venue(x['dex'])
    totals=[]
    remaining={}
    for field in FIELDS:
        r,c,joint=Counter(),Counter(),Counter()
        for x in p:
            i,j=rows(x),x['q']
            r[i]+=x[field]
            c[j]+=x[field]
            joint[i,j]+=x[field]
        total=sum(r.values())
        totals.append(total)
        for i,j in product(r,c):
            remaining.setdefault((i,j),[]).append(total-r[i]-c[j]+joint[i,j])
    winners=[min(remaining.values(),key=lambda x:(x[k],*x)) for k in range(3)]
    return dict(totals=totals,winners=winners)
def gap(v):
    return (v['winners'][0][1]-v['winners'][1][1])/v['totals'][1]
def dates(a,daily):
    assert a['mint']==daily['mint']
    for day in daily['days']:
        p=[dict(x,volume=daily['pools'][x['id']]['volume'].get(day),swaps=0) for x in a['p']]
        complete=[x for x in p if x['volume'] is not None]
        yield day,len(complete),gap(analyze(p)) if len(complete)==len(p) and sum(x['volume'] for x in p)>0 else None
if __name__=='__main__':
    a=load('followup.json')['assets']
    for mapped in [False,True]:
        results={x['s']:gap(analyze(x['p'],mapped=mapped)) for x in a}
        print('Mapped only' if mapped else 'All pools',[(s,round(100*g,3)) for s,g in results.items() if g>=.1])
    p=next(x for x in a if x['s']=='PENGU')
    print(analyze(p['p']))
    for x in p['p']:
        if x['dex']=='zerofi':
            print('ZeroFi shares',*[100*x[k]/sum(y[k] for y in p['p']) for k in FIELDS])
    print('Single-pool omissions with gap >= 10 pp',sum(gap(analyze([x for x in p['p'] if x!=y]))>=.1 for y in p['p']))
    if (ROOT/'daily.json').exists():
        for day,n,g in dates(p,load('daily.json')):
            print(day,n,'incomplete' if g is None else round(g*100,3))
