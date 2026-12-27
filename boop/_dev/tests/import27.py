# Merges the lab's results into the app: engine stats per family (cells27.json) and verified puzzles (from verify27.js).
# Usage: python3 import27.py boop.html cells27.json puzzles27.verified.json
import json,sys
p,cf,pf=sys.argv[1:4];h=open(p,encoding='utf-8').read()
C=json.load(open(cf));P=json.load(open(pf))
def upd(name):
    global h
    i=h.find('const '+name+'=');a=h.find('[',i);b=h.find('];',i)+1;L=json.loads(h[a:b]);n=0
    for f in L:
        if f['id'] in C:f['engine']={k:C[f['id']][k] for k in ('appears','decides','share')};n+=1
    h=h[:a]+json.dumps(L,ensure_ascii=False)+h[b:];return n
print('families with stats',upd('FAMILIES'),'rare',upd('PATTERN_LABELS'))
def span(key):
    i=h.find('"'+key+'":[')
    if i<0:return None
    k=h.find('[',i);d=0;e=k
    while True:
        if h[e]=='[':d+=1
        elif h[e]==']':
            d-=1
            if d==0:break
        e+=1
    return k,e+1
for key,arr in P.items():
    sp=span(key)
    if not sp:print('no set',key);continue
    cur=json.loads(h[sp[0]:sp[1]]);have={x['b']+x['p'] for x in cur};add=[x for x in arr if x['b']+x['p'] not in have]
    h=h[:sp[0]]+json.dumps(cur+add,separators=(',',':'))+h[sp[1]:];print(key,len(cur),'+',len(add))
open(p,'w',encoding='utf-8').write(h)
