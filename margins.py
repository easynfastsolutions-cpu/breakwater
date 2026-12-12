"""Sharp bounds from exchange totals and paired-mint totals. All weights are cents."""
from itertools import accumulate,product
from collections import Counter
import json
from audit import HERE,venue,audit

def bounds(r,c):
    # Minimize the maximum union M. For any subset of k columns,
    # k*M >= (k-1)*row + sum(chosen columns). The largest row and
    # k largest columns dominate. Repeat with rows and columns reversed.
    def side(a,b):
        return max(((k-1)*max(a)+v+k-1)//k for k,v in enumerate(accumulate(sorted(b,reverse=True)),1))
    t=sum(r)
    assert t==sum(c)
    lower=max(0,t-max(r)-max(c))
    upper=t-max(side(r,c),side(c,r))
    return lower,upper

def verify():
    # Every 3x3 table of nonnegative integers with total <= 9.
    # No bound per cell, so every rearrangement with those margins is present.
    def compositions(n,k):
        if k==1:
            yield (n,)
        else:
            for a in range(n+1):
                for s in compositions(n-a,k-1):yield (a,)+s
    groups={}
    count=0
    for t in range(10):
        for w in compositions(t,9):
            r=tuple(sum(w[i:i+3]) for i in (0,3,6))
            c=tuple(sum(w[i::3]) for i in range(3))
            v=min(t-r[i]-c[j]+w[3*i+j] for i,j in product(range(3),repeat=2))
            groups.setdefault((r,c),set()).add(v)
            count+=1
    for k,v in groups.items():assert bounds(*k)==(min(v),max(v))
    print('Exact endpoints verified for',len(groups),'margin pairs over',count,'tables')
    data=json.loads((HERE/'snapshot.json').read_text())
    report={}
    for mode in ('family','raw','top10'):
        report[mode]={}
        for a in data['assets']:
            rows,cols=Counter(),Counter()
            z=audit(a,mode)
            for x in sorted(a['p'],key=lambda x:-x['w'])[:10 if mode=='top10' else 20]:
                rows[x['dex'] if mode=='raw' else venue(x['dex'])]+=x['w']
                cols[x['q']]+=x['w']
            lo,hi=bounds(list(rows.values()),list(cols.values()))
            assert lo<=z['left']<=hi
            report[mode][a['id']]=[lo,hi]
            if mode=='family':print(a['s'],*[round(100*v/z['total'],3) for v in (lo,z['left'],hi)])
    (HERE/'bounds.json').write_text(json.dumps(report,indent=1))
if __name__=='__main__':verify()
