// Wins in 3 = threat + bridge + pattern. win3Of(s,m1): s with you (orange) to move, m1 the first move of a forced win in 3.
module.exports=E=>{const {genMoves,forcedG,clone,patternsOf,CP,place}=E;
  return function win3Of(s,m1){const me=s.turn,gr=1-me;const t=clone(m1.s);t.turn=me;const W=new Set(genMoves(t).filter(w=>w.win).map(w=>w.cell));
    const p1=patternsOf(s,m1);const threat=!W.size?'quiet':p1.some(k=>/^(open|semi)-/.test(k))?'pair':p1.some(k=>k==='split-pair'||k==='two-gaps')?'gap':'boop';
    const R=W.size?genMoves(m1.s).filter(r=>!genMoves(r.s).some(w=>w.win)):genMoves(m1.s);const tally={},pats={};let n=0;
    for(const r of R){E.setDeadline(Infinity);const f=forcedG(r.s,2,'win');if(!f||f.win)continue;n++;
      const ps=patternsOf(r.s,f).filter(k=>k!=='zugzwang');const main=ps.find(k=>/^(open|semi)-/.test(k))||ps[0]||null;
      const fm=place(r.s,f.cell,!!f.cat).moves,c=CP.classify(r.s,f);
      const b=fm.some(([x])=>x===r.cell)?'boop-blocker':c&&c.walls.includes(r.cell)?'blocker-wall':m1.s.pool[gr][1]>0&&r.s.pool[gr][1]===0&&main&&/-disarmed$/.test(main)?'disarm':'elsewhere';
      tally[b]=(tally[b]||0)+1;if(main)pats[main]=(pats[main]||0)+1;}
    if(!n)return null;const PRI=['boop-blocker','blocker-wall','disarm','elsewhere'];
    const bridge=Object.entries(tally).sort((a,b)=>b[1]-a[1]||PRI.indexOf(a[0])-PRI.indexOf(b[0]))[0][0];
    const pt=Object.entries(pats).sort((a,b)=>b[1]-a[1])[0];return {threat,bridge,pattern:pt?pt[0]:null,replies:n,tally};};};
