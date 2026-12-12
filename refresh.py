"""Fetch a complete new snapshot or keep the previous one. Python 3.10+, stdlib."""
import time,json,datetime as dt,hashlib,urllib.request as http,urllib.error as error,re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from email.utils import parsedate_to_datetime
HERE=Path(__file__).resolve().parent
CG="https://api.coingecko.com/api/v3/"
GT="https://api.geckoterminal.com/api/v2/networks/solana/"
IDS=(HERE/'universe.txt').read_text().split()
routes={'markets':'coins/markets?vs_currency=usd&category=solana-ecosystem','coins':'coins/list?include_platform=true'}
def fetch(key,url):
    for delay in (15,35,70,None):
        try:
            with http.urlopen(http.Request(url,headers={'Accept':'application/json'}),timeout=45) as res:
                return res.read(),res.headers.get('Date')
        except (OSError, error.URLError) as exc:
            if delay is None: raise
            if isinstance(exc,error.HTTPError):
                if exc.code not in (429,500,502,503,504): raise
                wait=exc.headers.get('Retry-After','0')
                if wait.isdigit(): delay=max(int(wait),delay)
            print('Retrying',key,'after',delay,'seconds',flush=True)
            time.sleep(delay)
def build(read=fetch):
    sources={}
    def get(key,url):
        raw,date=read(key,url)
        t=parsedate_to_datetime(date).astimezone(dt.timezone.utc).isoformat()
        sources[key]=dict(url=url,date=t,sha256=hashlib.sha256(raw).hexdigest())
        return json.loads(raw)
    coins=get('coins',CG+routes['coins'])
    markets=get('markets',CG+routes['markets'])
    lookup={c['id']:c['platforms']['solana'] for c in coins if c['platforms'].get('solana')}
    labels={lookup[c['id']]:c['symbol'].upper() for c in coins if c['id'] in lookup}
    labels['So11111111111111111111111111111111111111112']='SOL'
    meta={m['id']:m for m in markets}
    records=[]
    for key in IDS:
        if read is fetch: time.sleep(4)
        mint=lookup[key]
        m=meta.get(key) or next(c for c in coins if c['id']==key)
        data=get(key,GT+'tokens/'+mint+'/pools')['data'][:20]
        pools={}
        for p in data:
            a=p['attributes']
            def rel(s):return p['relationships'][s]['data']['id']
            base,quote=[rel(x).removeprefix('solana_') for x in ('base_token','quote_token')]
            if mint not in (base,quote) or base==quote:continue
            other=quote if base==mint else base
            amount=Decimal(a.get('reserve_in_usd') or '0')
            if not amount.is_finite() or amount<=0:continue
            cents=int((amount*100).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
            if cents==0:continue
            address=a['address']
            for value in (address,other,mint):
                if not re.fullmatch('[1-9A-HJ-NP-Za-km-z]{32,44}', value):raise ValueError(value)
            pools.setdefault(address,dict(id=address,dex=rel('dex'),q=other,label=labels.get(other,other[:5]+'…'),w=cents))
        if not pools or sum(p['w'] for p in pools.values())>2**51:raise ValueError(key)
        records.append(dict(id=key,s=m['symbol'].upper(),name=m['name'],mint=mint,cap=m.get('market_cap'),marketTime=m.get('last_updated'),rows=len(data),p=list(pools.values())))
        print(key,len(pools),flush=True)
    return dict(sources=sources,assets=records)
def save(d):
    tmp=HERE/'snapshot.tmp'
    tmp.write_text(json.dumps(d,indent=1),encoding='utf8')
    tmp.replace(HERE/'snapshot.json')
if __name__=='__main__':
    save(build())
    print('Snapshot complete. Run python assemble.py to rebuild the page.')
