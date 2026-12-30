#!/usr/bin/env python3
"""Checks banners.json before it is published. The app refuses a list that breaks these rules.

python3 check.py            check the file
python3 check.py --art      also check that every art link opens
python3 check.py --old F    also compare with the previous list F
"""
import argparse, json, re, sys, urllib.request
from datetime import datetime, timedelta, timezone

a = argparse.ArgumentParser()
a.add_argument('file', nargs='?', default='banners.json')
a.add_argument('--art', action='store_true')
a.add_argument('--old')
a = a.parse_args()
bad, warn = [], []


def when(t):
    """UTC time; server times are read as Europe (UTC+1), like the app's own check."""
    if not isinstance(t, str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\dZ?', t):
        raise ValueError(f'bad time {t!r}, use 2027-01-05T17:59 (server time) or 2027-01-05T17:59Z (UTC)')
    d = datetime.strptime(t.rstrip('Z'), '%Y-%m-%dT%H:%M').replace(tzinfo=timezone.utc)
    return d if t.endswith('Z') else d - timedelta(hours=1)


l = json.load(open(a.file, encoding='utf-8'))
if l.get('format') != 1: bad.append('format must be 1')
try: datetime.strptime(l['updated'], '%Y-%m-%d')
except (KeyError, ValueError): bad.append('updated must be a date like 2027-01-05')
games = [g['name'] for g in l['games']]
if len(set(games)) != len(games): bad.append('game listed twice')
for g in l['games']:
    if not re.fullmatch('#[0-9A-Fa-f]{6}', g['color']) or g['cost'] <= 0 or not 1 < g['pity'] < 1000 or not g['currency'] or not isinstance(g['rank'], str):
        bad.append(f"game {g['name']}: bad value")
ids, now, art = set(), datetime.now(timezone.utc), {(x['game'], x['name']) for x in l['art']}
for b in l['banners']:
    i = b.get('id')
    if not i or i in ids: bad.append(f'banner id {i!r} missing or used twice')
    ids.add(i)
    if b['game'] not in games: bad.append(f"{i}: unknown game {b['game']}")
    if not b['names'] or not all(isinstance(n, str) and n.strip() for n in b['names']): bad.append(f'{i}: no names')
    if not isinstance(b.get('title'), str): bad.append(f'{i}: no title')
    try:
        if when(b['end']) <= when(b['start']): bad.append(f'{i}: ends before it starts')
        elif (when(b['end']) - when(b['start'])).days > 100: warn.append(f'{i}: lasts over 100 days, is that right?')
        if when(b['end']) > now:
            warn += [f'{i}: no art for {n}' for n in b['names'] if (b['game'], n) not in art]
    except ValueError as e: bad.append(f'{i}: {e}')
for x in l['art']:
    n = f"art {x['game']}/{x['name']}"
    if not x['url'].startswith('https://'): bad.append(f'{n}: must be https')
    if not (0 <= x['x'] <= 1 and 0 <= x['y'] <= 1 and .05 < x['view'] <= 1): bad.append(f'{n}: x, y and view must be 0 to 1')
    if a.art:
        try:
            r = urllib.request.urlopen(urllib.request.Request(x['url'], headers={'User-Agent': 'BannerTracker'}), timeout=30)
            if r.read(4)[:4] not in (b'\x89PNG', b'RIFF', b'\xff\xd8\xff\xe0', b'\xff\xd8\xff\xe1'): bad.append(f'{n}: not a picture')
        except Exception as e: warn.append(f'{n}: does not open ({e})')
if a.old:
    old = json.load(open(a.old, encoding='utf-8'))
    if l['updated'] < old['updated']: bad.append('updated is older than in the previous list')
    for b in old['banners']:
        if b['id'] not in ids and when(b['end']) > now: bad.append(f"{b['id']} is still running or coming up but was removed or got a new id")
for w in warn: print('warning:', w)
for b in bad: print('ERROR:', b)
print('Not OK, do not publish' if bad else f"OK: {len(l['banners'])} banners, updated {l['updated']}")
sys.exit(bool(bad))
