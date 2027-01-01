"""Baut die Dateien für die eigene Adresse (GitHub Pages).
Öffentlich liegt dort nur die Passwortabfrage (tools/lock.html als index.html). Die eigentliche Seite wird als JSON
nach APP_JSON geschrieben und danach mit tools/seal.mjs zu app.enc verschlossen; sie gehört nie unverschlossen ins Repository."""
import sys, json, pathlib
from PIL import Image, ImageDraw
# Aufruf: python3 build_site.py <Zielordner> [Quelle index.html] [APP_JSON]. Die Quelle ist die Seite aus dem Claude-Artifact.
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
src = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else '/home/claude/konten-zentrale/index.html').read_text(encoding='utf-8')
head = '''<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#030405">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Konten">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-180.png">
'''
a = '<link rel="preconnect" href="https://fonts.googleapis.com">'
assert src.count(a) == 1
app_json = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else '/tmp/kz-app.json')
app_json.write_text(json.dumps({'html': src.replace(a, head + a)}, ensure_ascii=False), encoding='utf-8')
lock = pathlib.Path(__file__).with_name('lock.html')
if not lock.exists(): lock = out / 'tools' / 'lock.html'
(out / 'index.html').write_text(lock.read_text(encoding='utf-8'), encoding='utf-8')
(out / 'manifest.webmanifest').write_text(json.dumps({'name': 'Zentrale', 'short_name': 'Zentrale', 'start_url': './', 'scope': './', 'display': 'standalone',
    'background_color': '#030405', 'theme_color': '#030405', 'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}, indent=1), encoding='utf-8')
(out / '.nojekyll').write_text('')
(out / 'README.md').write_text('Privat. Die Seite (`app.enc`) und ihre Daten (`data.enc`) sind verschlüsselt und öffnen sich nur mit dem Passwort ihres Besitzers. `pub.json` enthält nur den öffentlichen Schlüssel.\n', encoding='utf-8')
def icon(n):  # schwarzes Feld, drei Säulen: grün, rot, grün
    im = Image.new('RGB', (n, n), (3, 4, 5)); d = ImageDraw.Draw(im); u = n / 12
    for i, (hgt, col) in enumerate([(5.2, (134, 212, 168)), (3.0, (232, 154, 160)), (7.0, (134, 212, 168))]):
        x = (2.6 + i * 2.5) * u; d.rounded_rectangle([x, (9.4 - hgt) * u, x + 1.8 * u, 9.4 * u], radius=u * .45, fill=col)
    im.save(out / f'icon-{n}.png')
for n in (180, 192, 512): icon(n)
print('Seite als JSON für seal.mjs:', app_json)
print('gebaut:', sorted(p.name for p in out.iterdir() if p.is_file()))
