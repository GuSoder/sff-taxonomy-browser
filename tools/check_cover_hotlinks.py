#!/usr/bin/env python3
"""Reject new local book jackets in a candidate Git tree; grandfather unchanged ones."""
import argparse
import collections
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

import yaml


def git(*args):
    return subprocess.check_output(['git', *args])


def paths(raw):
    return [p.decode('utf-8', 'surrogateescape') for p in raw.split(b'\0') if p]


def read(ref, name):
    return (git('show', f'{ref}:{name}') if ref else Path(name).read_bytes()).decode('utf-8')


def load_index(ref):
    html = read(ref, 'index.html')
    match = re.search(r'^const nodes=', html, re.M)
    if not match:
        raise ValueError('index.html has no node array')
    return json.JSONDecoder().raw_decode(html[match.end():])[0]


def work_paths(names):
    return [p for p in names if p.startswith('taxonomy/speculative-fiction/') and '/works/' in p and p.endswith(('.yaml', '.yml'))]


def work_key(card):
    # Global identity, independent of placement. The live index often omits IDs.
    authors = card.get('authors') or [card.get('author', '')]
    return (str(card.get('title', '')).casefold(), tuple(sorted(str(a).casefold() for a in authors)))


COVER_KEYS = {'cover', 'cover_url', 'cover_path', 'cover_image', 'image_url', 'selected_url', 'hero_url'}


def fields(value, path=(), in_covers=False):
    if isinstance(value, dict):
        for key, child in value.items():
            slot = (*path, key)
            if isinstance(child, str) and (key in COVER_KEYS or in_covers):
                # `covers` can map a book ID straight to a URL or to a metadata object.
                yield slot, child
            elif isinstance(child, (dict, list)):
                yield from fields(child, slot, key == 'covers')
    elif isinstance(value, list):
        for i, child in enumerate(value):
            if isinstance(child, dict):
                ident = child.get('id') or child.get('title') or child.get('label') or child.get('credit')
            else:
                ident = None
            slot = (*path, str(ident or i))
            if isinstance(child, str) and in_covers:
                yield slot, child
            elif isinstance(child, (dict, list)):
                yield from fields(child, slot, in_covers)


def hotlink(value):
    try:
        link = urlsplit(value)
        return value.strip() == value and not re.search(r'[\s\\]', value) and link.scheme in {'http', 'https'} and bool(link.hostname) and not link.username and not link.password and link.hostname not in {'localhost', '127.0.0.1', '::1'}
    except ValueError:
        return False


def stock(nodes):
    for n in nodes:
        yield from n.get('works', [])


def checked_delta(old, new, surface):
    before = collections.Counter((work_key(w), field, v) for w in old for field, v in fields(w) if v)
    for w in new:
        for field, v in fields(w):
            if not v:
                continue
            item = work_key(w), field, v
            if before[item]:
                before[item] -= 1
            elif not hotlink(v):
                yield f'{surface}: {w.get("title")} ({"/".join(map(str, field))}): new or changed cover must be an HTTP(S) hotlink, not {v!r}'


def image(name, data):
    return name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif', '.svg', '.tif', '.tiff', '.bmp', '.ico', '.heic', '.jxl')) or data.startswith((b'\x89PNG\r\n\x1a\n', b'\xff\xd8\xff', b'GIF87a', b'GIF89a')) or data[:4] == b'RIFF' and data[8:12] == b'WEBP'


def check(base, target):
    args = [base, *([target] if target else [])]
    changed = paths(git('diff', '--name-only', '-z', '--no-renames', *args, '--'))
    added = set(paths(git('diff', '--name-only', '-z', '--no-renames', '--diff-filter=A', *args, '--')))
    deleted = set(paths(git('diff', '--name-only', '-z', '--no-renames', '--diff-filter=D', *args, '--')))
    if not target:
        untracked = set(paths(git('ls-files', '-z', '--others', '--exclude-standard')))
        changed += sorted(untracked - set(changed))
        added |= untracked
    new_nodes = load_index(target)
    if 'index.html' in changed:
        yield from checked_delta(stock(load_index(base)), stock(new_nodes), 'index.html')
    wp = work_paths(changed)
    before = [yaml.safe_load(read(base, p)) or {} for p in wp if p not in added]
    after = [yaml.safe_load(read(target, p)) or {} for p in wp if p not in deleted]
    yield from checked_delta(before, after, 'works YAML')
    portraits = {posixpath.normpath(n['image']) for n in new_nodes if isinstance(n.get('image'), str)}
    for p in changed:
        if p not in deleted and p.startswith('taxonomy/speculative-fiction/') and p.endswith('/genre.yaml'):
            g = yaml.safe_load(read(target, p)) or {}
            if isinstance(g.get('image'), str):
                portraits.add(posixpath.normpath(posixpath.join(posixpath.dirname(p), g['image'])))
    for p in sorted(added):
        flagged = p.startswith('covers/') or '/works/' in p or re.match(r'(?i)^(?:book|series)?[-_]?cover(?:[-_. ]|$)', posixpath.basename(p))
        if p in portraits and not flagged:
            continue
        data = (git('show', f'{target}:{p}') if target else Path(p).read_bytes())[:16]
        if image(p, data):
            yield f'{p}: newly added image is not a registered genre portrait; hotlink book and series covers instead'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('base', help='known existing revision')
    p.add_argument('target', nargs='?', help='candidate revision; defaults to the worktree')
    p.add_argument('--every-commit', action='store_true', help='validate newly pushed commits as well as the final delta')
    a = p.parse_args()
    try:
        base = git('rev-parse', '--verify', f'{a.base}^{{commit}}').decode().strip()
        target = git('rev-parse', '--verify', f'{a.target}^{{commit}}').decode().strip() if a.target else None
        errors = list(check(base, target))
        if a.every_commit and target:
            for rev in git('rev-list', '--reverse', f'{base}..{target}').decode().splitlines():
                parent = git('rev-parse', f'{rev}^').decode().strip()
                if parent != base or rev != target:
                    errors.extend(f'{rev[:9]}: {problem}' for problem in check(parent, rev))
    except (ValueError, OSError, subprocess.CalledProcessError, yaml.YAMLError) as e:
        sys.exit(f'FAIL: cover hotlink comparison could not complete: {e}')
    if errors:
        sys.exit('FAIL: cover hotlink gate\n' + '\n'.join(dict.fromkeys(errors)))
    print('OK: cover hotlink gate (unchanged legacy covers and genre portraits allowed)')


if __name__ == '__main__':
    main()
