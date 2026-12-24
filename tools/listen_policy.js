// سياسة المهلة في الإصغاء — درس عمّورية 2026-12-20:
// 46 كتلة من 125 سقطت بـ«مهلة منتهية» في المرور الأول. كل طلب معلّق كان ينتظر 10 دقائق،
// وكل كتلة 15 دقيقة، ثم تُعاد سبع مرات بالنماذج التالية، فبقيت الخطوة ② ساعتين وأكثر.
// الحل: طلب أقصر يُعاد بسرعة، وسقف زمني للمرور كله، وقاطع يترك النموذج المتعثّر
// للنموذج التالي في السلسلة بدل انتظاره.
const num = (v, d) => { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : d; };

function limits(env = process.env) {
  return {
    requestMs: num(env.LISTEN_REQUEST_MS, 150000),        // مهلة الطلب الواحد
    groupMs: num(env.LISTEN_GROUP_MS, 6 * 60000),         // مهلة الكتلة بكل محاولاتها
    passMs: num(env.LISTEN_PASS_MS, 25 * 60000),          // سقف المرور الواحد بنموذج واحد
    stallAfter: num(env.LISTEN_STALL_AFTER, 8),           // مهل متتالية بلا نجاح تقطع النموذج
  };
}

// قاطع التعثّر: يعدّ المهل المتتالية، وأي ردّ ناجح يصفّره.
function breaker(stallAfter) {
  let streak = 0, tripped = false;
  return {
    timeout() { streak += 1; if (streak >= stallAfter) tripped = true; },
    success() { streak = 0; },
    get tripped() { return tripped; },
    get streak() { return streak; },
  };
}

module.exports = { limits, breaker };
