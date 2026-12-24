// اختبار سياسة مهلة الإصغاء (درس عمّورية 2026-12-20) — بلا شبكة
const assert = require('assert');
const { limits, breaker } = require('./listen_policy');

const d = limits({});
assert.ok(d.requestMs <= 180000, 'مهلة الطلب قصيرة');
assert.ok(d.groupMs <= 6 * 60000, 'مهلة الكتلة لا تعود إلى 15 دقيقة');
assert.ok(d.passMs <= 30 * 60000, 'للمرور سقف');
assert.strictEqual(limits({ LISTEN_REQUEST_MS: '9000' }).requestMs, 9000);
assert.strictEqual(limits({ LISTEN_REQUEST_MS: 'x' }).requestMs, d.requestMs);

const b = breaker(3);
b.timeout(); b.timeout(); b.success(); b.timeout(); b.timeout();
assert.strictEqual(b.tripped, false, 'النجاح يصفّر العدّ');
b.timeout();
assert.strictEqual(b.tripped, true, 'ثلاث مهل متتالية تقطع النموذج');
console.log('test_listen_policy: OK');
