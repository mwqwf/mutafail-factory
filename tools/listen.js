// غلاف الإصغاء لفرع cursor/listen-fix-2026-12-08 وحده (لا يُدمج في master).
// الإصلاح الموثّق لـ nokeys (weekly-film.yml ② و«التقطير»، tts_quota_diagnosis §٩):
//   ١) حصّة نموذج الإصغاء الافتراضي تنفد سريعاً ⇒ سلسلة نماذج، لكلّ نموذج حصّته، والأداة تستأنف فلا تعيد المفحوص.
//   ٢) ردّ PerDay كثيراً ما يكون استراحة تعود بعدها الحصّة متقطّعة ⇒ جولات بدفتر جديد بعد استراحة، لا طحن.
// يستدعي listen_core.js (الأداة الأصلية بلا تغيير) بالوسائط نفسها، ويبدّل --model وحده.
const { spawnSync } = require('child_process');
const fs = require('fs'), path = require('path');
const argv = process.argv.slice(2);
const proj = argv.find(a => !a.startsWith('--'));
const mi = argv.indexOf('--model');
const first = mi >= 0 ? argv[mi + 1] : 'gemini-3.5-flash';
const base = argv.filter((a, i) => !(a === '--model' || (mi >= 0 && i === mi + 1)));
const CHAIN = [first, 'gemini-flash-latest', 'gemini-3.8-flash', 'gemini-3.5-flash-lite',
  'gemini-flash-lite-latest', 'gemini-3.5-pro', 'gemini-pro-latest'].filter((m, i, a) => a.indexOf(m) === i);
const END = Date.now() + (+(process.env.LISTEN_DRIP_MIN || 28)) * 60000;
const REST = (+(process.env.LISTEN_REST_MIN || 6)) * 60000;
const OUT = path.join(proj, 'listen_results.json');
const blocks = JSON.parse(fs.readFileSync(path.join(proj, 'blocks.json'), 'utf8'));
const read = () => { try { return JSON.parse(fs.readFileSync(OUT, 'utf8')); } catch (e) { return {}; } };
const pending = () => { const r = read(); return blocks.filter(b => !r[b.id] || typeof r[b.id].ok !== 'boolean').map(b => b.id); };
const sleep = ms => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
let round = 0;
while (true) {
  round++;
  for (const m of CHAIN) {
    const p = pending(); if (!p.length) break;
    console.log(`↻ جولة ${round} · نموذج ${m} · الباقي ${p.length}: ${p.join(' ')}`);
    const r = spawnSync(process.execPath, [path.join(__dirname, 'listen_core.js'), ...base, '--model', m], { encoding: 'utf8' });
    const out = (r.stdout || '') + (r.stderr || '');
    console.log(out.split('\n').filter(l => !/AIza|AQ\./.test(l)).slice(-6).join('\n'));
    const res = read(); let tagged = false;
    for (const id of Object.keys(res)) {
      const v = res[id];
      if (v && typeof v.ok === 'boolean' && !v.model) { v.model = m; tagged = true; }
    }
    if (tagged) fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
  }
  const p = pending();
  if (!p.length) break;
  if (Date.now() + REST > END) { console.log(`⛔ انتهت ميزانية التقطير · الباقي ${p.join(' ')}`); break; }
  console.log(`⏸ استراحة ${REST / 60000} د قبل الجولة ${round + 1} (الباقي ${p.length})`);
  sleep(REST);
}
const res = read();
for (const b of blocks) { const v = res[b.id] || {}; console.log(`  ${b.id} ok=${v.ok} model=${v.model || ''} ${v.ok === true ? '' : 'why=' + (v.why || '')}`); }
process.exit(pending().length ? 1 : 0);
