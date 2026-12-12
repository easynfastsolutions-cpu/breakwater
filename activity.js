// Score a single fixed set of pool addresses under three different objectives.
const metrics=['w','volume','swaps'];
const labels={w:'Reserves',volume:'24h volume',swaps:'24h trades'};
const percent=x=>(100*x).toFixed(2)+'%';
const measure=(k,n)=>k==='swaps'?n.toLocaleString('en-US'):money(n);
let focusMetric='volume';
function exposure(v){
 const totals={},rows=v.cases.map(z=>({z})),best={};
 for(const k of metrics){
  if(v.p.some(x=>!Number.isSafeInteger(x[k])||x[k]<0))continue;
  const total=v.p.reduce((s,x)=>s+x[k],0);
  if(!total||!Number.isSafeInteger(total))continue;
  totals[k]=total;
  for(const b of rows){
   b[k]=v.p.reduce((s,x)=>s+(x.r!==b.z.r&&x.q!==b.z.c?x[k]:0),0)
  }
 }
 // Lexicographic ties: primary objective, then reserves, volume, trade count.
 // Only compare available measures. Keep deterministic case order for exact ties.
 for(const k of metrics)if(totals[k]){
  best[k]=rows.reduce((a,b)=>{
   for(const j of [k,...metrics])if(totals[j]&&a[j]!==b[j])return a[j]<b[j]?a:b;
   return a
  })
 }
 const gap=k=>totals[k]?(best.w[k]-best[k][k])/totals[k]:null;
 return {totals,best,gap}
}
function openActivity(id){
 epoch++;auto=false;statusText='';filtered=false;
 record=follow.assets.find(a=>a.id===id);key=record.id;location.hash=key;
 compute();go(3)
}
function inspectScenario(){
 selected=exposure(d).best[focusMetric].z;
 go(0);$('heat').scrollIntoView()
}
function setMetric(k){focusMetric=k;render()}
function dailyRows(v){
 if(!daily||v.a.mint!==daily.mint||record!==later(record.mint))return [];
 return daily.days.map(day=>{
  const p=v.p.map(x=>({...x,volume:daily.pools[x.id]?.volume[day],swaps:null}));
  const available=p.filter(x=>x.volume!=null).length;
  const b=exposure({...v,p});
  return {day,available,gap:b.gap('volume'),winner:b.best.volume?.z}
 })
}
function dailyPanel(){
 const rows=dailyRows(d);
 if(!rows.length)return '';
 const valid=rows.filter(x=>x.gap!=null),hits=valid.filter(x=>x.gap>=.1);
 return `<section class="section" id="days"><div class="line"><h2>Did the volume gap persist?</h2><span class="tag">5–11 Dec 2026 · UTC</span></div>
 <p class="sp">${valid.length?'<b>'+hits.length+' of '+valid.length+' complete days</b> reached a gap of at least 10 percentage points.':'No day has a complete usable sample.'} We held the Dec 12 pool list and reserve ranking fixed and changed only the daily volume.</p>
 <div class="days">${rows.map(x=>`<div><span class="tag">Dec ${+x.day.slice(-2)}</span><b>${x.gap==null?'—':(100*x.gap).toFixed(2)+' pp'}</b><div class="track"><i style="width:${100*(x.gap||0)}%"></i></div><span class="note">${x.winner?pair(x.winner):x.available+' / '+d.p.length+' candles'}</span></div>`).join('')}</div>
 <p class="note">Each label shows the pair removing the most daily volume. Missing candles stay missing. This retrospective comparison uses the later sample, so it cannot establish what the reserve ranking was on earlier dates.</p></section>`
}
function activity(){
 const a=record,{totals,best,gap}=exposure(d);
 if(!best[focusMetric])focusMetric=best.volume?'volume':best.swaps?'swaps':'w';
 const k=focusMetric,chosen=best[k],counter=k==='w'?(best.volume?'volume':best.swaps?'swaps':'w'):k;
 const g=gap(counter);
 const poolOrder=[...d.p].sort((x,y)=>y[k]-x[k]);
 const lead=poolOrder[0],group=nice(lead.r)+' / '+d.label(lead.q);
 const selector='<select aria-label="Select token" class="titlepick" onchange="openActivity(this.value)">'+
 (!original(a.mint)?'<option selected disabled>'+esc(a.s)+' · scanned mint</option>':'')+
 [...follow.assets].sort((x,y)=>x.s.localeCompare(y.s)).map(v=>'<option value="'+esc(v.id)+'" '+(v.mint===a.mint?'selected':'')+'>'+esc(v.s)+' · '+esc(v.name)+'</option>').join('')+'</select>';
 const share=(b,m)=>totals[m]?percent(b[m]/totals[m]):'—';
 const card=m=>`<button class="objective" data-objective="${m}" aria-pressed="${k===m}" onclick="setMetric('${m}')" ${best[m]?'':'disabled'}>
 <span>${labels[m]}</span><strong>${best[m]?pair(best[m].z):'Unavailable'}</strong></button>`;
 const bars=m=>`<div class="metric"><div class="line"><span>${labels[m]}</span><b>${share(chosen,m)}</b></div>
 <div class="track"><i style="width:${totals[m]?100*chosen[m]/totals[m]:0}%"></i></div><small>${totals[m]?measure(m,chosen[m])+' of '+measure(m,totals[m]):'Incomplete or zero total'}</small></div>`;
 $('main').innerHTML=intro('Reserve vs. activity','Does the pair that removes the most reserves also remove the most trading activity?',selector)+scanner()+
 `<section id="activity"><div class="line"><h2>Choose what to stress</h2><span class="tag">${d.p.length} pools · ${d.cases.length} pairs</span></div>
 <div class="objectives">${metrics.map(card).join('')}</div>
 <div class="results"><div class="line"><h3>Outside ${pair(chosen.z)}</h3><button class="link" onclick="inspectScenario()">View exclusions in matrix →</button></div>
 <div class="bars">${metrics.map(bars).join('')}</div></div>
 <div class="finding">${counter==='w'?'The activity fields are incomplete or total zero. Only reserve comparisons are available.':
 `<strong>${(100*g).toFixed(2)} pp</strong><span>${labels[counter]} outside the reserve pair is <b>${share(best.w,counter)}</b>. Outside the pair that removes the most ${counter==='volume'?'volume':'trades'}, it is <b>${share(best[counter],counter)}</b>.</span>`}</div>
 <div class="note">Each button selects the exchange and paired asset that remove the most of that measure. Bars show shares on the other pools. Activity covers the preceding 24 hours. No rerouting or future losses are estimated.</div>
 <div class="line sp activityTools" id="coverage">${tabs()}
 <button class="btn" id="filter" ${a.p.every(mapped)||!a.p.some(mapped)?'disabled':''} onclick="screenToggle()">${filtered?'Restore all pools':'Use mapped pairs only'}</button></div>
 </section>${credit}
 <section class="section" id="drivers"><div class="line"><h2>Which pool leads?</h2><span class="tag">Sorted by ${labels[k]}</span></div>
 <p class="sp"><b>${esc(group)}</b> accounts for ${share(lead,'w')} of reserves, ${share(lead,'volume')} of volume and ${share(lead,'swaps')} of trades in this sample.</p>
 <div class="scroll sp"><table class="data"><thead><tr><th>Pool</th><th>Pool ID</th><th>Reserves</th><th>24h volume</th><th>24h trades</th><th>Scenario</th></tr></thead><tbody>
 ${poolOrder.map(x=>`<tr><td>${esc(nice(x.r))} / ${esc(d.label(x.q))}</td><td><a href="https://www.geckoterminal.com/solana/pools/${x.id}">${x.id.slice(0,7)}…</a></td>${metrics.map(m=>`<td class="${m===k?'activeMetric':''}">${x[m]==null?'—':measure(m,x[m])} <small>${share(x,m)}</small></td>`).join('')}<td>${x.r===chosen.z.r||x.q===chosen.z.c?'Excluded':'Outside'}</td></tr>`).join('')}
 </tbody></table></div></section>${dailyPanel()}${cohortPanel()}`;
}
function cohortPanel(){
 const rows=follow.assets.map(a=>withFilter(a)).filter(Boolean).map(v=>({v,b:exposure(v)})).filter(x=>x.b.best.volume).sort((x,y)=>y.b.gap('volume')-x.b.gap('volume'));
 const hits=rows.filter(x=>x.b.gap('volume')>=.1).length;
 return `<section class="section" id="cohort"><h2>Across the study</h2><p class="sp">${hits} of ${rows.length} tokens had a volume gap of at least ten points. This table uses the Dec 12 follow-up and the current filters. Live scans stay separate.</p>
 <div class="scroll sp"><table class="data"><thead><tr><th>Token</th><th>Reserve pair</th><th>Volume pair</th><th>Trade pair</th><th>Unmapped reserves</th><th>Volume gap</th></tr></thead><tbody>
 ${rows.map(({v,b})=>`<tr><td><button onclick="openActivity('${v.a.id}')">${esc(v.a.s)}</button></td>${metrics.map(m=>'<td>'+(b.best[m]?pair(b.best[m].z,v):'—')+'</td>').join('')}<td class="${unmapped(v)>=.1?'alert':''}">${percent(unmapped(v))}</td><td>${(100*b.gap('volume')).toFixed(2)} pp</td></tr>`).join('')}
 </tbody></table></div></section>`
}
function saveActivity(){
 const {totals,best}=exposure(d),k=focusMetric,chosen=best[k];
 const cv=document.createElement('canvas');cv.width=1200;cv.height=680;
 const g=cv.getContext('2d');
 function put(s,x,y,size,color='#f9faf9',font='Arial'){g.fillStyle=color;g.font=size+'px '+font;g.fillText(s,x,y,1080)}
 g.fillStyle='#102e47';g.fillRect(0,0,1200,680);
 put('Breakwater   /   '+d.a.s+'   /   '+stamp(record),55,60,29,'#b5e4ff');
 put('Outside '+nice(chosen.z.r)+' + '+d.label(chosen.z.c),55,140,57,'white','Georgia');
 put('Largest exclusion by '+labels[k].toLowerCase()+'    /    '+d.p.length+' pools    /    '+(filtered?'Mapped only':'All pairs')+'    /    '+(mode==='raw'?'DEX IDs':mode==='top10'?'Top 10':'DEX families'),55,190,26);
 metrics.forEach((m,i)=>{
  const y=255+i*67,r=totals[m]?chosen[m]/totals[m]:0;
  put(labels[m],55,y,28);
  g.fillStyle='#34526c';g.fillRect(285,y-21,660,20);
  g.fillStyle=m===k?'#ef986f':'#b5e4ff';g.fillRect(285,y-21,660*r,20);
  put(totals[m]?percent(r):'—',975,y,32)
 });
 put(best.volume?'Volume outside the reserve pair vs. the volume pair     '+percent(best.w.volume/totals.volume)+'  /  '+percent(best.volume.volume/totals.volume):'Volume comparison unavailable',55,457,26,'#b5e4ff');
 put('Mint   '+record.mint,55,507,21);
 put('Unmapped reserve share   '+percent(unmapped(d))+'    /    Historical activity. No rerouting modeled.',55,560,23);
 put('Data provided by Coingecko · On-chain data provided by GeckoTerminal',55,625,23,'#b5e4ff');
 const link=document.createElement('a');link.href=cv.toDataURL();link.download='Breakwater-activity-'+d.a.id+'.png';link.click()
}
