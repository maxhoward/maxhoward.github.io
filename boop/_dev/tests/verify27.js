// Checks every mined puzzle against the app's own code before it goes in: an attack puzzle must be a forced win in 2 whose
// winning moves all belong to its family; a defense puzzle must face a Gray forced win of that family, and its saving moves must save.
// Usage: node verify27.js puzzles27.json out.json [boop.html]
const fs=require('fs'),path=require('path');const [,,inp,outp,html]=process.argv;
require('child_process').execFileSync('node',[path.join(__dirname,'mkmod.js'),html||path.join(__dirname,'..','boop-27.html')]);
const A=require(path.join(__dirname,'appmod.js'));const T={'.':0,k:1,C:2,x:-1,X:-2};
const pz=x=>{const s=A.newState(0);s.b=Int8Array.from([...x.b].map(c=>T[c]));const q=x.p.split(',').map(Number);s.pool=[[q[0],q[1]],[q[2],q[3]]];return s;};
const P=JSON.parse(fs.readFileSync(inp,'utf8'));const out={},rep={};
for(const [key,arr] of Object.entries(P)){const id=key.slice(3),def=key.startsWith('fd-');out[key]=[];let bad=0;
  for(const x of arr){try{A.setDeadline(Date.now()+5000);const s=pz(x);if(A.genMoves(s).some(w=>w.win)){bad++;continue;}let ok;
    if(!def){const ws=A.allForcedG(s,2,'win');const keys=new Set(ws.map(A.mkey));ok=ws.length>0&&x.sol.length===ws.length&&x.sol.every(k=>keys.has(k))&&ws.every(m=>A.patternsOf(s,m)[0]===id);}
    else{const pass=A.clone(s);pass.turn=1;const G=A.mirror(pass);const gw=A.allForcedG(G,2,'win');
      const saves=m=>{if(m.win)return true;const Q=A.mirror(m.s);return !A.genMoves(Q).some(w=>w.win)&&!A.forcedG(Q,2,'win');};
      const good=A.genMoves(s).filter(saves).map(A.mkey);ok=gw.length>0&&gw.every(m=>A.patternsOf(G,m)[0]===id)&&good.length>0&&good.length===x.sol.length&&x.sol.every(k=>good.includes(k));}
    if(ok)out[key].push(x);else bad++;}catch(e){bad++;}}
  A.setDeadline(Infinity);rep[key]={in:arr.length,kept:out[key].length,dropped:bad};}
fs.writeFileSync(outp,JSON.stringify(out));console.log(JSON.stringify(rep,null,1));
