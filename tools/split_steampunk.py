#!/usr/bin/env python3
"""Split steampunk-realms into airship-fantasy and industrial-steampunk (curator approved 2026-12-27)."""
import json,re,os,glob,shutil,yaml
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
P='taxonomy/speculative-fiction/fantasy/fantasy-realms/sword-and-sorcery/technofantasy'
AIR='airship-fantasy'; IND='industrial-steampunk'
AIR_DEF=("Adventure-forward steampunk fantasy in independent worlds where the airship is the engine: navies, trade, piracy and war in the sky, and the sky-harbours, spires and floating cities the vessels work from. The vessel in the air carries the story. "
 "Not Aerial soldier fantasy (one airborne unit at war, under Military fantasy), not Industrial steampunk (the machine at work on the ground), not Space fantasy (voyages between worlds).")
IND_DEF=("Adventure-forward steampunk fantasy in independent worlds where the machine on the ground is the engine: railways, engines, factories, automata and the industry that powers a state. The machine at work carries the story. "
 "Not Airship fantasy (flight is the engine), not Weird West fantasy or Gaslight fantasy (real-earth period shelves), not Magitech (magic put to work in machines takes Magitech).")
MAP={AIR:['the-cinder-spires','starfinder','the-clockwork-dagger','the-emilie-adventures'],
     IND:['the-incorruptibles','the-half-made-world','a-company-of-heroes','the-books-of-babel','carmer-and-grit']}
APPR='phonemsg-01MAW0141MNSQCCDFH08DNCKS4'; PROP='agentmsg-01MAVZ4SSDMV49YPVM53A9V3EV'
CHANGE=("Curator Approved 2026-12-27 (%s) of the served split %s: Steampunk realms divided by what the steam powers into Airship fantasy and Industrial steampunk. "
 "Both names are the curator's own: Industrial steampunk instead of the dry 'Steam industry' (phonemsg-01MAVZVE4VHNPQP5MDFVWPDR18), and Airship fantasy over 'Airships' to keep the genre word and set it apart from SF (phonemsg-01MAW007NZS1PRVZ2SYRB870JW). "
 "Nine existing fictions moved; Jack Cloudie placed in Airship fantasy.")%(APPR,PROP)
slug=lambda t: re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',t.lower())).strip('-')
s=open('index.html',encoding='utf-8').read(); m=re.search(r'const nodes=(.*)\n',s); nodes,end=json.JSONDecoder().raw_decode(m.group(1)); by={n['id']:n for n in nodes}
def path(i):
    q=[]
    while i: q.append(by[i].get('label') or by[i]['id']); i=by[i].get('parent')
    return ' > '.join(reversed(q))
sr=by['steampunk-realms']; assert not sr.get('children'), 'already split'
assert len(sr['works'])==9, len(sr['works'])
oldworks=list(sr['works'])
for src,img in (('/workspace/sff-intake-continuation/1168-airship-fantasy.webp','1168-airship-fantasy.webp'),
                ('/workspace/sff-intake-continuation/1169-industrial-steampunk.webp','1169-industrial-steampunk.webp')):
    assert os.path.exists(src), src; shutil.copyfile(src,img)
i=nodes.index(sr)
for k,(leaf,label,img,definition) in enumerate(((AIR,'Airship fantasy','1168-airship-fantasy.webp',AIR_DEF),
                                               (IND,'Industrial steampunk','1169-industrial-steampunk.webp',IND_DEF))):
    d=f'{P}/{leaf}'; os.makedirs(d+'/works',exist_ok=True); shutil.copyfile(img,f'{d}/{img}')
    yaml.safe_dump({'id':leaf,'label':label,'parent':'steampunk-realms','children':[],'image':img,'definition':definition,'status':'accepted','works':[],
        'approval':{'date':'2026-12-27','proposal':PROP,'approval':APPR},
        'history':[{'date':'2026-12-27','change':CHANGE,'source_message':APPR,'proposal_message':PROP}]},open(f'{d}/genre.yaml','w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
    node={'id':leaf,'label':label,'parent':'steampunk-realms','children':[],'image':img,'definition':definition,'status':'accepted','works':[]}
    nodes.insert(i+1+k,node); by[leaf]=node
sr['children']=[AIR,IND]; sr['works']=[]
sr['definition']=sr['definition'].rstrip()+' Umbrella divided by what the steam powers: Airship fantasy (the vessel in the air) and Industrial steampunk (the machine at work).'
sr.setdefault('history',[]).append({'date':'2026-12-27','change':CHANGE,'source_message':APPR,'proposal_message':PROP})
byw={ (w.get('id') or slug(w['title'])): w for w in oldworks }
assert set(byw)==set(MAP[AIR])|set(MAP[IND]), (sorted(byw))
for leaf,works in MAP.items():
    for wid in works:
        p=glob.glob(f'taxonomy/speculative-fiction/**/works/{wid}.yaml',recursive=True); assert len(p)==1,(wid,p); p=p[0]
        d=yaml.safe_load(open(p)); assert d['canonical_genre']=='steampunk-realms',(wid,d['canonical_genre'])
        d['canonical_genre']=leaf; d['placement_walk']=path(leaf)
        d.setdefault('placement_history',[]).append({'date':'2026-12-27','from':'steampunk-realms','to':leaf,
            'reason':'Steampunk realms split, curator approved: the fiction runs on the vessel in the air' if leaf==AIR else 'Steampunk realms split, curator approved: the fiction runs on the machine at work','source_message':APPR})
        yaml.safe_dump(d,open(p,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
        shutil.move(p,f'{P}/{leaf}/works/{wid}.yaml')
        w=byw[wid]; w['canonical_genre']=leaf
        note=w.get('placement_note') or ''
        w['placement_note']=path(leaf)+('. '+note.split('. ',1)[1] if '. ' in note else '')
        by[leaf]['works'].append(w)
gpath=f'{P}/steampunk-realms/genre.yaml'
g=yaml.safe_load(open(gpath,encoding='utf-8'))
g['children']=[AIR,IND]; g['works']=[]
g['definition']=g['definition'].rstrip()+' Umbrella divided by what the steam powers: Airship fantasy (the vessel in the air) and Industrial steampunk (the machine at work).'
g.setdefault('history',[]).append({'date':'2026-12-27','change':CHANGE,'source_message':APPR,'proposal_message':PROP})
yaml.safe_dump(g,open(gpath,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
s=s[:m.start(1)]+json.dumps(nodes,ensure_ascii=False,separators=(',',':'))+m.group(1)[end:]+s[m.end(1):]
open('index.html','w',encoding='utf-8').write(s)
print('split done', len(by[AIR]['works']), len(by[IND]['works']))
