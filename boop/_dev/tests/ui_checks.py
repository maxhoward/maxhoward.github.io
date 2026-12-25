# Release check 2: the key UI flows, in one browser, waiting for conditions rather than fixed pauses.
# Usage: python3 ui_checks.py [boop.html] [--bundle path/to/boop-webapp.zip]
import asyncio,sys,json,os,subprocess,tempfile,zipfile,shutil,time
from playwright.async_api import async_playwright
APP=next((a for a in sys.argv[1:] if a.endswith('.html')),__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','index.html'));URL='file://'+APP
BUNDLE=sys.argv[sys.argv.index('--bundle')+1] if '--bundle' in sys.argv else None
results=[]
def check(name,ok,info=''):results.append((name,bool(ok)));print(('PASS ' if ok else 'FAIL ')+name+(' | '+str(info)[:220] if info else ''),flush=True)
async def fresh(pg,store=None,hash=''):
    await pg.goto(URL+hash);await pg.evaluate("localStorage.clear()")
    await pg.evaluate("(s)=>{localStorage.setItem('boop-tut-done','1');for(const [k,v] of Object.entries(s||{}))localStorage.setItem(k,v)}",store or {})
    await pg.reload();await pg.wait_for_function("typeof FAMILIES!=='undefined'&&document.readyState==='complete'")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        # 1. every tab opens
        await fresh(pg);ok=True
        for t in ['rules','patterns','shapes','drills','play']:
            await pg.evaluate(f"showTab('{t}')");await pg.wait_for_timeout(300)
        check('tabs open without errors',not errs,errs)
        # 2. Tactics
        await pg.evaluate("showTab('shapes')");await pg.wait_for_selector('#fam-lib .cp-cell',state='attached')
        sub=await pg.evaluate("({tabs:[...document.querySelectorAll('#fam-lib [data-tsub]')].map(b=>b.textContent).join('|'),shown:[...document.querySelectorAll('#fam-lib .tsub')].filter(d=>!d.hidden).map(d=>d.dataset.sub)})")
        await pg.click('[data-tsub=win2]');sub['after']=await pg.evaluate("[...document.querySelectorAll('#fam-lib .tsub')].filter(d=>!d.hidden).map(d=>d.dataset.sub)")
        check('Tactics: four subtabs, Basics first, switching works',sub['tabs']=='Basics|Win in 2|Setups|Defense|Win in 3' and sub['shown']==['basics'] and sub['after']==['win2'],sub)
        n=await pg.evaluate("({cells:document.querySelectorAll('#fam-lib .cp-cell').length,blocks:document.querySelectorAll('#fam-lib .blk').length,cards:document.querySelectorAll('#fam-lib .fam-cards .fam-card').length,folds:document.querySelectorAll('#fam-lib .rare-fold').length})")
        check('Tactics: 12 grid cells, 8 blocks, 37 cards, 1 fold, no Snap back',n=={'cells':12,'blocks':8,'cards':37,'folds':1} and not (await pg.evaluate("document.getElementById('fam-lib').innerText.includes('Snap back')")),n)
        await pg.click('[data-fv="level"]');await pg.wait_for_timeout(200);await pg.click('[data-flv="bronze"]');await pg.wait_for_timeout(200)
        lv=await pg.evaluate("({chips:document.querySelectorAll('#fam-lib .lv-chip').length,note:(document.querySelector('#fam-lib .lv-note')||{}).textContent||'',cell:document.querySelector('[data-cp=\"pair-disarmed\"] small').textContent})")
        check('Tactics by level: 8 level chips, a note, cell numbers',lv['chips']==8 and 'Bronze' in lv['note'] and lv['cell'].endswith('%'),lv)
        await pg.click('[data-fv="engine"]');await pg.wait_for_timeout(200)
        await pg.click('#fam-lib [data-cp="door-patch"]');d=await pg.inner_text('#fam-lib .cp-detail .eq')
        check('Tactics: a grid cell opens its card',d.replace('\n',' ').startswith('Corner + Patch'),d)
        await pg.click('#fam-lib .cp-detail [data-fpz="fd-door-patch"]');await pg.wait_for_function("drillKind==='pz-fd-door-patch'")
        check('Tactics: Defend opens the right practice',True)
        # 3. puzzle menu and switch
        g=await pg.evaluate("[...document.querySelectorAll('#drill-kind optgroup')].map(g=>g.label+':'+g.children.length)")
        check('Puzzles: menu groups',g==['Chosen for you:4','One pattern:14','From real games:15','Basics:6'],g)
        await pg.select_option('#drill-kind','fam1:y');await pg.wait_for_timeout(200);await pg.click('#side-pick [data-side=a]');await pg.wait_for_function("drillKind==='pz-fa-y'",timeout=5000)
        check('Puzzles: one pattern + Attack switch',True)
        # 4. hint ladder
        async def ladder(kind):
            await pg.evaluate(f"drillKind='{kind}';newDrill()");await pg.wait_for_function("drill&&drill.def&&!drill.busy");out=[]
            for i in range(8):
                if await pg.evaluate("document.querySelector('#drill-app [data-a=hint]').lastChild.textContent")=='Solution':break
                await pg.click('#drill-app [data-a=hint]');await pg.wait_for_timeout(150);out.append((await pg.inner_text('#drill-app .status')).replace('\n',' '))
            return out,await pg.evaluate("drill.hinted")
        for k,need in [('pz-win2','threat'),('pz-fd-pair-patch','Gray'),('pz-win3','Win in 3')]:
            st,hd=await ladder(k);check(f'Hints: {k}',len(st)>=3 and hd and any(need in x for x in st),' → '.join(st))
        # 5. My puzzles: star and save
        await pg.evaluate("drillKind='pz-win3';newDrill()");await pg.wait_for_selector('#drill-msg .fav-btn');await pg.click('#drill-msg .fav-btn')
        check('My puzzles: star a puzzle',await pg.evaluate("PUZZLE_DATA.mine.length")==1)
        await pg.reload();await pg.wait_for_function("typeof FAMILIES!=='undefined'")
        check('My puzzles: survives a reload',await pg.evaluate("PUZZLE_DATA.mine.length")==1)
        r=await pg.evaluate("[mpFromPosition(newState(0)),mpFromPosition(pzState(PUZZLE_DATA.win2[3]))].map(x=>x?(x.mode||'win in '+x.n):null)")
        check('My puzzles: only real puzzles can be saved',r==[None,'win in 2'],r)
        # 6. ranked placement and the sweep star
        offs=await pg.evaluate("[0,1,2,3].map(g=>nextGrayElo({placed:false,t:0,d:0,s:0},{rating:900,games:g,hist:g?[{r:g===3?1:0}]:[]})-rankTarget({placed:false,t:0,d:0,s:0},900))")
        check('Ranked: placement offsets',offs==[-400,-250,0,250],offs)
        await fresh(pg,{'boop-skill-v1':json.dumps({'rating':1450,'games':20,'hist':[],'nextFirst':0}),'boop-rank-v1':json.dumps({'v':2,'placed':True,'t':3,'d':1,'s':1,'shield':True,'grace':0,'streak':0,'games':20,'last':[],'best':{'t':3,'d':1}})},'#play')
        await pg.evaluate("showTab('play');(()=>{const m=document.querySelector('#play-app .choose-msg');if(m)m.parentNode.querySelector('.btn.small:not(.ghost)').click()})()");await pg.wait_for_timeout(500)
        r=await pg.evaluate("(()=>{const s=newState(0);play.plyLog=[{who:0,s,m:{s}}];const a=play.rank.s;play.recordResult(1);return [a,play.rank.s,!!play.game.sweep]})()")
        check('Ranked: a sweep earns a bonus star',r==[1,3,True],r)
        # 7. review naming and colored swing numbers
        r=await pg.evaluate("""(()=>{const x=PUZZLE_DATA.win3.find(x=>x.sol.length===1);const s=pzState(x);const bad=genMoves(s).find(q=>!q.win&&!x.sol.includes(mkey(q))&&!genMoves(q.s).some(w=>w.win));
          const r=analyzeStep({who:0,s,m:bad,ev:{best:genMoves(s).find(q=>x.sol.includes(mkey(q))),bestV:3,playedV:0}});return [r.mo&&r.mo.kind,r.mo&&r.mo.w3&&!!famById(r.mo.w3.bridge),lossGrade(30),lossGrade(15),lossGrade(6)]})()""")
        check('Review: missed win in 3 named by bridge; swing grades',r==['missed-force3',True,'bl','mi','in'],r)
        # 7b. a review card renders a key moment: tag, pattern name, colored swing number, chips and buttons
        r=await pg.evaluate("""(async()=>{showTab('play');const x=PUZZLE_DATA['fa-pair-patch'].find(x=>x.sol.length===1);const s=pzState(x);
          const bad=genMoves(s).find(q=>!q.win&&!x.sol.includes(mkey(q))&&!genMoves(q.s).some(w=>w.win));const p={who:0,s,m:bad};const ev=evalPly(s,bad);const r=analyzeStep(p);
          play.an={plies:[p],per:[ev],moments:r.mo?[Object.assign({ply:0,num:1},r.mo)]:[],final:bad.s,k:0,pvp:false,concepts:{},keys:[0]};
          play.reviewBox.hidden=false;play.reviewBox.innerHTML='<p class="an-pos"></p><div class="an-info"></div>';await play.anGo(0);
          const box=play.root.querySelector('.an-info');return {name:r.mo&&r.mo.fams&&r.mo.fams.length?famById(r.mo.fams[0]).name:'',kind:r.mo&&r.mo.kind,text:box.innerText.replace(/\\n+/g,' / ').slice(0,240),num:!!box.querySelector('.cmp-delta'),chip:!!box.querySelector('.an-moment .shape-chip'),btns:box.querySelectorAll('button').length};})()""")
        check('Review: key moment card (pattern, number, chip, buttons)',r['kind']=='missed-force' and r['name'] and r['name'] in r['text'] and r['num'] and r['chip'] and r['btns']>=3,r)
        # 7c. tapping the pattern chip opens its Tactics card; tapping outside closes it
        r=await pg.evaluate("""(async()=>{const c=play.root.querySelector('.an-moment [data-famchip]');if(!c)return {chip:false};c.click();await new Promise(r=>setTimeout(r,100));
          const m=document.getElementById('fam-modal');const ok=!!m&&!!m.querySelector('.fam-card')&&!!m.querySelector('[data-flesson]');if(m)m.click();await new Promise(r=>setTimeout(r,50));return {chip:true,id:c.dataset.famchip,open:ok,closed:!document.getElementById('fam-modal')};})()""")
        check('Review: pattern chip opens its card with a Lesson button, and closes',r.get('chip') and r.get('open') and r.get('closed'),r)
        # 7d. Alpha second opinion in a review
        r=await pg.evaluate("""(async()=>{const b=play.root.querySelector('.an-info [data-an-act=alpha]');if(!b)return {btn:false};b.click();
          for(let i=0;i<200;i++){await new Promise(r=>setTimeout(r,100));const t=play.root.querySelector('.an-info .an-line').innerText;if(/Alpha (agrees|prefers|likes)/.test(t))return {btn:true,text:t.slice(0,160),mark:!!document.querySelector('.cell.m-alpha')};}
          return {btn:true,text:play.root.querySelector('.an-info .an-line').innerText};})()""")
        check('Review: Alpha gives a second opinion and marks its move',r.get('btn') and 'Alpha' in r.get('text','') and r.get('mark'),r)
        # 7e. today's puzzle: the same pick for a date, a set by weekday, and a solved count
        r=await pg.evaluate("""(async()=>{const a=dailyPick('2026-12-03'),b=dailyPick('2026-12-03'),c=dailyPick('2026-12-06');localStorage.removeItem('boop-daily-v1');
          showTab('drills');drillKind='daily';newDrill();await new Promise(r=>setTimeout(r,300));const msg=drillMsg.innerText;
          return {same:JSON.stringify(a)===JSON.stringify(b),thu:a.set,sun:c.set,ok:a.i>=0,msg:msg.slice(0,80)};})()""")
        check('Today’s puzzle: fixed per date, set by weekday',r['same'] and r['thu']=='both' and r['sun']=='w3-quiet' and r['ok'] and 'Today' in r['msg'],r)
        # 7f. rating chart: tapping the sparkline opens the full history with tier lines and a table
        r=await pg.evaluate("""(async()=>{const k={rating:1000,games:30,hist:Array.from({length:30},(_,i)=>({r:i%3?1:0,b:1000,d:i%3?12:-15,after:900+i*4,t:1760000000000+i*864e5}))};
          showRatingChart(k);const m=document.getElementById('fam-modal');const o={dots:m.querySelectorAll('.rc-svg .pt').length,refs:m.querySelectorAll('.rc-svg .ref').length,rows:m.querySelectorAll('.rc-table tbody tr').length};
          m.querySelector('.rc-svg .hit[data-j="5"]').dispatchEvent(new Event('click'));o.tip=m.querySelector('.rc-tip').innerText;m.click();o.closed=!document.getElementById('fam-modal');
          o.spark=document.querySelector('.spark').getAttribute('role');return o;})()""")
        check('Rating chart: 30 games, tier lines, tooltip, table, closes',r['dots']==30 and r['refs']>=1 and r['rows']==30 and r['tip'].startswith('Game 5') and r['closed'] and r['spark']=='button',r)
        # 7g. Run Gray out of two cats: Gray holds out with a cat each time, then you win
        r=await pg.evaluate("""(async()=>{const i=LESSONS.findIndex(l=>l.title==='Run Gray out of two cats');showTab('patterns');openLesson(i);await new Promise(r=>setTimeout(r,300));
          const cats=[];const go=async n=>{lesson.tray.sel='cat';await lesson.click(sqi(n));for(let k=0;k<100&&lesson.busy;k++)await new Promise(r=>setTimeout(r,100));cats.push(lesson.view.s.pool[1][1]);};
          for(const n of ['a6','b5','e4'])await go(n);const w=genMoves(lesson.view.s).find(m=>m.win);if(w)await go(nm(w.cell));return {cats,done:lesson.done};})()""")
        check('Lesson: Run Gray out of two cats (Gray spends 2, then 1, then loses)',r['cats'][:2]==[1,0] and r['done'],r)
        # 7h. a finished game's review is saved beside it and reused when the game is reopened
        r=await pg.evaluate("""(async()=>{showTab('play');let s=newState(0);const plies=[];
          while(s.winner<0&&plies.length<60){const m=chooseCfg(clone(s),cfgFor(2));const mm=genMoves(s).find(x=>x.cell===m.cell&&x.cat===m.cat&&mkey(x)===mkey(m))||genMoves(s).find(x=>x.cell===m.cell&&x.cat===m.cat);plies.push({who:s.turn,s:clone(s),m:mm});s=mm.s;}
          const an=await analyzeGame(plies);play.keepSummary(an.steps,{id:-1,uid:'chk-rv',pl:plies,pvp:false,meta:{uid:'chk-rv',rated:false,result:1,first:0}});
          const back=savedReview('chk-rv',plies);const same=!!back&&assembleMoments(plies,back).map(m=>m.kind+m.ply).join()===assembleMoments(plies,an.steps).map(m=>m.kind+m.ply).join()
            &&back.every((st,i)=>(st.ev&&st.ev.best&&mkey(st.ev.best))===(an.steps[i].ev&&an.steps[i].ev.best&&mkey(an.steps[i].ev.best)));
          const gi=loadGames().findIndex(x=>x.uid==='chk-rv');const t1=performance.now();play.openPast(gi);
          for(let k=0;k<100&&!(play.an&&play.an.plies);k++)await new Promise(r=>setTimeout(r,50));
          return {same,fast:performance.now()-t1<2000,kb:Math.round(localStorage.getItem('boop-reviews-v1').length/1024)};})()""")
        check('Review saved with the game and reused on reopen',r['same'] and r['fast'],r)
        # 7i. game notation: round trips (with graduation choices and set-up starts), old records convert, bad input names the move
        r=await pg.evaluate("""(()=>{let seed=11;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;let ok=0;
          for(let g=0;g<120;g++){let s=newState(g%2);const pl=[];while(s.winner<0&&pl.length<150){const ms=genMoves(s);const w=ms.find(m=>m.win);const m=w&&rnd()<.5?w:ms[Math.floor(rnd()*ms.length)];pl.push({who:s.turn,s:clone(s),m});s=m.s;}
            const d=decodeGame(gameNote(pl)),t=decodeGame(gameNote(pl)[0]+gameNoteText(pl));if(!d.error&&!t.error&&d.plies.length===pl.length&&d.plies.every((q,i)=>mkey(q.m)===mkey(pl[i].m)))ok++;}
          const st=pzState(PUZZLE_DATA.win3[0]),m=genMoves(st)[3],d2=decodeGame(gameNote([{who:st.turn,s:st,m}]));
          let s=newState(0);const pl=[];for(let k=0;k<12;k++){const m=genMoves(s)[k*3%genMoves(s).length];pl.push({who:s.turn,s:clone(s),m});s=m.s;}
          const keep=loadGames();saveGames([{uid:'old-n',t:1,result:1,first:0,mv:pl.map(p=>[p.m.cell,p.m.cat?1:0,...(p.m.opt?p.m.opt.cells:[])])}]);const n=migrateGameNotes();const x=loadGames()[0];saveGames(keep);
          return {ok,setup:!d2.error&&mkey(d2.plies[0].m)===mkey(m),migrated:n===1&&typeof x.mv==='string'&&replayGame(x).plies.every((q,i)=>mkey(q.m)===mkey(pl[i].m)),err:decodeGame('oc3c3').error};})()""")
        check('Game notation: 120 round trips, set-up start, old games convert, errors name the move',r['ok']==120 and r['setup'] and r['migrated'] and r['err'].startswith('Move 2'),r)
        # 7j. pattern cards tell Gray's answer: three frames, tap a frame to play it, Play runs the story, works in the pop-up too
        r=await pg.evaluate("""(async()=>{showTab('shapes');FP.cpSel='pair-patch';renderFamilies();await new Promise(r=>setTimeout(r,100));
          const st=document.querySelectorAll('#fam-lib .story');const el=document.querySelector('.cp-detail .story');el.querySelector('[data-sf="2"]').click();
          await new Promise(r=>setTimeout(r,2200));const cap=el.querySelector('.st-cap').textContent,wins=el.querySelectorAll('[data-sf="2"] .st-win').length;
          showFamCard('both-push');await new Promise(r=>setTimeout(r,100));const m=document.getElementById('fam-modal');m.querySelector('[data-sf="1"]').click();await new Promise(r=>setTimeout(r,2200));
          const mcap=m.querySelector('.st-cap').textContent;closeFamModal();return {n:st.length,cap,wins,mcap};})()""")
        check('Pattern cards: Gray’s answer without and with the key piece',r['n']>=5 and 'patch' in r['cap'] and r['wins']>=1 and 'still wins' in r['mcap'],r)
        # 7k. lessons: tactic names open their animated card; a lesson never links its own pattern before it's solved
        r=await pg.evaluate("""(async()=>{showTab('patterns');const i=LESSONS.findIndex(l=>l.title==='Three ways past the push');openLesson(i);const s=document.querySelector('#lesson-intro .term-link');
          if(!s)return {link:false};s.click();await new Promise(r=>setTimeout(r,200));const m=document.getElementById('fam-modal');const ok=!!m&&!!m.querySelector('.story');closeFamModal();
          const own=LESSONS.filter(L=>L.fam&&L.mode!=='intro').every(L=>{openLesson(LESSONS.indexOf(L));return ![...document.querySelectorAll('#lesson-intro .term-link')].some(x=>x.dataset.famchip===L.fam);});
          return {link:true,id:s.dataset.famchip,ok,own};})()""")
        check('Lessons: tactic names open their card; no spoiler of the lesson’s own pattern',r.get('link') and r.get('ok') and r.get('own'),r)
        # 7l. discovery lessons: a try lesson shows Gray's answer; a single threat is turned back; the name waits until solved
        r=await pg.evaluate("""(async()=>{showTab('patterns');const w=ms=>new Promise(r=>setTimeout(r,ms));const i=LESSONS.findIndex(l=>l.title==='Two threats, one push');openLesson(i);await w(200);
          lesson.tray.sel='cat';await lesson.click(sqi('a4'));const asked=lesson.tryPredict;await lesson.click(lesson.tryR[0].cell);for(let k=0;k<60&&!lesson.done;k++)await w(100);
          const done=lesson.done,after=lesson.explainEl.innerText.includes('pushed');const j=LESSONS.findIndex(l=>l.title==='Add a patch');openLesson(j);await w(100);
          const hidden=document.getElementById('lesson-shape').hidden;return {asked,done,after,hidden};})()""")
        check('Discovery lessons: predict Gray’s push, see it, name held back',r['asked'] and r['done'] and r['after'] and r['hidden'],r)
        # 7l2. a try lesson says it's done, counts as solved, and auto-advances
        r=await pg.evaluate("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));try{localStorage.setItem('boop-autonext','1');}catch(e){}
          const i=LESSONS.findIndex(l=>l.title==='Make a threat');openLesson(i);await w(200);
          const t=clone(lesson.view.s);t.turn=0;const m=genMoves(t).find(x=>{const u=clone(x.s);u.turn=0;return !x.win&&new Set(genMoves(u).filter(y=>y.win).map(y=>y.cell)).size===1;});
          lesson.tray.sel=m.cat?'cat':'kit';await lesson.click(m.cell);const asked=lesson.tryPredict;if(asked)await lesson.click(lesson.tryR[0].cell);for(let k=0;k<60&&!lesson.done;k++)await w(100);
          const msg=lesson.statusEl.innerText;for(let k=0;k<40&&curLesson===i;k++)await w(100);const moved=curLesson===i+1;
          try{localStorage.removeItem('boop-autonext');}catch(e){}return {asked,msg,moved,all:LESSONS.filter(l=>l.mode==='try').every(l=>l.predict)};})()""")
        check('Try lessons: all ask for Gray’s answer, say “Lesson done” and auto-advance',r['asked'] and r['all'] and r['msg'].startswith('Lesson done') and r['moved'],r)
        # 7l3. a wrong prediction plays out (Gray there, your win), rewinds, then Gray's real answer; occupied squares are ignored
        r=await pg.evaluate("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));const out=[];
          for(const L of LESSONS.filter(l=>l.mode==='try')){openLesson(LESSONS.indexOf(L));await w(150);
            const t=clone(lesson.view.s);t.turn=0;const thr=s=>{const u=clone(s);u.turn=0;return new Set(genMoves(u).filter(y=>y.win).map(y=>y.cell)).size;};
            const m=genMoves(t).find(x=>!x.win&&thr(x.s)>=L.need);lesson.tray.sel=m.cat?'cat':'kit';await lesson.click(m.cell);
            for(let k=0;k<40&&!lesson.tryPredict;k++)await w(100);const s0=clone(lesson.view.s);
            const occ=s0.b.findIndex(v=>v);await lesson.click(occ);const ignored=lesson.tryPredict&&!lesson.busy;
            const bad=[...Array(36).keys()].find(c=>!s0.b[c]&&genMoves(s0).filter(r=>r.cell===c).every(r=>!r.win&&genMoves(r.s).some(x=>x.win)));
            const said=[];const mo=new MutationObserver(()=>said.push(lesson.statusEl.innerText));mo.observe(lesson.statusEl,{childList:true,subtree:true,characterData:true});
            await lesson.click(bad);for(let k=0;k<80&&!lesson.done;k++)await w(100);mo.disconnect();
            out.push({t:L.title,ignored,showed:said.some(x=>x.includes('doesn’t stop it')),real:said.some(x=>x.includes('real answer')),done:lesson.statusEl.innerText.startsWith('Lesson done')});}
          return out;})()""")
        check('Wrong predictions: play out, rewind, then Gray’s answer; occupied taps ignored',all(x['ignored'] and x['showed'] and x['real'] and x['done'] for x in r),r)
        # 7n. 2.9 deeper review: Quick fills in every move, is saved with the game, and Go deeper upgrades it
        r=await pg.evaluate("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));SETTINGS.review='quick';showTab('play');let s=newState(0);const plies=[];
          while(s.winner<0&&plies.length<12){const m=chooseCfg(clone(s),cfgFor(s.turn===0?3:6));const mm=genMoves(s).find(x=>mkey(x)===mkey(m));plies.push({who:s.turn,s:clone(s),m:mm});s=mm.s;}
          const an=await analyzeGame(plies);play.keepSummary(an.steps,{id:-1,uid:'chk-deep',pl:plies,pvp:false,meta:{uid:'chk-deep',rated:false,result:1,first:0}});
          play.openPast(loadGames().findIndex(x=>x.uid==='chk-deep'));for(let k=0;k<400&&!(play.an&&play.an.uid==='chk-deep'&&play.reviewBox.querySelector('.rv-deep'));k++)await w(50);
          const line=()=>play.reviewBox.querySelector('.rv-deep').innerText;for(let k=0;k<600&&!/every move/.test(line());k++)await w(100);
          const quick=(savedReview('chk-deep',plies)||[]).every(x=>x.dev&&x.dev.mode==='quick');const bt=play.reviewBox.querySelector('[data-rv=deeper]');
          if(bt)bt.click();for(let k=0;k<1800&&!/Deep review: every/.test(line());k++)await w(100);
          const deeper=(savedReview('chk-deep',plies)||[]).every(x=>x.dev&&x.dev.mode==='deeper');delete SETTINGS.review;
          return {n:plies.length,quick,deeper,line:line()};})()""")
        check('Deeper review: Quick fills in and is saved; Go deeper upgrades it',r['quick'] and r['deeper'],r)
        # 7o. Alpha Max (Practice, SIMD only); a second opinion never reuses a tree, so it gives the same move twice
        r=await pg.evaluate("""(async()=>{const s=newState(0);const a=await Think.move(s,{cfg:LADDER[12]});const m=genMoves(s).find(x=>x.cell===a.cell&&x.cat===a.cat);
          const b=await Think.move(m.s,{cfg:{...LADDER[12],reuse:0}}),c=await Think.move(m.s,{cfg:{...LADDER[12],reuse:0}});Think.cancel();
          return {simd:SIMD_OK,listed:PRACTICE_X.includes(12),label:play.levelLabel(12),same:b.cell===c.cell&&b.cat===c.cat,rankTop:eloToX(4000)};})()""")
        check('Alpha Max: Practice level, same second opinion twice, ranked tops out at Alpha boop',r['simd'] and r['listed'] and r['same'] and r['rankTop']==11 and 'Alpha Max' in r['label'],r)
        # 7p. the speed test opens from Settings and from the #speed link
        await pg.click('#settings-btn');await pg.click('[data-act=speed]');ok1=await pg.evaluate("!!document.querySelector('#speed-dlg[open] [data-sp=run]')")
        await pg.click('[data-sp=close]');await pg.evaluate("location.hash='#speed'");await pg.wait_for_timeout(300);ok2=await pg.evaluate("!!document.querySelector('#speed-dlg[open]')")
        await pg.click('[data-sp=close]');g=await pg.evaluate("(()=>{const d=decodeGame(SPEED_GAME);return d.plies&&d.plies.length})()")
        check('Speed test: opens from Settings and #speed; its game reads as 40 moves',ok1 and ok2 and g==40,[ok1,ok2,g])
        # 7q. 2.9: the deeper review runs during the game (never alongside Gray thinking on your time), so the review is ready at once
        await pg.evaluate("showTab('play')")
        r=await pg.evaluate("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));SETTINGS.review='quick';
          const pr=document.querySelector('[data-mode=practice]')||[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Practice');if(pr)pr.click();await w(300);
          play.levelSel.value='L8';play.levelSel.dispatchEvent(new Event('change'));await w(200);play.newGame(true,true);await w(500);
          let ponderSeen=0,bgSeen=0,both=0;const t0=performance.now();
          for(let k=0;k<40;k++){const s=play.view.s;if(s.winner>=0)break;
            for(let j=0;j<300&&(play.busy||play.view.s.turn!==0);j++){await w(50);if(Ponder.busy())ponderSeen++;if(BgDeep.busy())bgSeen++;if(Ponder.busy()&&BgDeep.busy())both++;}
            if(play.view.s.winner>=0)break;await w(400);if(Ponder.busy())ponderSeen++;if(BgDeep.busy())bgSeen++;if(Ponder.busy()&&BgDeep.busy())both++;
            const S=play.view.s,ms=genMoves(S),one=x=>ms.filter(y=>y.cell===x.cell&&y.cat===x.cat).length===1;let m=chooseCfg(clone(S),cfgFor(4));if(!one(m))m=ms.find(x=>one(x)&&!x.win)||m;   /* a move with no graduation choice: the chooser needs a tap on the board */
            play.tray.sel=m.cat?'cat':'kit';play.warnedCell=m.cell;await play.click(m.cell);await w(100);}
          for(let j=0;j<600&&BgDeep.busy();j++)await w(100);for(let j=0;j<400&&!play.steps.every(Boolean);j++)await w(100);await w(500);
          const n=play.plyLog.length,pre=play.steps.filter(x=>x&&x.dev).length;
          const t1=performance.now();play.review();let txt='';for(let j=0;j<600;j++){const e=play.reviewBox.querySelector('.rv-deep');txt=e?e.innerText:'';if(/every move/.test(txt))break;await w(50);}
          return {n,over:play.view.s.winner,pre,reviewSecs:+((performance.now()-t1)/1000).toFixed(1),txt,ponderSeen,bgSeen,both,mins:+((performance.now()-t0)/60000).toFixed(1)};})()""")
        await pg.evaluate("delete SETTINGS.review")
        check('Deeper review during the game: ready at once, never alongside pondering',r['pre']==r['n'] and r['reviewSecs']<2 and r['both']==0,r)
        # 7r. a missed defense: Gray's step is explained, you keep playing, Gray's win plays out, and the lesson starts over
        r=await pg.evaluate("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));showTab('patterns');openLesson(LESSONS.findIndex(l=>l.title==='Far apart'));await w(200);
          const said=[];const mo=new MutationObserver(()=>said.push(lesson.statusEl.innerText));mo.observe(lesson.statusEl,{childList:true,subtree:true,characterData:true});
          lesson.tray.sel='kit';await lesson.click(sqi('e6'));for(let k=0;k<60&&lesson.busy;k++)await w(100);
          for(let t=0;t<6&&lesson.chase;t++){const s=lesson.view.s;const m=genMoves(s)[0];lesson.tray.sel=m.cat?'cat':'kit';const p=lesson.click(m.cell);await w(50);if(lesson.chooser.querySelector('button'))lesson.chooser.querySelector('button').click();await p;for(let k=0;k<80&&lesson.busy;k++)await w(100);}
          await w(500);mo.disconnect();return {said:[...new Set(said)],chase:lesson.chase,reset:lesson.view.s.b.join()===lesson.start.b.join()};})()""")
        check('Defense lessons: a miss plays out to Gray’s win, then starts over',any('Try anyway' in x for x in r['said']) and any('Starting over' in x for x in r['said']) and r['reset'] and not r['chase'],r)
        # 7m. the background analysis worker (WebAssembly solver) finds a missed win in 2, the same as the page's own solver
        r=await pg.evaluate("""(async()=>{const x=PUZZLE_DATA['fa-pair-patch'].find(x=>x.sol.length===1);const s=pzState(x);
          const bad=genMoves(s).find(q=>!q.win&&!x.sol.includes(mkey(q))&&!genMoves(q.s).some(w=>w.win));const p={who:0,s,m:bad};
          if(!Analyst.available())return {worker:false};const r=await new Promise(res=>{Analyst.add(p,()=>true,res);setTimeout(()=>res(null),20000);});
          const local=analyzeStep(p);return {worker:true,kind:r&&r.mo&&r.mo.kind,err:r&&r.err,local:local.mo&&local.mo.kind,sq:r&&r.mo&&r.mo.squares};})()""")
        check('Analysis worker: WebAssembly solver agrees with the page',r.get('worker') and r.get('kind')=='missed-force' and r.get('kind')==r.get('local') and not r.get('err'),r)
        # 8. pattern stats for a Practice-only player
        games=[{'id':'g%d'%i,'t':1700000000000+i,'rated':False,'friend':False,'result':1,'found':[{'fams':['open-patched']}] if i%2 else [],'held':[] if i%2 else [{'fams':['y']}],'events':[{'k':'missed-force','fams':['patched']}] if i%3==0 else []} for i in range(12)]
        await fresh(pg,{'boop-games-v1':json.dumps(games)});await pg.evaluate("showTab('shapes');setFamSub('win2')");await pg.wait_for_selector('#fam-lib [data-fv=mine]')
        en=await pg.evaluate("!document.querySelector('#fam-lib [data-fv=mine]').disabled");await pg.click('#fam-lib [data-fv=mine]');await pg.wait_for_selector('#fam-lib .fam-scope')
        s=await pg.evaluate("famStats('all').S['pair-patch']");check('Pattern stats: Practice-only player, old family names mapped',en and s['found']==6 and s['missed']==4,s)
        # 9. settings: each reset clears only its own data
        seed={'boop-rank-v1':'{"v":2,"placed":true,"t":3,"d":1,"s":1}','boop-skill-v1':'{"rating":1500,"games":20,"hist":[]}','boop-lessons-v1':'["Reload"]','boop-mypuzzles-v1':'{"fav":[],"saved":[{"x":{}}]}','boop-games-v1':'[{"id":"g"}]'}
        for rid,gone in [('lessons',['boop-lessons-v1']),('rank',['boop-rank-v1','boop-skill-v1']),('mine',['boop-mypuzzles-v1'])]:
            await fresh(pg,seed);base=await pg.evaluate(f"Object.fromEntries({json.dumps(list(seed))}.map(k=>[k,localStorage.getItem(k)]))")
            await pg.click('#settings-btn');await pg.click('.set-parts summary');await pg.click(f'[data-reset={rid}]');await pg.click('.set-confirm .btn.danger');await pg.wait_for_function("document.readyState==='complete'");await pg.wait_for_timeout(600)
            st=await pg.evaluate(f"Object.fromEntries({json.dumps(list(seed))}.map(k=>[k,localStorage.getItem(k)]))");ch=[k for k in seed if st[k]!=base[k]]
            check(f'Settings: reset {rid}',sorted(ch)==sorted(gone),ch)
        # 2.10 rules overlay: arrows, stop marks and tags in the tutorial; the tutorial game turns it on, and nudges placement
        await fresh(pg)
        r=await pg.evaluate("""(async()=>{showTab('rules');const T=tutorial,o={};
          T.load(TUT.findIndex(x=>x.title==='Boop several at once'));T.view.cellsEl.children[sqi('d3')].click();await sleep(250);
          o.arrows=T.view.fxEl.querySelectorAll('.ar').length;o.boop=[...T.view.tagsEl.children].some(t=>t.textContent==='boop!');await sleep(1500);
          T.load(TUT.findIndex(x=>x.title==='Blocked boops'));T.view.cellsEl.children[sqi('c4')].click();await sleep(250);
          o.stop=T.view.fxEl.querySelectorAll('.stop').length;o.noroom=[...T.view.tagsEl.children].some(t=>t.textContent==='no room');await sleep(1500);
          T.load(TUT.findIndex(x=>x.title==='Kittens can’t boop cats'));T.view.cellsEl.children[sqi('c4')].click();await sleep(250);
          o.heavy=[...T.view.tagsEl.children].some(t=>t.textContent==='too heavy');await sleep(1500);
          T.load(TUT.findIndex(x=>x.title==='Graduate a line'));T.view.cellsEl.children[sqi('e3')].click();await sleep(1100);
          o.grad=!!T.view.fxEl.querySelector('.gline');await sleep(1500);
          o.defaultNew=SETTINGS.rules;SETTINGS.rules=false;showTab('play');await sleep(200);o.offInPlay=(play.newGame(false,true),play.view.rulesOn);showTab('rules');
          T.load(TUT.length-1);document.querySelector('[data-t=play]').click();await sleep(300);
          o.tutGame=[play.levelSel.value,play.game.tut,play.view.rulesOn];
          const before=nextGrayElo(play.rank,play.skill);play.tutEnd(true);o.nudge=nextGrayElo(play.rank,play.skill)>before;
          play.chooser.querySelector('[data-r="1"]').click();o.kept=SETTINGS.rules;play.newGame(false,true);o.after=play.view.rulesOn;return o;})()""")
        check('Rules overlay: arrows, stop marks, tags, graduation line; tutorial game; placement nudge',
              r['arrows']==4 and r['boop'] and r['stop']==1 and r['noroom'] and r['heavy'] and r['grad'] and r['offInPlay'] is False
              and r['tutGame']==['L0',True,True] and r['nudge'] and r['kept'] and r['after'],r)
        # 2.10 teaching game: missions check off, Gray answers, hints appear after misses, and it resumes after a reload
        await fresh(pg)
        r=await pg.evaluate("""(async()=>{showTab('rules');const T=teach,o={};await sleep(100);o.start=[T.target,T.view.s.turn];
          T.view.cellsEl.children[sqi('c3')].click();for(let k=0;k<60&&(T.busy||T.view.s.turn!==0);k++)await sleep(100);
          o.after=[[...T.done].join(),T.view.s.turn,T.view.s.b.filter(v=>v<0).length,T.hits.length>0,T.target];
          o.mission=T.q('.tg-mission').textContent;o.checked=T.q('.tg-list .done')?1:0;
          T.missed=4;T.turn();o.req=!!T.req&&T.view.cellsEl.querySelectorAll('.m-guess').length>0;
          const free=[...T.view.s.b].findIndex((v,i)=>!v&&!T.req.some(r=>r.cell===i));T.view.cellsEl.children[free].click();await sleep(50);o.refused=T.view.s.b[free]===0;return o;})()""")
        await pg.reload();await pg.wait_for_function("typeof FAMILIES!=='undefined'&&document.readyState==='complete'")
        r['resumed']=await pg.evaluate("(async()=>{showTab('rules');await sleep(100);return [[...teach.done].join(),teach.view.s.b.filter(v=>v).length];})()")
        check('Teaching game: first mission, Gray sets up the next, hints, required squares, resume',
              r['start']==['place',0] and r['after'][0]=='place' and r['after'][1]==0 and r['after'][2]==1 and r['after'][3] and r['after'][4]=='boop'
              and 'Mission 2 of 11' in r['mission'] and r['checked'] and r['req'] and r['refused'] and r['resumed'][0]=='place' and r['resumed'][1]==2,r)
        await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_function("typeof FAMILIES!=='undefined'")
        newp=await pg.evaluate("SETTINGS.rules")
        await fresh(pg);oldp=await pg.evaluate("SETTINGS.rules")
        check('Rules overlay starts on for a new player, off for an existing one',newp is True and oldp is False,[newp,oldp])
        # 2.11 automatic review: measured speed, not core count
        r=await pg.evaluate("""(()=>{const o={};localStorage.setItem(SPEED_KEY,JSON.stringify({t400:420}));o.fast=weakDevice();localStorage.setItem(SPEED_KEY,JSON.stringify({t400:760}));o.android=weakDevice();
          localStorage.setItem(SPEED_KEY,JSON.stringify({t400:1500}));o.slow=weakDevice();localStorage.removeItem(SPEED_KEY);return o;})()""")
        check('Automatic review: iPhone and Android speeds get Standard, a slow device gets Quick',r=={'fast':False,'android':False,'slow':True},r)
        check('no page errors',not errs,errs)
        # 10. the web-app bundle works offline
        if BUNDLE:
            d=tempfile.mkdtemp();zipfile.ZipFile(BUNDLE).extractall(d);srv=subprocess.Popen([sys.executable,'-m','http.server','8781'],cwd=d,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
            try:
                ctx=await b.new_context();q=await ctx.new_page();await q.goto('http://localhost:8781/index.html');await q.wait_for_function("navigator.serviceWorker&&navigator.serviceWorker.controller",timeout=15000)
                await ctx.set_offline(True);await q.reload();t=await q.title();check('Bundle: loads offline',t=='boop.tool',t)
            finally:srv.terminate();shutil.rmtree(d)
        await b.close()
    bad=[n for n,o in results if not o];print(f'\n{len(results)-len(bad)}/{len(results)} passed'+(f' | FAILED: {bad}' if bad else ''));sys.exit(1 if bad else 0)
asyncio.run(main())
