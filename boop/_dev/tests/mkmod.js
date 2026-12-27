// Builds a Node module from the app's own code (engine + classifiers), so research uses exactly what ships.
const fs=require('fs'),path=require('path');const h=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','..','index.html'),'utf8');
const scriptOf=id=>{const i=h.indexOf(`<script id="${id}">`);return h.slice(h.indexOf('>',i)+1,h.indexOf('</script>',i));};
const i0=h.indexOf('const MAIN_SRC=');const main=h.slice(h.lastIndexOf('<script>',i0)+8,h.indexOf('</script>',i0));
const sec=(a,b)=>{const i=main.indexOf('\n'+a),j=main.indexOf(b,i+1+a.length);return i>=0&&j>i?main.slice(i+1,j):'';};
const code=scriptOf('engine-src')+'\n'+sec('const FILES=','const sqi=')+'\n'+sec('const mkey=','\n')+'\n'+sec('// ===== Shape library =====','// ===== Shapes tab =====')+
 '\nmodule.exports={threatsOf:typeof threatsOf!=="undefined"?threatsOf:null,partnerOf:typeof partnerOf!=="undefined"?partnerOf:null,win3Of:typeof win3Of!=="undefined"?win3Of:null,W3_BRIDGES:typeof W3_BRIDGES!=="undefined"?W3_BRIDGES:null,W3_FIRST:typeof W3_FIRST!=="undefined"?W3_FIRST:null,genMoves,allForcedG,forcedG,mirror,clone,newState,patternsOf,CP,CL,place,nm,mkey,FAMILIES,PATTERN_LABELS,setDeadline:v=>{DEADLINE=v;},TIMEOUT};';
fs.writeFileSync(path.join(__dirname,'appmod.js'),code);console.log('appmod.js',code.length);
