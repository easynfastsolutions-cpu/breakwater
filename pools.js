// Shared by the browser scanner and the follow-up collector.
const wrappedSOL='So11111111111111111111111111111111111111112';
const gtBase='https://api.geckoterminal.com/api/v2/networks/solana/tokens/';
const poolQuery='/pools?include=base_token,quote_token,dex';
function isMint(s){
 const alphabet='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
 if(typeof s!=='string'||s.length<32||s.length>44)return false;
 let n=0n;
 for(const c of s){const v=alphabet.indexOf(c);if(v<0)return false;n=n*58n+BigInt(v)}
 return s.match(/^1*/)[0].length+(n?Math.ceil(n.toString(2).length/8):0)===32
}
function cents(value){
 const m=/^(\d{1,16})(?:\.(\d*))?$/.exec(String(value));
 if(!m)return null;
 const f=(m[2]||'').padEnd(3,'0');
 const n=Number(m[1])*100+Number(f.slice(0,2))+(Number(f[2])>=5?1:0);
 return Number.isSafeInteger(n)?n:null
}
function parsePools(data,mint,source,identity,registry){
 if(!isMint(mint)||!Array.isArray(data?.data))throw Error('Invalid mint or pool response.');
 const meta=new Map((data.included||[]).filter(x=>x.type==='token').map(x=>[x.attributes.address,x.attributes]));
 const token=meta.get(mint),p=[],seen=new Set(),rows=data.data.slice(0,20);
 for(const pool of rows){
  const attr=pool.attributes||{},rel=k=>pool.relationships?.[k]?.data?.id||'';
  const [a,b]=['base_token','quote_token'].map(k=>rel(k).replace(/^solana_/,''));
  const q=a===mint?b:b===mint?a:null,id=attr.address,dex=rel('dex'),w=cents(attr.reserve_in_usd);
  if(!isMint(q)||q===mint||!isMint(id)||seen.has(id)||!w||!dex)continue;
  const other=meta.get(q);
  const mapped=q===wrappedSOL || (registry?registry.has(q):!!other?.coingecko_coin_id);
  const label=q===wrappedSOL?'SOL':mapped?(registry?.get(q)||other?.symbol||q.slice(0,8)):q.slice(0,5)+'…';
  const t=attr.transactions?.h24;
  seen.add(id);
  p.push({id,dex,q,label,mapped,w,volume:cents(attr.volume_usd?.h24),
    swaps:Number.isInteger(t?.buys)&&Number.isInteger(t?.sells)?t.buys+t.sells:null})
 }
 if(!p.length)throw Error('No eligible pools on the first page for this mint.');
 if(p.reduce((s,x)=>s+x.w,0)>2**51)throw Error('Pool total exceeds the accuracy limit.');
 return {mint,id:identity?.id||mint,s:identity?.s||String(token?.symbol||mint.slice(0,8)).slice(0,20),
  name:identity?.name||String(token?.name||mint).slice(0,55),p,rows:rows.length,source}
}
if(typeof module!=='undefined')module.exports={parsePools,gtBase,poolQuery,isMint,cents};
