#!/usr/bin/env python3
"""Move one fiction between leaves. Usage: move_fiction.py <fiction-id> <old-leaf> <new-leaf> <rationale-file>"""
import json,sys,re,os,glob,shutil,yaml
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
wid,old,new,rat=sys.argv[1:5]; rationale=open(rat,encoding='utf-8').read().strip()
gdir={os.path.basename(os.path.dirname(f)):os.path.dirname(f) for f in glob.glob('taxonomy/speculative-fiction/**/genre.yaml',recursive=True)}
s=open('index.html',encoding='utf-8').read(); m=re.search(r'const nodes=(.*)\n',s); nodes,end=json.JSONDecoder().raw_decode(m.group(1)); by={n['id']:n for n in nodes}
def path(i):
    q=[]
    while i: q.append(by[i].get('label') or by[i]['id']); i=by[i].get('parent')
    return ' > '.join(reversed(q))
walk=path(new); assert not by[new].get('children'), 'new leaf has children'
assert len(by[new].get('works') or [])<9, 'new leaf at nine'
p=glob.glob(f'taxonomy/speculative-fiction/**/works/{wid}.yaml',recursive=True); assert len(p)==1; p=p[0]
d=yaml.safe_load(open(p)); assert d['canonical_genre']==old, d['canonical_genre']
d['canonical_genre']=new; d['placement_walk']=walk; d['placement_rationale']=rationale
d.setdefault('placement_history',[]).append({'date':'2026-12-27','from':old,'to':new,'reason':rationale.split('\n')[0][:400],'source':'curator request, dragon audit of Fantasy realms (phonemsg-01MAVYRNT195GQ71Y89VFG8YA8)'})
yaml.safe_dump(d,open(p,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
nd=gdir[new]; os.makedirs(nd+'/works',exist_ok=True); shutil.move(p,f'{nd}/works/{wid}.yaml')
for leaf,drop in ((old,True),(new,False)):
    fp=gdir[leaf]+'/genre.yaml'; g=open(fp,encoding='utf-8').read()
    if drop:
        g2=re.sub(rf'^- {re.escape(wid)}\n','',g,count=1,flags=re.M); assert g2!=g, 'not in old works list'; g=g2
    else:
        if re.search(r'^works: \[\]$',g,re.M): g=re.sub(r'^works: \[\]$',f'works:\n- {wid}',g,flags=re.M)
        else:
            mm=re.search(r'^works:\n((?:- .*\n)+)',g,re.M); assert mm; g=g[:mm.end()]+f'- {wid}\n'+g[mm.end():]
    open(fp,'w',encoding='utf-8').write(g)
slug=lambda t: re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',t.lower())).strip('-')
ow=by[old]['works']; idx=[i for i,w in enumerate(ow) if (w.get('id') or slug(w.get('title')))==wid]
assert len(idx)==1, idx
w=ow.pop(idx[0]); w['canonical_genre']=new
w['placement_note']=walk+'. '+rationale
by[new].setdefault('works',[]).append(w)
s=s[:m.start(1)]+json.dumps(nodes,ensure_ascii=False,separators=(',',':'))+m.group(1)[end:]+s[m.end(1):]
open('index.html','w',encoding='utf-8').write(s)
print('moved',wid,old,'->',new,'| old now',len(by[old]['works']),'new now',len(by[new]['works']))
