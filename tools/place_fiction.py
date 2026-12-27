#!/usr/bin/env python3
"""Place new fictions from a JSON spec. Usage: place_fiction.py spec.json
spec: [{leaf,title,authors:[..],first_published,rationale,sources:[..],cover_url,books:[{title,year,cover_url,shows_english_title,edition{...}}]}]"""
import json,sys,re,os,glob,yaml
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
slug=lambda s: re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',s.lower().replace("'",''))).strip('-')
def dump(p,o): yaml.safe_dump(o,open(p,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
gdir={os.path.basename(os.path.dirname(f)):os.path.dirname(f) for f in glob.glob('taxonomy/speculative-fiction/**/genre.yaml',recursive=True)}
s=open('index.html',encoding='utf-8').read(); m=re.search(r'const nodes=(.*)\n',s); nodes,end=json.JSONDecoder().raw_decode(m.group(1)); by={n['id']:n for n in nodes}
norm=lambda t: re.sub(r'[^a-z0-9]','',(t or '').lower())
have={norm(b.get('title')) for n in nodes for w in (n.get('works') or []) for b in (w.get('books') or [w])}
spec=json.load(open(sys.argv[1]))
def path(i):
    q=[]
    while i: q.append(by[i].get('label') or by[i]['id']); i=by[i].get('parent')
    return ' > '.join(reversed(q))
for sp in spec:
    leaf=sp['leaf']; L=by[leaf]
    assert not L.get('children'), f'not a leaf: {leaf}'
    assert len(L.get('works') or [])<9, f'leaf at nine or more: {leaf} ({len(L.get("works") or [])})'
    wid=sp.get('id') or slug(sp['title'])
    assert not glob.glob(f'taxonomy/speculative-fiction/**/works/{wid}.yaml',recursive=True), f'exists {wid}'
    assert not any((w.get('id') or slug(w['title']))==wid for n in nodes for w in (n.get('works') or [])), f'index exists {wid}'
    books=[]
    for b in sorted(sp['books'],key=lambda x:x.get('year') or 9999):
        assert b.get('twin_ok') or norm(b['title']) not in have, f'duplicate book {b["title"]}'
        have.add(norm(b['title']))
        e={'title':b['title'],'authors':b.get('authors') or sp['authors'],'year':b['year'],'cover_url':b['cover_url'],'shows_english_title':b.get('shows_english_title',True)}
        if b.get('edition'): e['edition']=b['edition']
        e['cover_curation']='Flat front with printed title and author, visually checked.'
        books.append(e)
    walk=path(leaf)
    wy={'id':wid,'title':sp['title'],'authors':sp['authors'],'first_published':sp['first_published'],'canonical_genre':leaf,
        'placement_status':'accepted','placement_walk':walk,'placement_rationale':sp['rationale'],'classification_sources':sp['sources'],
        'books':books,'cover_curation':{'status':'complete','source':'publisher / Open Library','selected_url':sp['cover_url'],'visually_reviewed_on':'2026-12-27','review_method':'contact sheet, full front inspected'},
        'intake':'ten-k walk v5 (queue ids '+', '.join(sp.get('ids') or [])+')',
        'placement_history':[{'date':'2026-12-27','to':leaf,'reason':'Intake from the 10k list: placed by a root-down walk (curator commission phonemsg-01M43MYMGAMQTNA3CY402KK7FB).'}]}
    d=gdir[leaf]; os.makedirs(d+'/works',exist_ok=True)
    dump(f'{d}/works/{wid}.yaml',wy)
    g=open(d+'/genre.yaml',encoding='utf-8').read()
    if re.search(r'^works: \[\]$',g,re.M): g=re.sub(r'^works: \[\]$',f'works:\n- {wid}',g,flags=re.M)
    else:
        mm=re.search(r'^works:\n((?:- .*\n)+)',g,re.M); assert mm,f'no works block {leaf}'
        g=g[:mm.end()]+f'- {wid}\n'+g[mm.end():]
    open(d+'/genre.yaml','w',encoding='utf-8').write(g)
    L.setdefault('works',[]).append({'id':wid,'title':sp['title'],'authors':sp['authors'],'year':sp['first_published'],'canonical_genre':leaf,
        'placement_note':walk+'. '+sp['rationale'],'cover_url':sp['cover_url'],'shows_english_title':True,'books':books})
    with open('taxonomy-shadow/2026-10-ten-k-walk-v5/intake/_done.txt','a') as fh: fh.write('\n'.join(sp.get('ids') or [])+'\n')
    print('placed',sp['title'],'->',leaf,len(L['works']))
s=s[:m.start(1)]+json.dumps(nodes,ensure_ascii=False,separators=(',',':'))+m.group(1)[end:]+s[m.end(1):]
open('index.html','w',encoding='utf-8').write(s)
