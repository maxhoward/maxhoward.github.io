// Release check 1 (Node, no browser): every lesson has its answer; every pattern, rare and bridge example is a forced win classified as itself.
// Usage: node fast_checks.js [boop.html]
const fs=require('fs');const file=process.argv[2]||require('path').join(__dirname,'..','..','index.html');const h=fs.readFileSync(file,'utf8');
const scriptOf=id=>{const i=h.indexOf(`<script id="${id}">`);return h.slice(h.indexOf('>',i)+1,h.indexOf('</script>',i));};
const i0=h.indexOf('const MAIN_SRC=');const main=h.slice(h.lastIndexOf('<script>',i0)+8,h.indexOf('</script>',i0));
const sec=(a,b)=>{const i=main.indexOf('\n'+a),j=main.indexOf(b,i+1+a.length);return i>=0&&j>i?main.slice(i+1,j):'';};
const grab=name=>{const i=main.indexOf(name);let d=0;const k=main.indexOf('[',i);for(let j=k;j<main.length;j++){if(main[j]==='[')d++;else if(main[j]===']'&&--d===0)return main.slice(i,j+1)+';';}};
const code=scriptOf('engine-src')+'\n'+sec('const FILES=','const sqi=')+'\nconst sqi=n=>(6-parseInt(n[1]))*6+FILES.indexOf(n[0].toLowerCase());\n'+sec('const mkey=','\n')+'\n'+sec('// ===== Shape library =====','// ===== Shapes tab =====')+'\n'+grab('const LESSONS=')+
 '\nmodule.exports={LESSONS,FAMILIES,PATTERN_LABELS,W3_BRIDGES,W3_FIRST:typeof W3_FIRST!=="undefined"?W3_FIRST:[],win3Of,genMoves,allForcedG,allForcedT,forcedG,sideForces,mirror,clone,newState,patternsOf,setDeadline:v=>{DEADLINE=v;}};';
const tmp=require('path').join(require('os').tmpdir(),'fast_checks_mod.js');fs.writeFileSync(tmp,code);delete require.cache[tmp];const E=require(tmp);const t0=Date.now();
const M={'.':0,k:1,C:2,x:-1,X:-2},str=b=>Array.from(b).map(v=>v===0?'.':v===1?'k':v===2?'C':v===-1?'x':'X').join('');
const posOf=L=>{const s=E.newState(0);s.b.fill(0);const sq=n=>(6-+n[1])*6+'abcdef'.indexOf(n[0].toLowerCase());for(const n of L.you)s.b[sq(n)]=n===n.toUpperCase()?2:1;for(const n of (L.them||[]))s.b[sq(n)]=n===n.toUpperCase()?-2:-1;if(L.pool)s.pool=L.pool.map(p=>p.slice());return s;};
const fails=[];let nL=0;
for(const L of E.LESSONS){if(L.mode==='intro'||!L.you)continue;nL++;const s=posOf(L);E.setDeadline(Infinity);let ok;
  // a try lesson: no forced win, a move makes the threats it asks for, and Gray has an answer that saves
  if(L.mode==='try'){const T=m=>{const t=E.clone(m.s);t.turn=0;return new Set(E.genMoves(t).filter(w=>w.win).map(w=>w.cell)).size;};
    const m=E.genMoves(s).find(x=>!x.win&&T(x)>=L.need);ok=!E.genMoves(s).some(x=>x.win)&&E.allForcedG(s,2,'win').length===0&&!!m&&E.genMoves(m.s).some(r=>!r.win&&!E.genMoves(r.s).some(w=>w.win)&&(L.need===1||!E.forcedG(r.s,2,'win')));
    if(!ok)fails.push('lesson: '+L.title);continue;}
  // 2.13 avoid lessons: Gray has nothing yet; some move makes your threat(s) safely, and every trap hands Gray its goal
  if(L.mode==='defend'&&L.avoid){const g=L.goal,sc=(m,gl)=>m.win||(gl==='line'&&m.opt&&m.opt.kind==='line');const own=st=>{const t=E.clone(st);t.turn=0;t.winner=-1;return new Set(E.genMoves(t).filter(x=>sc(x,g)).map(x=>x.cell)).size;};
    const safe=m=>m.win||(!E.genMoves(m.s).some(x=>sc(x,g))&&!E.sideForces(m.s,g));const ms=E.genMoves(s);
    ok=ms.some(m=>safe(m)&&own(m.s)>=(L.need||0))&&Object.keys(L.trap||{}).every(k=>{const m=ms.find(x=>x.cell+'|'+(x.cat?1:0)+'|'===k);return m&&!safe(m);});
    if(!ok)fails.push('lesson: '+L.title);continue;}
  if(L.mode==='defend'&&L.goal==='line'){const pass=E.clone(s);pass.turn=1;const ln=m=>m.opt&&m.opt.kind==='line';
    ok=E.genMoves(pass).some(ln)&&E.genMoves(s).some(m=>!E.genMoves(m.s).some(ln)&&!E.sideForces(m.s,'line'));}
  else if(L.mode==='defend'){const pass=E.clone(s);pass.turn=1;const A=E.mirror(pass);const threat=E.genMoves(A).some(m=>m.win)||!!E.forcedG(A,2,'win');
    ok=threat&&E.genMoves(s).some(m=>{if(m.win)return true;const Q=E.mirror(m.s);return !E.genMoves(Q).some(w=>w.win)&&!E.forcedG(Q,2,'win');});}
  else if(L.vcf){const W=E.allForcedT(s,L.n,L.goal==='line'?'line':'win');ok=W.length>0&&(!L.firstKeys||W.every(m=>L.firstKeys.includes(m.cell+'|'+(m.cat?1:0)+'|')));}   // long forcing lines: every move a threat
  else ok=E.allForcedG(s,L.n||2,L.goal==='line'?'line':'win').length>0;
  if(!ok)fails.push('lesson: '+L.title);}
// pools are not stored with examples: try every plausible hand split
const pools=s=>{const c=v=>[...s.b].filter(x=>x===v).length,out=[];for(let yc=0;yc<=8-c(2);yc++)for(let g=0;g<=8-c(-2);g++)out.push([[Math.max(0,8-c(2)-c(1)-yc),yc],[Math.max(0,8-c(-2)-c(-1)-g),g]]);return out;};
const check=(F,n,ok)=>{const s=E.newState(0);s.b=Int8Array.from([...F.ex.before].map(c=>M[c]));
  for(const p of pools(s)){s.pool=p;if(E.genMoves(s).some(x=>x.win))continue;for(const m of E.genMoves(s).filter(m=>m.cell===F.ex.move)){
    if(F.ex.after&&str(m.s.b)!==F.ex.after)continue;E.setDeadline(Infinity);if(ok(s,m))return true;}}fails.push('example: '+F.id);return false;};
const w2=(s,m)=>E.genMoves(m.s).every(r=>!r.win&&E.genMoves(r.s).some(w=>w.win));
for(const F of E.FAMILIES.concat(E.PATTERN_LABELS).filter(F=>F.ex&&!F.retired))check(F,2,(s,m)=>w2(s,m)&&E.patternsOf(s,m).includes(F.id));
for(const F of E.W3_FIRST||[])check(F,3,(s,m)=>{if(!E.allForcedG(s,3,'win').some(x=>x.cell===m.cell&&!!x.cat===!!m.cat))return false;const w=E.win3Of(s,m);if(!w)return false;const k=['pair','gap','boop'].includes(w.threat)?'one':w.threat;return 'w3-'+k===F.id;});
for(const F of E.W3_BRIDGES)check(F,3,(s,m)=>{if(!E.allForcedG(s,3,'win').some(x=>x.cell===m.cell&&!!x.cat===!!m.cat))return false;const w=E.win3Of(s,m);return w&&w.bridge===F.id;});
console.log(`lessons ${nL}, examples ${E.FAMILIES.length+E.PATTERN_LABELS.length+E.W3_BRIDGES.length+E.W3_FIRST.length} | failures ${JSON.stringify(fails)} | ${((Date.now()-t0)/1000).toFixed(1)}s`);process.exit(fails.length?1:0);
