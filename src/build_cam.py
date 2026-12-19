import json, base64, io, os, re, zipfile
from PIL import Image, ImageDraw
t = open('template.html').read()
# Shared code: data + images, and sound + picking. The recorder draws its own stage.
core = (t[t.index('  // ---------- data ----------'):t.index('  // ---------- canvas ----------')]
        + t[t.index('  // ---------- sound ----------'):t.index('  // ---------- sequence ----------')])
# reuse the artifact's embedded data
art = open('build/pitch-roulette.html').read()
m = re.search(r'<script>const DATA = (.*?);?</script>', art, re.S)
data_js = m.group(1)
# icon: yellow ring and pink record dot on the app's blue
S = 360; im = Image.new('RGB', (S, S), '#1d34e0'); d = ImageDraw.Draw(im)
d.ellipse((58, 58, 302, 302), outline='#ffd23f', width=30)
d.ellipse((120, 120, 240, 240), fill='#ff4d8d')
im = im.resize((180, 180), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'PNG')
icon = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
r = open('recorder.html').read()
r = r.replace('/*__CORE__*/', core.strip()).replace('/*__ICON__*/', icon).replace('/*__DATA__*/null', data_js)
open('../index.html', 'w').write(r)
print('index.html MB', round(len(r.encode()) / 1e6, 2))
