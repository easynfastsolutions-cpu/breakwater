// Node 20+. Rebuild from a response directory or fetch a new follow-up.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {parsePools,gtBase,poolQuery}=require('./pools.js');
const sample=require('./snapshot.json'),dir=process.argv[2],wait=ms=>new Promise(r=>setTimeout(r,ms));
async function collect(key,url){
 let raw,time;
 if(dir){
  raw=fs.readFileSync(path.join(dir,key+'.raw'));
  time=fs.readFileSync(path.join(dir,key+'.date'),'utf8')
 }else{
  for(let attempt=0;attempt<4;attempt++){
   const res=await fetch(url,{signal:AbortSignal.timeout(35000)});
   if(res.ok){raw=Buffer.from(await res.arrayBuffer());time=res.headers.get('date');break}
   if(res.status!==429||attempt===3)throw Error(key+' HTTP '+res.status);
   await wait(65000)
  }
 }
 if(!time)throw Error('No response time');
 return [JSON.parse(raw),{url,date:new Date(time).toISOString(),sha256:crypto.createHash('sha256').update(raw).digest('hex')}]
}
(async()=>{
 const [list,coins]=await collect('coins',sample.sources.coins.url);
 const registry=new Map(list.filter(c=>c.platforms?.solana).map(c=>[c.platforms.solana,c.symbol.toUpperCase()]));
 const assets=[];
 for(const a of sample.assets){
  if(!list.some(c=>c.id===a.id&&c.platforms?.solana===a.mint))throw Error('Mint changed: '+a.id);
  if(!dir)await wait(13000);
  const [data,src]=await collect(a.id,gtBase+a.mint+poolQuery);
  const item=parsePools(data,a.mint,src,a,registry);
  console.log(a.s,item.p.length,src.date);
  assets.push(item)
 }
 fs.writeFileSync('followup.tmp',JSON.stringify({coins,assets},null,1));
 fs.renameSync('followup.tmp','followup.json');
})().catch(e=>{console.error(e);process.exitCode=1})
