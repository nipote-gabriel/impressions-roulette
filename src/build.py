import json, base64, os, re
from people import PEOPLE
RIP = {'Juicero','Theranos','Quibi','Vine','MySpace','Friendster','BlackBerry','Palm','Blockbuster','Napster','LimeWire','Ask Jeeves','Netscape','Internet Explorer','Google Glass','Google+','Zune','Segway','Clippy','Cortana','Humane','Rabbit','Clubhouse','Cruise','Oculus','AOL','WeWork'}
cos = json.load(open('companies.json'))
seen = set(); dedup = []
for c in cos:
    if c['id'] in seen: continue
    seen.add(c['id']); dedup.append(c)
colors = {}
for line in open('brand-colors.txt'):
    if line.startswith('#') or '|' not in line: continue
    n, hexv = line.rstrip('\n').rsplit('|', 1)
    colors[n.strip()] = hexv.strip()
for c in dedup:
    if c['n'] in colors: c['col'] = colors[c['n']]
logos = json.load(open('logos.json'))
photos_meta = json.load(open('photos.json')) if os.path.exists('photos.json') else {}
photos, credits = {}, []
for name, m in photos_meta.items():
    if not os.path.exists(m['file']): continue
    photos[name] = 'data:image/jpeg;base64,' + base64.b64encode(open(m['file'],'rb').read()).decode()
    a = m['artist']
    a = re.sub(r'\s+at\s+https?://\S+', '', a)
    if 'flickr.com/photos/ukgov' in a: a = 'UK Government'
    a = re.sub(r'^(Unknown author)+\s*(,\s*distributed by:|[–-])?\s*', '', a).strip() or 'unknown author'
    if a.startswith('http'): a = 'Wikimedia Commons'
    credits.append({'n': name, 'artist': a, 'license': m['license'], 'source': m['source']})
people_text = '\n'.join(f"{d} | {s} | {p}" for _, d, s, p, _ in PEOPLE)
data = {'companies': dedup, 'logos': {k: v for k, v in logos.items() if k in seen}, 'photos': photos, 'credits': credits, 'peopleText': people_text}
js = json.dumps(data, ensure_ascii=False, separators=(',',':')).replace('</', '<\\/')
html = open('template.html').read().replace('/*__DATA__*/null', js)
out = 'build/pitch-roulette.html'; os.makedirs('build', exist_ok=True)
open(out, 'w').write(html)
print('companies', len(dedup), 'logos', len(data['logos']), 'photos', len(photos), 'size MB', round(len(html.encode())/1e6, 2))
