#!/bin/bash
# Pre-push gate: index.html must pass before any git push.
# 1) Full inline <script> body must parse as valid JS (catches truncated lines).
# 2) const nodes array must JSON-decode and report fiction-card and individual-book counts.
set -e
cd "$(dirname "$0")"
if [[ ${1:-} == --covers-only ]]; then
    shift
    exec python3 tools/check_cover_hotlinks.py "$@"
fi
base=${1:-origin/main}
if [[ $# -gt 1 ]]; then
    echo 'Usage: verify_local.sh [base-revision]' >&2
    exit 2
fi
python3 tools/check_cover_hotlinks.py "$base"
python3 - <<'PY'
import json,re,sys,subprocess,tempfile,os
html=open('index.html').read()
m=re.search(r'<script>(.*)</script>',html,re.S)
if not m:
    sys.exit('FAIL: no inline script block found')
js=m.group(1)
with tempfile.NamedTemporaryFile('w',suffix='.js',delete=False) as f:
    f.write(js); path=f.name
r=subprocess.run(['node','--check',path],capture_output=True,text=True)
os.unlink(path)
if r.returncode!=0:
    print(r.stderr); sys.exit('FAIL: inline script does not parse')
line=[l for l in html.split('\n') if l.startswith('const nodes=')][0]
nodes,end=json.JSONDecoder().raw_decode(line.split('const nodes=',1)[1])
tail=line.split('const nodes=',1)[1][end:]
if not tail.startswith(', by='):
    sys.exit('FAIL: inline JS tail after nodes array missing/truncated')
cards=sum(len(n.get('works',[])) for n in nodes)
books=sum(len(w.get('books',[])) if w.get('books') else 1 for n in nodes for w in n.get('works',[]))
ids=[n['id'] for n in nodes]
assert len(ids)==len(set(ids)), 'FAIL: duplicate node ids'
byid={n['id']:n for n in nodes}
assert all('works' in n for n in nodes), 'FAIL: node missing works key (breaks rendering)'
for n in nodes:
    for w in n['works']:
        assert isinstance(w.get('authors'),list), f'FAIL: authors must be list on {w.get("title")}'
    for c in n.get('children',[]):
        assert c in byid, f'FAIL: dangling child {c} on {n["id"]}'
    p=n.get('parent')
    assert p is None or p in byid, f'FAIL: dangling parent on {n["id"]}'
KNOWN=set()  # none; last break (dynastic-intrigues) cleared 2026-09-23 12:20
haskids={n.get('parent') for n in nodes if n.get('status')!='hidden'}
bad=[n['id'] for n in nodes if n.get('works') and n['id'] in haskids]
new=[b for b in bad if b not in KNOWN]
assert not new, f'FAIL: cards on non-leaf nodes {new}'
if bad: print('WARN: known pure-branch violations pending decision:',bad)
full=[n['id'] for n in nodes if n.get('works') and len(n['works'])>=10]
KNOWN_FULL=set()  # satirical-sf split executed 2026-12-08, cozy-peeps-fantasy split executed 2026-12-08; no pending gates
newfull=[b for b in full if b not in KNOWN_FULL]
assert not newfull, f'FAIL: leaf at 10+ works, split gate {newfull}'
if full: print('WARN: leaves at split gate pending decision:',full)
import glob as _g, yaml as _y
def _p(i):
    q=[]
    while i: q.append(i); i=byid[i].get('parent')
    return 'taxonomy/'+'/'.join(reversed(q))
_miss=[]
for n in nodes:
    wd=_p(n['id'])+'/works/'
    if not __import__('os').path.exists(_p(n['id'])+'/genre.yaml'): _miss.append(('genre',n['id']))
    have=set()
    for f in _g.glob(wd+'*.yaml'):
        try:
            _d=_y.safe_load(open(f)) or {}; have.add(_d.get('title')); have.add(('id',_d.get('id')))
        except Exception: _miss.append(('unparseable',f))
    for w in n.get('works',[]):
        if w['title'] not in have and ('id',w.get('id') or __import__('re').sub(r'[^a-z0-9]+','-',w['title'].lower()).strip('-')) not in have: _miss.append(('work',n['id'],w['title']))
KNOWN_PARITY=set()
_new=[m for m in _miss if m not in KNOWN_PARITY]
assert not _new, f'FAIL: YAML mirror parity {len(_new)}: {_new[:5]}'
if _miss: print('WARN: known parity gaps pending decision:',_miss)
_bad_yaml=[]
for _f in _g.glob('taxonomy/**/genre.yaml', recursive=True):
    try: _y.safe_load(open(_f))
    except Exception: _bad_yaml.append(_f)
assert not _bad_yaml, f'FAIL: unparseable genre.yaml {_bad_yaml}'
print(f'OK: script parses, {len(nodes)} nodes, {cards} cards / {books:,} books, refs consistent')
PY
