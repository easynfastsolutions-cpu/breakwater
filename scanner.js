const mapped=x=>x.mapped??!x.label.endsWith('…');
const flagged=x=>x.volume!=null&&x.volume*1000<x.w;
const source=a=>a.source||db.sources[a.id];
const stamp=a=>new Date(source(a).date).toISOString().slice(0,19).replace('T',' ')+' UTC';
const original=m=>db.assets.find(a=>a.mint===m);
const later=m=>follow.assets.find(a=>a.mint===m);
let record=null,filtered=false,auto=false,busy=false,statusText='',epoch=0,registry,registryAt=0;
const scans=new Map();
function historyOf(mint){
 if(!scans.has(mint)){
  let items=[];
  try{items=JSON.parse(localStorage.getItem('bw-v2-'+mint)||'[]').filter(x=>x.mint===mint&&x.p.every(p=>isMint(p.id)&&isMint(p.q)))}catch{}
  scans.set(mint,items)
 }
 return scans.get(mint)
}
function keep(a){
 const hist=historyOf(a.mint);
 if(!hist.some(x=>x.source.date===a.source.date))hist.unshift(a);
 hist.splice(12);
 try{localStorage.setItem('bw-v2-'+a.mint,JSON.stringify(hist))}catch{}
}
function versions(mint){
 return [original(mint),later(mint),...historyOf(mint)].filter(Boolean).sort((a,b)=>Date.parse(source(a).date)-Date.parse(source(b).date))
}
function showVersion(i){
 const a=versions(record.mint)[i];
 epoch++;auto=false;statusText=source(a).mapping||'';record=a;filtered=filtered&&a.p.some(mapped);compute();render()
}
function withFilter(a){
 const p=filtered?a.p.filter(mapped):a.p;
 return p.length?solve({...a,p},mode):null
}
function screenToggle(){
 filtered=!filtered;compute();render()
}
function scanner(){
 const a=record, base=original(a.mint),isLive=!db.assets.includes(a)&&!follow.assets.includes(a);
 const label=isLive?'Live scan':a===base?'Original study':'Follow-up';
 return `<div class="scan">
 <form onsubmit="event.preventDefault();scan($('address').value.trim()||record.mint)">
 <label for="address">Solana mint</label><input id="address" autocomplete="off" spellcheck="false" placeholder="Paste a Solana mint or scan ${esc(a.s)}" maxlength="48">
 <button class="btn primary" id="run" ${busy?'disabled':''}>${busy?'Scanning…':'Scan live'}</button>
 <label class="note"><input type="checkbox" onchange="auto=this.checked;if(auto)scan(record.mint)" ${auto?'checked':''}> Refresh every 5 min</label></form>
 <div class="line note"><span><b>${label}</b> · ${stamp(a)} · ${esc(source(a).provider||'GeckoTerminal')} · ${a.p.length}/${a.rows} pools retained</span>
 ${base&&a!==base&&view===0?'<button onclick="pick(original(record.mint).id)">Return to original study ↩</button>':''}</div>
 ${unmapped(d)>=.1?'<button class="alert" style="text-align:left;margin-top:8px;font-weight:bold" onclick="document.getElementById(&quot;coverage&quot;).scrollIntoView()">Review sample · '+(100*unmapped(d)).toFixed(2)+'% of reserves pair with an unmapped mint ↓</button>':''}
 <div id="feedback"  role="status">${esc(statusText)}</div></div>`
}
function diagnostics(){
 const full=solve(record,mode),only=record.p.filter(mapped);
 const reduced=only.length?solve({...record,p:only},mode):null;
 const missing=full.p.filter(x=>!mapped(x)),thin=full.p.filter(flagged);
 const sum=p=>p.reduce((s,x)=>s+x.w,0);
 const versionsList=versions(record.mint);
 const amount=sum(missing)/full.T;
 const summary=v=>v?mini(v.T)+' sampled · '+(100*v.share).toFixed(2)+'% left · '+(100*v.gap).toFixed(2)+' pp gap':'No mapped pairs';
 const rows=versionsList.map((a,i)=>{
  const x=withFilter(a);
  if(!x)return '';
  const common=x.p.filter(k=>d.p.some(y=>k.id===y.id)).length;
  return `<tr><td><button onclick="showVersion(${i})">${a===record?'● ':''}${stamp(a)}</button></td><td>${mini(x.T)}</td><td>${common}/${x.p.length}</td><td>${pair(x.worst,x)}</td><td>${(100*x.share).toFixed(2)}%</td><td>${(x.gap*100).toFixed(2)}</td></tr>`
 }).join('');
 return `<div class="two section">
 <section id="coverage" class="card ${amount>=.1?'warn':''}"><div class="line"><h2>Mint coverage</h2><span class="tag">${amount>=.1?'Review sample':'CoinGecko'}</span></div>
 <p class="sp">${missing.length} of ${full.p.length} pools pair with a mint missing from the CoinGecko mapping. They account for <b>${(100*amount).toFixed(2)}%</b> of sampled reserves.</p>
 <div class="compare"><b>All</b><span>${summary(full)}</span><b>Mapped</b><span>${summary(reduced)}</span></div>
 <button id="filter" class="btn" onclick="screenToggle()" ${!only.length||only.length===record.p.length?'disabled':''}>${filtered?'Restore all pools':'Use mapped pairs only'}</button>
 <p class="note sp">${record===original(record.mint)?'Activity was not recorded in this first sample.':thin.length+' pools below 0.1% daily volume relative to reserves ('+mini(sum(thin))+' in reserves).'} Mapping and activity are checks, never proof of legitimacy. <button class="link" onclick="$('audit').open=true;$('audit').scrollIntoView()">Inspect pools ↓</button></p></section>
 <section class="card" id="history"><h2>Scan history</h2><p class="note sp">Select a time to replay a scan. Shared pools appear in both that scan and the current view.</p>
 <div class="scroll"><table class="data"><thead><tr><th>Observation</th><th>Sample</th><th>Shared</th><th>Worst pair</th><th>Left</th><th>Gap (pp)</th></tr></thead><tbody>${rows}</tbody></table></div>
 <p class="note sp">Worst pair across ${filtered?'mapped pairs only':'all eligible pairs'}. Gap measures how much the largest groups overstate remaining share. Up to 12 live scans per mint stay in this browser.</p>
 <button class="btn sp" onclick="scan(record.mint)">Check ${esc(record.s)} now ↗</button></section></div>`
}
async function loadJson(url){
 const res=await fetch(url,{signal:AbortSignal.timeout(22000),cache:'no-store'});
 if(!res.ok)throw Error(res.status===429?'Provider rate limit. Try again in a minute.':'Provider HTTP '+res.status+'. Check the mint and provider access.');
 return res.json()
}
async function scan(mint){
 if(busy)return;
 const token=++epoch;
 const report=t=>{statusText=t;if($('feedback'))$('feedback').textContent=t};
 if(!isMint(mint)){report('Enter a Solana mint that decodes to 32 bytes.');return}
 if(mint!==record.mint)auto=false;
 busy=true;report('Checking pools and CoinGecko identities…');
 if($('run'))$('run').disabled=true;
 try{
  const latest=historyOf(mint)[0];
  const cached=latest&&Date.now()-latest.checked<300000&&Date.now()>=latest.checked;
  let a=latest;
  if(!cached){
   let payload,src;
   if(document.querySelector('meta[name="pool-proxy"]')){
    const result=await loadJson('/api/pools?mint='+mint);
    payload=result.payload;src=result.source
   }else{
    const url=gtBase+mint+poolQuery;
    payload=await loadJson(url);
    src={url,date:new Date().toISOString(),provider:'GeckoTerminal · retrieval time'}
   }
   if(!registry||Date.now()-registryAt>3600000){
    try{
     const list=await loadJson(db.sources.coins.url);
     registry=new Map(list.filter(x=>x.platforms?.solana).map(x=>[x.platforms.solana,x.symbol.toUpperCase()]));
     registryAt=Date.now()
    }catch{registry=null}
   }
   src.mapping=registry?'CoinGecko Solana mint list':'Included CoinGecko IDs only';
   a=parsePools(payload,mint,src,original(mint),registry);a.checked=Date.now();keep(a)
  }
  if(token!==epoch)return;
  const same=record.mint===mint;
  record=a;key=a.id;filtered=!!(same&&filtered&&a.p.some(mapped));
  if(!same)location.hash=original(mint)?.id||'';
  report((cached?'Cached for five minutes':'Updated')+' · '+source(a).mapping);
  compute();if(!same)window.scrollTo(0,0)
 }catch(e){if(token===epoch)report('Scan failed. '+e.message+' Displayed sample unchanged.')}
 finally{busy=false;if((view===0||view===3)&&token===epoch)render();else if($('run'))$('run').disabled=false}
}
setInterval(()=>{if(auto&&!busy&&(view===0||view===3)&&!document.hidden)scan(record.mint)},300000);
