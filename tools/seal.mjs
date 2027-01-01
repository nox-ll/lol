// Verschließt eine JSON-Datei für die Konten-Zentrale: node tools/seal.mjs daten.json [ziel]
// Braucht nur den öffentlichen Schlüssel aus pub.json. Öffnen kann die Datei allein das Passwort der Besitzerin oder des Besitzers.
import { readFileSync, writeFileSync } from 'node:fs';
import { webcrypto as c } from 'node:crypto';

const root = new URL('../', import.meta.url);
const pub = JSON.parse(readFileSync(new URL('pub.json', root)));
const plain = readFileSync(process.argv[2]);
JSON.parse(plain); // bricht ab, wenn die Eingabe kein gültiges JSON ist
const b64u = b => Buffer.from(b).toString('base64url');

const eph = await c.subtle.generateKey({ name: 'X25519' }, true, ['deriveBits']);
const epk = new Uint8Array(await c.subtle.exportKey('raw', eph.publicKey));
const rpk = await c.subtle.importKey('raw', Buffer.from(pub.pub, 'base64url'), { name: 'X25519' }, false, []);
const shared = await c.subtle.deriveBits({ name: 'X25519', public: rpk }, eph.privateKey, 256);
const key = await c.subtle.deriveKey({ name: 'HKDF', hash: 'SHA-256', salt: epk, info: new TextEncoder().encode('kz-v1') },
  await c.subtle.importKey('raw', shared, 'HKDF', false, ['deriveKey']), { name: 'AES-GCM', length: 256 }, false, ['encrypt']);
const iv = c.getRandomValues(new Uint8Array(12));
const ct = new Uint8Array(await c.subtle.encrypt({ name: 'AES-GCM', iv }, key, plain));
const out = process.argv[3] || new URL('data.enc', root);
writeFileSync(out, JSON.stringify({ v: 1, epk: b64u(epk), iv: b64u(iv), ct: b64u(ct) }));
console.log('verschlossen:', plain.length, 'Bytes');
