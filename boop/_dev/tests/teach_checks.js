// Release check: simulated players go through the Rules tab's teaching game. Gray must never win, and every game must end. Usage: node teach_checks.js [games] [kinds]
const fs=require('fs');const h=fs.readFileSync(process.env.BOOP||require('path').join(__dirname,'..','..','index.html'),'utf8');
const scriptOf=id=>{const i=h.indexOf(`<script id="${id}">`);return h.slice(h.indexOf('>',i)+1,h.indexOf('</script>',i));};
const logic=fs.existsSync(__dirname+'/logic.js')&&!h.includes('// ===== Teaching game (logic)')?fs.readFileSync(__dirname+'/logic.js','utf8'):(()=>{const a=h.indexOf('// ===== Teaching game (logic)');return h.slice(a,h.indexOf('// ===== Teaching game (end logic)',a));})();
eval(scriptOf('engine-src')+'\n'+logic+'\nglobalThis.E={genMoves,place,resolutions,finish,clone,newState,teachMoves,teachDet,teachGray,TEACH_IDS,teachHits,teachPlan};');
let seed=1;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const PT=[];const LIMIT=10,MAXP=70;
function game(kind){let s=E.newState(0);const done=new Set(),deferred=new Set();let target='place',onT=0,plies=0,grayWon=false,missed=0,full=false;
  const open=()=>E.TEACH_IDS.filter(id=>!done.has(id)&&!deferred.has(id));
  while(plies<MAXP){
    // player
    const ms=E.teachMoves(s);const hits=ms.filter(m=>E.teachDet(target,s,m.cell,m.cat,m.t,m.R,m.ev));
    let m;const p=kind==='good'?0.9:kind==='ok'?0.5:kind==='random'?0:0.25;
    const req=missed>=4&&hits.length;let plan=null;
    if(!hits.length&&onT>=2&&['two','win','mixed','grad'].includes(target)){const t0=Date.now();plan=E.teachPlan(s,target,rnd);PT.push(Date.now()-t0);}
    if(plan)m=ms.find(x=>x.cell===plan.cell&&x.cat===plan.cat);
    else if(hits.length&&(req||rnd()<p))m=hits[(rnd()*hits.length)|0];else{const nonwin=ms.filter(x=>!x.R.win||target==='win');m=(nonwin.length?nonwin:ms)[(rnd()*(nonwin.length?nonwin:ms).length)|0];}
    if(hits.length&&!hits.includes(m))missed++;
    const opts=m.R.opts;let opt=m.R.win?null:opts.length?opts[(rnd()*opts.length)|0]:null;
    if(opt&&opt.kind==='one')full=true;
    for(const id of open())if(E.teachDet(id,s,m.cell,m.cat,m.t,m.R,m.ev,opt))done.add(id);
    s=E.finish(m.t,m.R,opt);plies++;
    if(s.winner===0)break;
    if(done.has(target)||++onT>LIMIT){if(!done.has(target))deferred.add(target);onT=0;missed=0;target=open()[0]||'win';}
    // gray
    const g=E.teachGray(s,target,open(),rnd);if(!g){break;}
    if(g.opt&&g.opt.kind==='one')full=true;
    s=g.s;plies++;if(s.winner===1){grayWon=true;break;}
    if(open().length&&target!==open()[0]&&done.has(target)){target=open()[0];onT=0;}
  }
  return {won:s.winner===0,grayWon,plies,deferred:[...deferred],missing:E.TEACH_IDS.filter(id=>!done.has(id)),full};}
const N=+process.argv[2]||200,kinds=(process.argv[3]||'good,ok,poor,random').split(',');const t0=Date.now();
for(const k of kinds){const st={won:0,gray:0,pl:[],miss:{},full:0};
  for(let i=0;i<N;i++){const r=game(k);if(r.won)st.won++;if(r.grayWon)st.gray++;st.pl.push(r.plies);if(r.full)st.full++;for(const x of r.missing)st.miss[x]=(st.miss[x]||0)+1;}
  st.pl.sort((a,b)=>a-b);console.log(k,'won',st.won+'/'+N,'grayWon',st.gray,'player moves median',st.pl[N>>1]/2,'p90',st.pl[(N*.9)|0]/2,'full',st.full,'missing',JSON.stringify(st.miss));}
PT.sort((a,b)=>a-b);console.log('plans',PT.length,'median ms',PT[PT.length>>1],'max',PT[PT.length-1]);console.log('ms/game',((Date.now()-t0)/N/kinds.length).toFixed(0));
