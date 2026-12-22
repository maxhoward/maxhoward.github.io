// 2.14 level stats for finishes, defenses and wins in 3 (Tactics "ext"): LIM=80 [ONLY=5] [BOOP=boop.html] node level_ext.js out.json games.json...
// games.json: [{L, w, P:[[board csv, pool csv, turn], ...]}]
// level stats for finishes, defenses and wins in 3: node agg.js out.json files...
const fs=require('fs');const h=fs.readFileSync(process.env.BOOP||require('path').join(__dirname,'..','..','index.html'),'utf8');
const scriptOf=id=>{const i=h.indexOf(`<script id="${id}">`);return h.slice(h.indexOf('>',i)+1,h.indexOf('</script>',i));};
const i0=h.indexOf('const MAIN_SRC=');const main=h.slice(h.lastIndexOf('<script>',i0)+8,h.indexOf('</script>',i0));
const sec=(a,b)=>{const i=main.indexOf('\n'+a),j=main.indexOf(b,i+1+a.length);return i>=0&&j>i?main.slice(i+1,j):'';};
const code=scriptOf('engine-src')+'\n'+sec('const FILES=','const sqi=')+'\nconst sqi=n=>(6-parseInt(n[1]))*6+FILES.indexOf(n[0].toLowerCase());\n'+sec('const mkey=','\n')+'\n'+sec('// ===== Shape library =====','// ===== Shapes tab =====')+'\n'+sec('// ===== Game analysis =====','// ===== Puzzles from engine games')+
'\nmodule.exports={genMoves,newState,clone,finInfo,defInfo,allForcedG,win3Of,W3_KIND,mkey,setD:v=>{DEADLINE=v;},TIMEOUT};';
const MOD=require('path').join(require('os').tmpdir(),'level_ext_mod.js');fs.writeFileSync(MOD,code);const E=require(MOD);
const out=process.argv[2],files=process.argv.slice(3),LIM=+process.env.LIM||400;
const R={};const inc=(L,k,id)=>{const r=R[L]||(R[L]={c:{},n:{}});r[k][id]=(r[k][id]||0)+1;};
const per={},used={};let done=0;
for(const f of files)for(const g of JSON.parse(fs.readFileSync(f))){if(g.w<0)continue;const L=g.L;if(process.env.ONLY&&String(L)!==process.env.ONLY)continue;per[L]=(per[L]||0)+1;if(per[L]>LIM)continue;
  const S=g.P.map(([b,p,t])=>{const s=E.newState(0);s.b=b.split(',').map(Number);const q=p.split(',').map(Number);s.pool=[[q[0],q[1]],[q[2],q[3]]];s.turn=t;return s;});
  const M=[];for(let i=0;i<S.length;i++){const ms=E.genMoves(S[i]);let m;if(i+1<S.length){const nb=S[i+1].b.join(),np=S[i+1].pool.join();m=ms.find(x=>x.s.b.join()===nb&&x.s.pool.join()===np);}else m=ms.find(x=>x.win);M.push(m);}
  if(M.some(m=>!m))continue;used[L]=(used[L]||0)+1;
  for(let i=0;i<S.length;i++){const s=S[i],m=M[i];
    const fi=E.finInfo(s,m);if(fi){if(fi.k){inc(L,'c','fin-'+fi.k);inc(L,'c','fin*');}for(const k of fi.a){inc(L,'n','fin-'+k);if(fi.k)inc(L,'n','fin-'+k+'+');}}
    E.setD(Date.now()+400);let d=null;try{d=E.defInfo(s,m);}catch(e){if(e!==E.TIMEOUT)throw e;}E.setD(Infinity);
    if(d){if(d.s==='two'){if(d.k){inc(L,'c','two*');inc(L,'c','both-'+d.k);}for(const k of d.a)if(k!=='other'){inc(L,'n','both-'+k);if(d.k)inc(L,'n','both-'+k+'+');}}
      else{if(d.k){inc(L,'c','f2*');if(d.k==='counter')inc(L,'c','both-counter');}if(d.a.includes('counter')){inc(L,'n','both-counter');if(d.k)inc(L,'n','both-counter+');}}}}
  // the winner's win in 3: two winner moves before the finish
  const W=S.length-1,j=W-4;if(j>=0){const s=S[j],m=M[j];let ok=false;E.setD(Date.now()+1500);
    try{ok=!E.allForcedG(s,2,'win').length;if(ok){E.setD(Date.now()+4000);ok=E.allForcedG(s,3,'win').some(x=>E.mkey(x)===E.mkey(m));}}catch(e){if(e!==E.TIMEOUT)throw e;ok=false;}E.setD(Infinity);
    if(ok){let w=null;E.setD(Date.now()+3000);try{w=E.win3Of(s,m);}catch(e){}E.setD(Infinity);if(w){inc(L,'c','w3*');inc(L,'c',E.W3_KIND(w));inc(L,'c',w.bridge);}}}
  if(++done%50===0){fs.writeFileSync(out,JSON.stringify({per,used,R}));console.log(done);}}
fs.writeFileSync(out,JSON.stringify({per,used,R}));console.log('done',done);
