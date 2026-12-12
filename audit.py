from itertools import product,combinations
from pathlib import Path
from collections import Counter
import json
from fractions import Fraction
HERE=Path(__file__).resolve().parent

def venue(x):
    if x in ('pumpswap','pump-fun'):return 'pump'
    return next((v for v in ('raydium','meteora','saros') if x==v or x.startswith(v+'-')),x)

def solve(entries):
    rows,cols,table=Counter(),Counter(),Counter()
    for i,j,w in entries:
        rows[i]+=w
        cols[j]+=w
        table[i,j]+=w
    T=sum(rows.values())
    candidates=[]
    for i,j in product(rows,cols):
        left=T-rows[i]-cols[j]+table[i,j]
        assert left==sum(w for x,y,w in entries if i!=x and j!=y)
        candidates.append((left,i,j))
    hi=max(rows.values())
    hj=max(cols.values())
    greedy=min(c for c in candidates if rows[c[1]]==hi or cols[c[2]]==hj)
    independent=min(c for c in candidates if rows[c[1]]==hi and cols[c[2]]==hj)
    left,i,j=min(candidates)
    assert 0<=left<=greedy[0]<=independent[0]<=T
    return dict(total=T,left=left,row=i,col=j,ind=independent[0],greedy=greedy[0],count=len(candidates))

def audit(a,mode='family'):
    p=sorted(a['p'],key=lambda x:-x['w'])
    if mode=='top10':p=p[:10]
    r=solve([(x['dex'] if mode=='raw' else venue(x['dex']),x['q'],x['w']) for x in p])
    return dict(s=a['s'],qname=next(x['label'] for x in p if x['q']==r['col']),**r)
def share(x):return Fraction(x['left'],x['total'])
def compare(items):
    pairs=[(abs(share(a)-share(b)),a['s'],b['s']) for a,b in combinations(items,2)
          if max(a['total'],b['total'])*10<=11*min(a['total'],b['total'])]
    return dict(matches=len(pairs),large=sum(d>=Fraction(1,5) for d,*_ in pairs),
                largest=[(round(float(d)*100,4),x,y) for d,x,y in sorted(pairs,reverse=True)[:5]],
                q1=sum(10*(x['ind']-x['left'])>=x['total'] for x in items),
                anygap=sum(x['ind']>x['left'] for x in items),
                greedy_misses=sum(x['greedy']>x['left'] for x in items))
def test():
    for w in product(range(3),repeat=9):
        e=[(n//3,n%3,x) for n,x in enumerate(w)]
        r=solve(e)
        sub=solve(e[:6])
        assert sub['left']<=r['left']<=sub['left']+sum(w[6:])
    print('19,683 grids checked against direct deletion, including nested bounds')
    data=json.loads((HERE/'snapshot.json').read_text())
    result={}
    for mode in ['family','raw','top10']:
        items=[audit(x,mode) for x in data['assets']]
        result[mode]=dict(metrics=compare(items),items=items)
        print(mode,compare(items))
        if mode=='family':
            for x in items:
                print('%-8s $%10.0f  %5.2f%%  independent %5.2f%%  greedy %5.2f%%  %s / %s'%(x['s'],x['total']/100,100*share(x),100*x['ind']/x['total'],100*x['greedy']/x['total'],x['row'],x['qname']))
        else:
            if mode=='top10':
                for x,y in zip(items,result['family']['items']):
                    assert x['left']<=y['left']<=x['left']+y['total']-x['total']
    assert [a["id"] for a in data["assets"]]==(HERE/"universe.txt").read_text().split()
    (HERE/'audit.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':test()
