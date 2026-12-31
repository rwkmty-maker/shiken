
'use strict';
const fs = require('fs'), path = require('path');
const HOME = path.resolve(__dirname, '../..');
const ff = f => { const m = { exports: {} }; new Function('module', 'exports', 'define', 'self', fs.readFileSync(f || path.join(HOME, 'node_modules/fflate/umd/index.js'), 'utf8'))(m, m.exports, undefined, undefined); return m.exports; };
function docOf(f) { const s = fs.readFileSync(f, 'utf8'), blocks = {}; for (const m of s.matchAll(/<style(?: type="text\/plain")? id="(k[\w-]*)">([^<]*)<\/style>/g)) blocks[m[1]] = m[2]; const ns = /<noscript id="nse">([\s\S]*?)<\/noscript>/.exec(s); if (ns) blocks.nse = ns[1]; return { s, getElementById: id => (id in blocks ? { textContent: blocks[id] } : null) }; }
function rt(doc, over = {}, fflate = ff()) {
  const T = Object.assign(JSON.parse(new TextDecoder().decode(fflate.inflateSync(un7(doc.getElementById('kt').textContent)))), over);
  return { T, ff: fflate, R: new Function('fflate', 'T', 'doc', 'req', T.runtime)(fflate, T, doc, require) };
}

function put(f, a) { const h = fs.openSync(f, 'w'); for (const b of [].concat(a)) fs.writeSync(h, b); fs.closeSync(h); }

function un7(s) { const B = [0, 13, 38, 60, 64], o = new Uint8Array(Math.floor(s.length * 7 / 4) + 8); let a = 0, n = 0, p = 0; const put = v => { a = a << 7 | v; n += 7; if (n >= 8) { n -= 8; o[p++] = a >> n; a &= (1 << n) - 1; } }; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); if (c < 128) put(c); else if (c >= 0x500) put(B[c - 0x500]); else { const q = c - (c < 0x400 ? 0x100 : 0x200); put(B[q >> 7]); put(q & 127); } } return o.slice(0, p); }
module.exports = { ff, docOf, rt, put, un7 };
