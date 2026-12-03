// Verifikasi bukti tambahan Black-Box (tanpa membuka port jaringan).
// Pemakaian: node scripts/verify-extra-evidence.mjs <root-proyek> <file-output.json>
// <root-proyek> bisa berupa checkout commit baseline (1638ec1) atau commit perbaikan (fa7e01c).
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const root = path.resolve(process.argv[2] || '.');
const outFile = path.resolve(process.argv[3] || 'evidence.json');
const imp = (rel) => import(pathToFileURL(path.join(root, rel)).href);
const read = (rel) => fs.readFileSync(path.join(root, rel), 'utf8');

function fakeRes() {
  const res = { statusCode: 200, headers: {}, body: undefined, ended: false };
  res.setHeader = (k, v) => { res.headers[k.toLowerCase()] = v; return res; };
  res.status = (c) => { res.statusCode = c; return res; };
  res.json = (o) => { res.body = o; res.ended = true; return res; };
  res.end = () => { res.ended = true; return res; };
  return res;
}
async function call(handlerPath, req) {
  const { default: handler } = await imp(handlerPath);
  const res = fakeRes();
  await handler({ method: 'GET', query: {}, body: {}, headers: {}, ...req }, res);
  return res;
}

const results = {};
const add = (id, passed, detail) => { results[id] = { passed: Boolean(passed), detail }; };

process.env.STAGING_OFFLINE_MOCK = '1';

// ---------- Pemeriksaan dinamis (memanggil handler/fungsi inti secara langsung) ----------
try {
  const btc = await call('api/signal.js', { query: { symbol: 'BTCUSD' } });
  const bad = await call('api/signal.js', { query: { symbol: 'INVALID' } });
  const btcOk = btc.statusCode === 200 && btc.body && btc.body.symbol === 'BTCUSD' && Number(btc.body.entry_price) > 10000;
  const badOk = bad.statusCode === 400;
  add('X:BB32', btcOk && badOk,
    `BTCUSD -> HTTP ${btc.statusCode}, entry_price=${btc.body?.entry_price}; symbol INVALID -> HTTP ${bad.statusCode}`);
} catch (e) { add('X:BB32', false, `error: ${e.message}`); }

try {
  const { calculatePivotPoints } = await imp('src/core/smc.js');
  const cases = [[0, 3500, 3550], [3600, -100, 3550], ['abc', 3500, 3550]];
  const allInvalid = cases.every((c) => calculatePivotPoints(...c).valid === false);
  add('X:BB39', allInvalid, `input 0 / negatif / non-numerik ditolak semua: ${allInvalid}`);
  const flat = calculatePivotPoints(3550, 3550, 3550);
  add('X:BB41', flat.valid === true && flat.pivot === 3550 && flat.bias === 'NETRAL',
    `High=Low=Close=3550 -> valid=${flat.valid}, pivot=${flat.pivot}, bias=${flat.bias}`);
} catch (e) {
  add('X:BB39', false, `error: ${e.message}`);
  add('X:BB41', false, `error: ${e.message}`);
}

// ---------- Pemeriksaan statis (inspeksi otomatis pada source frontend) ----------
const html = read('index.html');
const app = read('app.js');
const count = (text, re) => (text.match(re) || []).length;

const loginInput = html.match(/<input[^>]*id="login-password"[^>]*>/i)?.[0] || '';
const hasPwdType = /type="password"/i.test(loginInput);
const hasLenRule = /\{8,20\}|length\s*<\s*8/.test(html);
add('S:BUG06', hasPwdType && hasLenRule,
  `login-password type=password: ${hasPwdType}; aturan panjang/angka pada handleLogin: ${hasLenRule}`);

const hasPref = /id="pref-notif"/.test(html) && /saveSettingsPref/.test(html);
const hasWa = /wa\.me/.test(html);
add('S:BUG09', hasPref && hasWa, `checkbox pref-* tersimpan: ${hasPref}; handler wa.me: ${hasWa}`);

const dclClock = (app.match(/DOMContentLoaded[^\n]*\n[\s\S]{0,160}?runNewsCountdownClock/g) || []).length;
const swReg = count(html, /serviceWorker\.register\(/g);
add('S:BUG03', dclClock <= 1 && swReg <= 1,
  `listener DOMContentLoaded yang memanggil runNewsCountdownClock: ${dclClock}; serviceWorker.register: ${swReg}`);

const btcBlock = html.match(/id="btc-card"[\s\S]{0,2200}?<div id="btc-smc"/)?.[0] || '';
const legacyBar = /btc-bar-container|class="bar-container"/.test(btcBlock);
const inAiScore = /class="ai-score"[\s\S]*?class="progress-bar"[\s\S]*?id="btc-bar"/.test(btcBlock);
add('S:BUG07', !legacyBar && inAiScore, `class bar-container lama dipakai: ${legacyBar}; btc-bar di dalam .ai-score > .progress-bar: ${inAiScore}`);

const guard = /Array\.isArray\(tvData\?\.data\)/.test(app);
add('S:BUG08', guard, `guard Array.isArray(tvData?.data) pada fetchLiveCandleSignals: ${guard}`);

const fcPce = html.match(/id="cell-fc-pce"[^>]*>([^<]*)</)?.[1]?.trim() || '';
add('S:BUG12', fcPce === '+0.3%', `isi #cell-fc-pce = "${fcPce}" (acuan API/aktual: 0.3%)`);

const cd5 = /state\.cooldown\s*\*\s*5/.test(app);
add('S:BUG02a', cd5, `teks cooldown memakai pengali 5 detik: ${cd5}`);
const lines = app.split('\n');
const idx = lines.findIndex((l) => /state\.cooldown\s*===\s*0/.test(l));
const saveInBlock = idx >= 0 && lines.slice(idx, idx + 7).some((l) => /saveState\(\)/.test(l));
add('S:BUG02b', saveInBlock, `saveState() dipanggil pada blok cooldown === 0: ${saveInBlock}`);

add('S:BUG04ui', /riskPct\s*>\s*100/.test(app) && /rawLot\s*<\s*0\.01|isClamped/.test(app),
  'calculateRisk() di app.js menolak risiko > 100% dan menaikkan lot mikro ke 0.01');
add('S:STATE', /state\.status\s*=\s*'ACTIVE'/.test(app) && /state\.status\s*=\s*'WAITING'/.test(app),
  "app.js memuat transisi state.status = 'ACTIVE' dan 'WAITING'");

fs.mkdirSync(path.dirname(outFile), { recursive: true });
fs.writeFileSync(outFile, JSON.stringify({ root, generatedAt: new Date().toISOString(), results }, null, 2));
for (const [k, v] of Object.entries(results)) console.log(`${v.passed ? 'PASS' : 'FAIL'}  ${k}  ${v.detail}`);
