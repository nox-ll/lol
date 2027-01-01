"""Fasst die Sammlungen der Datenbank zu einer JSON-Datei für die Seite zusammen.
Aufruf: python3 tools/pack.py ziel.json accounts=DATEI snapshots=DATEI videos=DATEI plan=DATEI games=DATEI gamedays=DATEI meta=DATEI
Jede DATEI ist die Ausgabe von db_list (as_file): je Zeile ein Hinweistext, dann ein JSON-Objekt mit id und data."""
import json, sys, datetime
NEED = ['accounts', 'snapshots', 'videos', 'plan', 'games', 'gamedays', 'meta']
src = dict(a.split('=', 1) for a in sys.argv[2:])
missing = [c for c in NEED if c not in src]
if missing: sys.exit('Es fehlen Sammlungen: ' + ', '.join(missing))  # lieber abbrechen als eine halbe Seite hochladen
out, dec = {}, json.JSONDecoder()
for c in NEED:
    docs = []
    for line in open(src[c], encoding='utf-8'):
        i = line.find('{"')
        while i >= 0:
            try:
                o, _ = dec.raw_decode(line[i:])
                if isinstance(o, dict) and 'id' in o and isinstance(o.get('data'), dict): docs.append({**o['data'], 'id': o['id']}); break
            except ValueError: pass
            i = line.find('{"', i + 1)
    out[c] = docs
if not out['accounts']: sys.exit('Keine Konten gelesen: Abbruch, damit die Seite nicht leer überschrieben wird')
out['exportedAt'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
print({c: len(out[c]) for c in NEED})
