"""Check the Dec 12 PENGU pool list against seven prior complete UTC days.
Count a day as testable only if every pool has a candle and total volume > 0.
Test the 10 pp gap on each day. Do not infer historical reserve weights.
"""
import datetime as dt
import hashlib
import json
import time
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from urllib.request import urlopen, Request
from urllib.error import HTTPError

ROOT = Path(__file__).parent
DAYS = [(dt.date(2026,12,5) + dt.timedelta(days=i)).isoformat() for i in range(7)]
def collect():
    a = next(x for x in json.loads((ROOT/'followup.json').read_text(encoding='utf8'))['assets'] if x['s']=='PENGU')
    end = int(dt.datetime(2026,12,12,tzinfo=dt.timezone.utc).timestamp())
    out = dict(mint=a['mint'], days=DAYS, pools={})
    for p in a['p']:
        url = ('https://api.geckoterminal.com/api/v2/networks/solana/pools/'+p['id']+
               '/ohlcv/day?aggregate=1&currency=usd&limit=8&before_timestamp='+str(end))
        for delay in [20,45,None]:
            try:
                with urlopen(Request(url,headers={'Accept':'application/json'}),timeout=30) as resp:
                    raw=resp.read()
                    stamp=resp.headers['Date']
                break
            except HTTPError as exc:
                if exc.code not in (429,502,503,504) or not delay: raise
                time.sleep(delay)
        bars = json.loads(raw,parse_float=Decimal)['data']['attributes']['ohlcv_list']
        values={}
        for ts,*_,vol in bars:
            day = dt.datetime.fromtimestamp(ts,dt.timezone.utc).date().isoformat()
            if day in DAYS and vol is not None and vol>=0:
                values[day]=int((Decimal(vol)*100).quantize(Decimal(1),rounding=ROUND_HALF_UP))
        out['pools'][p['id']]=dict(url=url,date=stamp,sha256=hashlib.sha256(raw).hexdigest(),volume=values)
        print(p['dex'],p['id'][:6],len(values),flush=True)
        tmp=ROOT/'daily.tmp'
        tmp.write_text(json.dumps(out,indent=1),encoding='utf8')
        if len(out['pools']) < len(a['p']): time.sleep(8)
    tmp.replace(ROOT/'daily.json')
if __name__=='__main__':collect()
