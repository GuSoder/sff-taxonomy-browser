#!/usr/bin/env python3
"""Split modern-invented-myth into invented-god-wars and invented-god-reckonings (curator approved 2026-01-01)."""
import json,re,os,glob,shutil,yaml
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
P='taxonomy/speculative-fiction/fantasy/real-earth-fantasy/contemporary-fantasy/contemporary-mythic-fantasy'
WARS='invented-god-wars'; RECK='invented-god-reckonings'
WARS_DEF=("Contemporary mythic fantasy in which the invented powers are already contending in the present and the story runs on that fight "
 "and the sides a human has to take: old gods against new ones, a warring pantheon, angels and demons at war over the book of reality. "
 "Not Invented god reckonings (the powers are owed and the book settles a bargain, pact or judgment rather than a battle).")
RECK_DEF=("Contemporary mythic fantasy in which an invented power is owed something and the book settles it: a bargain with old gods and its price, "
 "a pact that binds a creature, a judgment of the dead, a claim on one person or one place. The debt is the engine, not a war between sides. "
 "Not Invented god wars (the powers are already fighting and the human picks a side).")
MAP={WARS:['american-gods','dark-hunter-universe','godly-heathens','night-for-day','the-book-of-all-hours'],
     RECK:['the-book-of-love','the-necessary-beggar','ben-garston','the-armageddon-rag']}
APPR='phonemsg-01MB9E9YYYSE00JK1XXZA4H0MH'; PROP='agentmsg-01MB96AQF7P7H9FJ3NAKXZAQMJ'
CHANGE=("Curator Approved 2026-01-01 (%s) of the served split %s: Modern invented myth divided by what the invented powers are doing in the ordinary present - "
 "making war, or holding someone to what they owe. Both names are the curator's own (Invented god wars / Invented god reckonings), chosen on his instruction "
 "that the names must say invented.")%(APPR,PROP)
s=open('index.html',encoding='utf-8').read(); m=re.search(r'const nodes=(.*)\n',s); nodes,end=json.JSONDecoder().raw_decode(m.group(1)); by={n['id']:n for n in nodes}
def path(i):
    q=[]
    while i: q.append(by[i].get('label') or by[i]['id']); i=by[i].get('parent')
    return ' > '.join(reversed(q))
par=by['modern-invented-myth']; assert not par.get('children'), 'already split'
oldworks=list(par['works']); assert len(oldworks)==9, len(oldworks)
for src,img in (('/workspace/sff-intake-continuation/1170-invented-god-wars.webp','1170-invented-god-wars.webp'),
                ('/workspace/sff-intake-continuation/1171-invented-god-reckonings.webp','1171-invented-god-reckonings.webp')):
    assert os.path.exists(src), src; shutil.copyfile(src,img)
i=nodes.index(par)
for k,(leaf,label,img,definition) in enumerate(((WARS,'Invented god wars','1170-invented-god-wars.webp',WARS_DEF),
                                               (RECK,'Invented god reckonings','1171-invented-god-reckonings.webp',RECK_DEF))):
    d=f'{P}/{leaf}'; os.makedirs(d+'/works',exist_ok=True); shutil.copyfile(img,f'{d}/{img}')
    yaml.safe_dump({'id':leaf,'label':label,'parent':'modern-invented-myth','children':[],'image':img,'definition':definition,'status':'accepted','works':[],
        'approval':{'date':'2026-01-01','proposal':PROP,'approval':APPR},
        'history':[{'date':'2026-01-01','change':CHANGE,'source_message':APPR,'proposal_message':PROP}]},open(f'{d}/genre.yaml','w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
    node={'id':leaf,'label':label,'parent':'modern-invented-myth','children':[],'image':img,'definition':definition,'status':'accepted','works':[]}
    nodes.insert(i+1+k,node); by[leaf]=node
par['children']=[WARS,RECK]; par['works']=[]
par['definition']=par['definition'].rstrip()+' Umbrella divided by what the invented powers are doing in the ordinary present: Invented god wars (the powers are already fighting) and Invented god reckonings (the powers are owed).'
par.setdefault('history',[]).append({'date':'2026-01-01','change':CHANGE,'source_message':APPR,'proposal_message':PROP})
slug=lambda t: re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',t.lower().replace("'",''))).strip('-')
byw={ (w.get('id') or slug(w['title'])): w for w in oldworks }
assert set(byw)==set(MAP[WARS])|set(MAP[RECK]), sorted(byw)
for leaf,works in MAP.items():
    for wid in works:
        p=glob.glob(f'taxonomy/speculative-fiction/**/works/{wid}.yaml',recursive=True); assert len(p)==1,(wid,p); p=p[0]
        d=yaml.safe_load(open(p)); assert d['canonical_genre']=='modern-invented-myth',(wid,d['canonical_genre'])
        d['canonical_genre']=leaf; d['placement_walk']=path(leaf)
        d.setdefault('placement_history',[]).append({'date':'2026-01-01','from':'modern-invented-myth','to':leaf,
            'reason':('Modern invented myth split, curator approved: the powers are already fighting and the human takes a side' if leaf==WARS
                      else 'Modern invented myth split, curator approved: a power is owed and the book settles the debt'),'source_message':APPR})
        yaml.safe_dump(d,open(p,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
        shutil.move(p,f'{P}/{leaf}/works/{wid}.yaml')
        w=byw[wid]; w['canonical_genre']=leaf
        note=w.get('placement_note') or ''
        w['placement_note']=path(leaf)+('. '+note.split('. ',1)[1] if '. ' in note else '')
        by[leaf]['works'].append(w)
gpath=f'{P}/modern-invented-myth/genre.yaml'
g=yaml.safe_load(open(gpath,encoding='utf-8'))
g['children']=[WARS,RECK]; g['works']=None
g['definition']=par['definition']
g.setdefault('history',[]).append({'date':'2026-01-01','change':CHANGE,'source_message':APPR,'proposal_message':PROP})
yaml.safe_dump(g,open(gpath,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
s=s[:m.start(1)]+json.dumps(nodes,ensure_ascii=False,separators=(',',':'))+m.group(1)[end:]+s[m.end(1):]
open('index.html','w',encoding='utf-8').write(s)
print('split done', len(by[WARS]['works']), len(by[RECK]['works']))
