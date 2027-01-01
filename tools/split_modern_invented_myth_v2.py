#!/usr/bin/env python3
"""Replace the two-way Modern invented myth split with the curator-approved four-way (2026-01-01 22:04)."""
import json,re,os,glob,shutil,yaml
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
P='taxonomy/speculative-fiction/fantasy/real-earth-fantasy/contemporary-fantasy/contemporary-mythic-fantasy/modern-invented-myth'
OLD=['invented-god-wars','invented-god-reckonings']
NEW=[
 ('modern-mix-gods','Modern mix gods','1172-modern-mix-gods.webp',
  "Contemporary mythic fantasy where the powers of many traditions are still here in the modern world, mixed together and living alongside us: immigrant gods kept alive by belief and scrapping with the new gods of media, a pantheon behind a hidden society of hunters, the last mythic creatures bound by a pact. The mix is the engine - old powers from different traditions sharing one modern world. Not Gods as mortals (the gods are reborn as people), not Modern god games (mortals are pulled into a contest), not New poetic mythologies (a private, lyrical myth rather than a pantheon at large)."),
 ('gods-as-mortals','Gods as mortals','1173-gods-as-mortals.webp',
  "Contemporary mythic fantasy where the gods are people: reborn into human bodies, or once human and now something else, living ordinary lives with mythic weight and old quarrels on their backs. Being a god in a mortal life is the engine. Not Modern mix gods (the powers are still gods at large), not Modern god games (the human is a god, not a pawn)."),
 ('modern-god-games','Modern god games','1174-modern-god-games.webp',
  "Contemporary mythic fantasy where mortals are pulled into a contest between powers and have to learn the rules and pick a side: a war of gods played through two people in their shops, a bargain that puts three teenagers on the board. The game and the choosing are the engine. Not Gods as mortals (the humans are not gods), not Modern mix gods (the pantheon at large is not the subject)."),
 ('new-poetic-mythologies','New poetic mythologies','1175-new-poetic-mythologies.webp',
  "Contemporary mythic fantasy built on an author's own mythic vision rather than a pantheon at large: the spirits of a desert and the art that sees them, an invented faith and its judgment of the dead, a dark force woken by rock and blood. Private, lyrical, often elegiac myth. Not Modern mix gods (no pantheon of many traditions), not Modern god games (nobody is playing for sides)."),
]
MAP={'modern-mix-gods':['american-gods','dark-hunter-universe','ben-garston'],
     'gods-as-mortals':['godly-heathens','the-book-of-all-hours'],
     'modern-god-games':['night-for-day','the-book-of-love'],
     'new-poetic-mythologies':['the-wood-wife','the-necessary-beggar','the-armageddon-rag']}
APPR='phonemsg-01MB9H3S8RVCJSZJXATY2B1CJ0'; PROP='agentmsg-01MB9F3QYB77J9YR1SHYDH437K'
CHANGE=("Curator Approved 2026-01-01 22:04 (%s) of the four-way split served at %s, replacing the two-way split of the same evening: Modern invented myth divided into "
 "Modern mix gods (the powers of many traditions living mixed into the modern world), Gods as mortals (the gods reborn as people), Modern god games (mortals pulled into a contest between powers) "
 "and New poetic mythologies (an author's own private mythic vision). The names are the curator's own, from his own reading of the ten.")%(APPR,PROP)
s=open('index.html',encoding='utf-8').read(); m=re.search(r'const nodes=(.*)\n',s); nodes,end=json.JSONDecoder().raw_decode(m.group(1)); by={n['id']:n for n in nodes}
def path(i):
    q=[]
    while i: q.append(by[i].get('label') or by[i]['id']); i=by[i].get('parent')
    return ' > '.join(reversed(q))
par=by['modern-invented-myth']
assert par['children']==OLD, par['children']
# gather works from the two old children
byw={}
for c in OLD:
    for w in by[c]['works']: byw[w.get('id') or re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',w['title'].lower().replace("'",''))).strip('-')]=w
assert set(byw)==set(sum(MAP.values(),[])), sorted(byw)
# remove old nodes from the index now; their directories are cleaned up after the works move
for c in OLD:
    nodes.remove(by[c]); del by[c]
i=nodes.index(par)
for k,(leaf,label,img,definition) in enumerate(NEW):
    src=f'/workspace/sff-intake-continuation/{img}'; assert os.path.exists(src), src
    shutil.copyfile(src,img)
    d=f'{P}/{leaf}'; os.makedirs(d+'/works',exist_ok=True); shutil.copyfile(img,f'{d}/{img}')
    yaml.safe_dump({'id':leaf,'label':label,'parent':'modern-invented-myth','children':[],'image':img,'definition':definition,'status':'accepted','works':[],
        'approval':{'date':'2026-01-01','proposal':PROP,'approval':APPR},
        'history':[{'date':'2026-01-01','change':CHANGE,'source_message':APPR,'proposal_message':PROP}]},open(f'{d}/genre.yaml','w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
    node={'id':leaf,'label':label,'parent':'modern-invented-myth','children':[],'image':img,'definition':definition,'status':'accepted','works':[]}
    nodes.insert(i+1+k,node); by[leaf]=node
par['children']=[n[0] for n in NEW]; par['works']=[]
par['definition']=re.sub(r' Umbrella divided by.*$','',par['definition']).rstrip()+' Umbrella divided into four by what the invented myth is made of: Modern mix gods (many traditions mixed into the modern world), Gods as mortals (the gods reborn as people), Modern god games (mortals pulled into a contest between powers) and New poetic mythologies (an author''s own private mythic vision).'
par.setdefault('history',[]).append({'date':'2026-01-01','change':CHANGE,'source_message':APPR,'proposal_message':PROP})
for leaf,works in MAP.items():
    for wid in works:
        p=glob.glob(f'taxonomy/speculative-fiction/**/works/{wid}.yaml',recursive=True); assert len(p)==1,(wid,p); p=p[0]
        d=yaml.safe_load(open(p)); old=d['canonical_genre']
        d['canonical_genre']=leaf; d['placement_walk']=path(leaf)
        d.setdefault('placement_history',[]).append({'date':'2026-01-01','from':old,'to':leaf,
            'reason':'Modern invented myth re-split four ways on the curator''s approval: the fiction belongs to '+leaf,'source_message':APPR})
        yaml.safe_dump(d,open(p,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
        shutil.move(p,f'{P}/{leaf}/works/{wid}.yaml')
        w=byw[wid]; w['canonical_genre']=leaf
        note=w.get('placement_note') or ''
        w['placement_note']=path(leaf)+('. '+note.split('. ',1)[1] if '. ' in note else '')
        by[leaf]['works'].append(w)
# clean up the two retired leaves: their works have moved out, so only portraits and genre.yaml remain
for c in OLD:
    shutil.rmtree(f'{P}/{c}',ignore_errors=True)
for f in ('1170-invented-god-wars.webp','1171-invented-god-reckonings.webp'):
    if os.path.exists(f): os.remove(f)
gpath=f'{P}/genre.yaml'
g=yaml.safe_load(open(gpath,encoding='utf-8'))
g['children']=par['children']; g['works']=None; g['definition']=par['definition']
g.setdefault('history',[]).append({'date':'2026-01-01','change':CHANGE,'source_message':APPR,'proposal_message':PROP})
yaml.safe_dump(g,open(gpath,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
s=s[:m.start(1)]+json.dumps(nodes,ensure_ascii=False,separators=(',',':'))+m.group(1)[end:]+s[m.end(1):]
open('index.html','w',encoding='utf-8').write(s)
print('four-way done', {k:len(by[k]['works']) for k in MAP})
