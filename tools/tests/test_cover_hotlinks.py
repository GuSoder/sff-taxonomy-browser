from pathlib import Path
import json, os, shutil, subprocess, tempfile
import yaml
R=Path(__file__).resolve().parents[2]; root=Path(tempfile.mkdtemp(prefix='sff-cover-test-')); repo=root/'repo'; remote=root/'fixture.git'; repo.mkdir()
leaf='taxonomy/speculative-fiction/test-leaf/'; work=leaf+'works/legacy.yaml'; portrait='200-test-leaf.webp'
basecard={'title':'Legacy','authors':['Writer'],'cover_url':'cover-legacy.jpg','books':[{'title':'Legacy 1','cover_url':'covers/old.jpg'}], 'editions':[{'id':'old','covers':{'book1':{'cover_url':'cover-legacy.jpg','credit':'publisher'}}}]}
hot='https://covers.example.org/book.jpg'; im=b'\xff\xd8\xfftest'; results=[]
def run(*a, ok=True):
 p=subprocess.run(a,cwd=repo,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT); assert (p.returncode==0)==ok,(a,p.stdout); return p.stdout
def write(name, value):
 p=repo/name;p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(value) if isinstance(value,bytes) else p.write_text(value)
def dump(c,name=work): write(name,yaml.safe_dump(c))
def index(cards, image=portrait):
 nodes=[dict(id='speculative-fiction',parent=None,children=['test-leaf'],works=[]),dict(id='test-leaf',parent='speculative-fiction',works=cards,children=[],image=image)]
 write('index.html','<script>\nconst nodes='+json.dumps(nodes)+', by={};\n</script>\n')
def case(label, func, fail=None):
 run('git','reset','--hard','HEAD'); run('git','clean','-fd'); func(); out=run('./verify_local.sh','--covers-only','HEAD',ok=not fail); assert not fail or fail in out,out; results.append(label)
run('git','init','-b','main'); run('git','init','--bare',str(remote)); run('git','remote','add','origin',str(remote))
for f in ['verify_local.sh','tools/check_cover_hotlinks.py','tools/publish_main.sh']:
 dst=repo/f; dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(R/f,dst)
write('taxonomy/speculative-fiction/genre.yaml','id: speculative-fiction\n'); write(leaf+'genre.yaml','id: test-leaf\n');write(portrait,im);index([basecard]);dump(basecard);write('cover-legacy.jpg',im);run('git','add','.');run('git','commit','-m','fixture base with pre-existing legacy cover');run('git','push','origin','main'); start=run('git','rev-parse','HEAD').strip()
case('untouched legacy paths', lambda:write('notes.txt','misc edit'))
case('unrelated edit in the same index and YAML card', lambda:(index([dict(basecard,placement_note='note')]),dump(dict(basecard,placement_note='note'))))
case('unchanged legacy YAML moved to another leaf path', lambda:((repo/work).unlink(),dump(basecard,'taxonomy/speculative-fiction/another/works/legacy.yaml')))
case('changed legacy-cover path in index', lambda:index([dict(basecard,cover_url='cover-new.jpg')]),'index.html: Legacy (cover_url)')
case('new local path referencing an already tracked cover', lambda:index([basecard,dict(title='New',authors=['Writer'],cover_url='cover-legacy.jpg')]),'index.html: New')
case('new local work YAML path', lambda:dump(dict(title='New',authors=['Writer'],cover_url='./Some-file'),leaf+'works/new.yaml'),'works YAML: New')
case('nested local book and edition paths', lambda:index([dict(basecard,books=[{'title':'Legacy 1','cover_url':'/new.jpg'}],editions=[{'id':'old','covers':{'book1':{'cover_url':'data:image/png;base64,img'}}}])]),'editions/old/covers/book1/cover_url')
case('untracked cover binary in covers/', lambda:write('covers/new.jpg',im),'covers/new.jpg')
case('unreferenced cover binary with arbitrary name', lambda:write('arbitrary.jpg',im),'arbitrary.jpg')
case('JPEG detected without filename extension', lambda:write('plainfile',im),'plainfile')
case('root portrait and nested registered genre portrait', lambda:(index([basecard],'201-test.webp'),write('201-test.webp',im),write(leaf+'genre.yaml','image: 202-nested.webp\n'),write(leaf+'202-nested.webp',im)))
case('new hotlinks in live index and YAML', lambda:(index([dict(basecard,cover_url=hot)]),dump(dict(basecard,cover_url=hot))))
case('legacy local path replaced with no cover', lambda:index([dict(basecard,cover_url='')]))
case('HTTP URL with no host', lambda:index([dict(basecard,cover_url='https:///path')]),'index.html: Legacy')
run('git','reset','--hard','HEAD');run('git','clean','-fd');write('cover-temp.jpg',im);run('git','add','.');run('git','commit','-m','bad jacket');run('git','rm','cover-temp.jpg');run('git','commit','-m','remove to hide from final diff'); assert 'cover-temp.jpg' in run('tools/publish_main.sh',ok=False);assert run('git','ls-remote','origin','refs/heads/main').split()[0]==start;results.append('publish blocks a bad outgoing commit even when a later commit removes the jacket, without advancing fixture remote')
run('git','reset','--hard',start);index([dict(basecard,cover_url=hot)]);dump(dict(basecard,cover_url=hot));run('git','add','.');run('git','commit','-m','valid cover change'); out=run('tools/publish_main.sh');assert 'refs consistent' in out and run('git','ls-remote','origin','refs/heads/main').split()[0]==run('git','rev-parse','HEAD').strip(); results.append('safe publish passes the existing checks and advances only the disposable bare remote')
for i,r in enumerate(results,1): print(f'PASS {i}: {r}')
shutil.rmtree(root)
