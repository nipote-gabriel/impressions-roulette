import json, urllib.request, urllib.parse, urllib.error, io, re, time, os
from PIL import Image
from people import PEOPLE
UA = {'User-Agent': 'ImpressionRoulette/1.0 (personal hobby project; low volume)'}
def get(url):
    delay = 20
    for i in range(14):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            ra = e.headers.get('Retry-After'); wait = int(ra) if ra and ra.isdigit() else delay
            wait = max(wait, delay); print('429, waiting', wait, flush=True); time.sleep(min(wait, 240)); delay = min(delay*2, 240)
    raise RuntimeError('rate limited: ' + url)
API = 'https://en.wikipedia.org/w/api.php?'
want = [(d, t) for s, d, k, p, t in PEOPLE if k >= 2 and t]
titles = sorted(set(t for d, t in want))
page_img = {}
for i in range(0, len(titles), 45):
    q = API + urllib.parse.urlencode({'action':'query','titles':'|'.join(titles[i:i+45]),'prop':'pageimages','piprop':'thumbnail|original|name','pithumbsize':330,'pilicense':'free','redirects':1,'format':'json','formatversion':2})
    data = json.loads(get(q))['query']
    back = {}
    for n in data.get('normalized', []) + data.get('redirects', []):
        back[n['to']] = back.get(n['from'], n['from'])
    for pg in data['pages']:
        orig = pg['title']
        while orig in back: orig = back[orig]
        if 'thumbnail' in pg: page_img[orig] = (pg['pageimage'], pg['thumbnail']['source'].replace('//thumb.wikimedia.org/','//upload.wikimedia.org/'), pg.get('original',{}).get('source'))
    time.sleep(2)
files = sorted(set(v[0] for v in page_img.values()))
meta = {}
for i in range(0, len(files), 45):
    q = API + urllib.parse.urlencode({'action':'query','titles':'|'.join('File:'+f for f in files[i:i+45]),'prop':'imageinfo','iiprop':'extmetadata','format':'json','formatversion':2})
    for pg in json.loads(get(q))['query']['pages']:
        em = (pg.get('imageinfo') or [{}])[0].get('extmetadata', {})
        strip = lambda s: re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',s or '')).strip()
        meta[pg['title'].split(':',1)[1].replace(' ','_')] = (strip(em.get('Artist',{}).get('value'))[:80], strip(em.get('LicenseShortName',{}).get('value')))
    time.sleep(2)
out = json.load(open('photos.json')) if os.path.exists('photos.json') else {}
for idx, (disp, title) in enumerate(want):
    if disp in out: continue
    if title not in page_img: print('NO FREE IMAGE', disp); continue
    fname, src, orig_src = page_img[title]
    try: raw = get(src)
    except Exception as e:
        print('thumb failed', e, '-> original', flush=True); raw = get(orig_src)
    img = Image.open(io.BytesIO(raw)); img.draft('RGB', (600,600)); img = img.convert('RGB')
    w, h = img.size; s = min(w, h); left = (w - s)//2
    top = int(min(max(0, (h - s) * 0.12), h - s)) if h > w else 0
    img = img.crop((left, top, left+s, top+s)).resize((240,240), Image.LANCZOS)
    path = f'photos/{idx:03d}.jpg'; img.save(path, 'JPEG', quality=80, optimize=True)
    artist, lic = meta.get(fname.replace(' ','_'), ('', ''))
    out[disp] = {'file': path, 'source': 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(fname), 'artist': artist, 'license': lic}
    json.dump(out, open('photos.json','w'), indent=1, ensure_ascii=False)
    print('ok', disp, '|', lic, flush=True)
    time.sleep(4)
print('total', len(out))
