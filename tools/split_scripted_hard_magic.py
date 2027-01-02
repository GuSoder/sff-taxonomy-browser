#!/usr/bin/env python3
"""Split scripted-hard-magic three ways on the curator's approval of 2027-01-02 (Hard code / Hard glyph / Hard word magic)."""
import json,re,os,glob,shutil,yaml
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
P='taxonomy/speculative-fiction/fantasy/fantasy-realms/epic-fantasy/hard-fantasy/hard-magic/scripted-hard-magic'
NEW=[
 ('hard-code-magic','Hard code magic','1176-hard-code-magic.webp',
  "Scripted hard magic where the writing is executed like code: commands compiled and debugged, a system that runs, and a mage who is a programmer or engineer of it. Not Hard glyph magic (marks cut into an object to make the object act) and not Hard word magic (language or number is itself the substance of the power)."),
 ('hard-glyph-magic','Hard glyph magic','1177-hard-glyph-magic.webp',
  "Scripted hard magic where the power is cut, painted or inscribed into an object or surface, and the mark makes that thing act: carved runes, illuminated panels, dolls marked to stand guard. Not Hard code magic (the writing runs like a program) and not Hard word magic (the word alone is the power)."),
 ('hard-word-magic','Hard word magic','1178-hard-word-magic.webp',
  "Scripted hard magic where language or number itself is the power: a spelled word, a true name, a divine word that becomes law, the grammar and mathematics that remake reality. Not Hard code magic (the writing is executed as a program) and not Hard glyph magic (the power lives in the marked object)."),
]
MAP={'hard-code-magic':['the-wizardry-series','blood-over-bright-haven','the-founders-trilogy'],
     'hard-glyph-magic':['the-fallen-peaks','the-golden-key','the-old-kingdom'],
     'hard-word-magic':['the-spellwright-trilogy','the-naming-song','middlegame']}
APPR='curator approval relayed by main 2027-01-02 10:55 (served block recorded in todo-01M1NTD54CSF98F8A3HM97CFP7 at 10:54)'
CHANGE=("Curator approved 2027-01-02 10:55 a three-way split of Scripted hard magic, on his own names Hard code magic, Hard glyph magic and Hard word magic, replacing the earlier Craft magic / Word magic proposal he turned down. "
 "The axis is how the written power is scripted: executed like code, cut into a thing as marks, or held in language and number themselves. Assignment: Hard code magic gets The Wizardry series, Blood Over Bright Haven and The Founders Trilogy; "
 "Hard glyph magic gets The Fallen Peaks, The Golden Key, The Old Kingdom and Eiden Myr (placed with the split); Hard word magic gets The Spellwright Trilogy, The Naming Song and Middlegame. The Golden Key is the known stretch, painting more than symbols.")
s=open('index.html',encoding='utf-8').read(); m=re.search(r'const nodes=(.*)\n',s); nodes,end=json.JSONDecoder().raw_decode(m.group(1)); by={n['id']:n for n in nodes}
def path(i):
    q=[]
    while i: q.append(by[i].get('label') or by[i]['id']); i=by[i].get('parent')
    return ' > '.join(reversed(q))
par=by['scripted-hard-magic']; assert not par.get('children'), 'already split'
oldworks=list(par['works']); assert len(oldworks)==9, len(oldworks)
slug=lambda t: re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',t.lower().replace("'",''))).strip('-')
byw={(w.get('id') or slug(w['title'])):w for w in oldworks}
assert set(byw)==set(sum(MAP.values(),[])), sorted(byw)
i=nodes.index(par)
for k,(leaf,label,img,definition) in enumerate(NEW):
    src=f'/workspace/sff-intake-continuation/{img}'; assert os.path.exists(src), src
    shutil.copyfile(src,img)
    d=f'{P}/{leaf}'; os.makedirs(d+'/works',exist_ok=True); shutil.copyfile(img,f'{d}/{img}')
    yaml.safe_dump({'id':leaf,'label':label,'parent':'scripted-hard-magic','children':[],'image':img,'definition':definition,'status':'accepted','works':[],
        'history':[{'date':'2027-01-02','change':CHANGE}]},open(f'{d}/genre.yaml','w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
    node={'id':leaf,'label':label,'parent':'scripted-hard-magic','children':[],'image':img,'definition':definition,'status':'accepted','works':[]}
    nodes.insert(i+1+k,node); by[leaf]=node
par['children']=[n[0] for n in NEW]; par['works']=[]
par['definition']=par['definition'].rstrip()+' Umbrella divided by how the written power is scripted: Hard code magic (executed like code), Hard glyph magic (cut into a thing as marks) and Hard word magic (held in language and number).'
par.setdefault('history',[]).append({'date':'2027-01-02','change':CHANGE})
for leaf,works in MAP.items():
    for wid in works:
        p=glob.glob(f'taxonomy/speculative-fiction/**/works/{wid}.yaml',recursive=True); assert len(p)==1,(wid,p); p=p[0]
        d=yaml.safe_load(open(p)); assert d['canonical_genre']=='scripted-hard-magic',(wid,d['canonical_genre'])
        d['canonical_genre']=leaf; d['placement_walk']=path(leaf)
        d.setdefault('placement_history',[]).append({'date':'2027-01-02','from':'scripted-hard-magic','to':leaf,
            'reason':'Scripted hard magic split three ways, curator approved: the writing is scripted as '+leaf.replace('-',' '),'source_message':APPR})
        yaml.safe_dump(d,open(p,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
        shutil.move(p,f'{P}/{leaf}/works/{wid}.yaml')
        w=byw[wid]; w['canonical_genre']=leaf
        note=w.get('placement_note') or ''
        w['placement_note']=path(leaf)+('. '+note.split('. ',1)[1] if '. ' in note else '')
        by[leaf]['works'].append(w)
gpath=f'{P}/genre.yaml'
g=yaml.safe_load(open(gpath,encoding='utf-8'))
g['children']=par['children']; g['works']=None; g['definition']=par['definition']
g.setdefault('history',[]).append({'date':'2027-01-02','change':CHANGE})
yaml.safe_dump(g,open(gpath,'w',encoding='utf-8'),allow_unicode=True,sort_keys=False,width=120)
s=s[:m.start(1)]+json.dumps(nodes,ensure_ascii=False,separators=(',',':'))+m.group(1)[end:]+s[m.end(1):]
open('index.html','w',encoding='utf-8').write(s)
print('split done', {k:len(by[k]['works']) for k in MAP})
