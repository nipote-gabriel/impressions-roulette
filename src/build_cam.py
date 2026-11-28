import json, base64, io, os, re, zipfile
from PIL import Image, ImageDraw
t = open('template.html').read()
consts = t[t.index('  const C = {'):t.index('  // ---------- storage ----------')]
core = t[t.index('  // ---------- data ----------'):t.index('  // ---------- sequence ----------')]
# reuse the artifact's embedded data
art = open('build/pitch-roulette.html').read()
m = re.search(r'<script>const DATA = (.*?);?</script>', art, re.S)
data_js = m.group(1)
# icon: blue ring + red record dot on the app's navy
S = 360; im = Image.new('RGB', (S, S), '#0b0e1b'); d = ImageDraw.Draw(im)
d.ellipse((60, 60, 300, 300), outline='#5b8cff', width=26)
d.ellipse((118, 118, 242, 242), fill='#ff3b4e')
im = im.resize((180, 180), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'PNG')
icon = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
r = open('recorder.html').read()
r = r.replace('/*__CONSTS__*/', consts.strip()).replace('/*__CORE__*/', core.strip()).replace('/*__ICON__*/', icon).replace('/*__DATA__*/null', data_js)
open('../index.html', 'w').write(r)
print('index.html MB', round(len(r.encode()) / 1e6, 2))
