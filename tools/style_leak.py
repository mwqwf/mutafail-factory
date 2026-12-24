# -*- coding: utf-8 -*-
"""حارس «نطق التعليمات»: يمسك كل كتلةٍ نطق فيها النموذجُ توجيهَ الأداء الإنجليزي أو أيَّ كلامٍ إنجليزي
(درس الزلاقة 2026-09-28: قال الراوي «Say quickly…» بصوتٍ مسموع ثم حُرِّك على صوته).
الاستعمال: python style_leak.py <proj>
لكل كتلةٍ ممسوكة: تُسجَّل في audio/.plain.json (لا يُمسّ blocks.json)، ويُحذف صوتها ليُعاد توليده بلا توجيه.
(الأرك 2026-10-04: صار التوجيه في director «ملاحظاتٌ ثم TRANSCRIPT»، وكان الحارس يحذف style وحده فيُعاد التوجيه نفسه.)
رمز الخروج 1 إن أُمسك شيء (ليعاد التوليد والإصغاء قبل أي تحريك)، و0 إن كان الصوت نظيفاً."""
import json, os, re, sys

P = lambda *a: os.path.join(os.path.abspath(sys.argv[1]), *a)
# ⭐ أمر المالك 2026-11-22: إن نفدت مفاتيح الإصغاء تُكمَّل الكتل بـfaster-whisper قبل حارس التسريب
try:
    import asr_fill
    if asr_fill.needed(sys.argv[1]):
        asr_fill.fill(sys.argv[1])
except Exception as _e:
    print('⚠ تعذّر إكمال الإصغاء المحلي:', _e)
res = json.load(open(P('listen_results.json'), encoding='utf-8')) if os.path.exists(P('listen_results.json')) else {}
LATIN = re.compile(r'[A-Za-z]{3,}')
leak = []
for k, v in res.items():
    if not isinstance(v, dict) or v.get('ok') is not False: continue
    why, heard = str(v.get('why', '')), str(v.get('written', ''))
    if 'إنجليز' in why or 'انجليز' in why or 'توجيه' in why or 'تعليم' in why or LATIN.search(heard):
        leak.append(k)
if not leak:
    print('لا نطقَ لتعليماتٍ إنجليزية'); sys.exit(0)
# ⛔ عمّورية 2026-12-20: كان الحارس يحذف التوجيه من blocks.json نفسه، فتغيّرت بصمة النصّ بعد بوّابة ما قبل الإنتاج
#    وسقط المونتاج في آخره («تغيّر نص الحلقة بعد البوابة»). ⇒ النصّ لا يُمسّ؛ تُسجَّل الكتلة في audio/.plain.json
#    الذي يقرؤه gen25.js فيولّدها بنصّها وحده بلا توجيه، في هذا الشوط وما بعده (يعبر مع الصوت في الحالة).
os.makedirs(P('audio'), exist_ok=True)
try: plain = json.load(open(P('audio', '.plain.json'), encoding='utf-8'))
except Exception: plain = {}
for k in leak:
    plain[k] = 'style_leak'
json.dump(plain, open(P('audio', '.plain.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
shots = json.load(open(P('shots.json'), encoding='utf-8')) if os.path.exists(P('shots.json')) else []
for k in leak:
    for f in (P('audio', k + '.wav'),):
        if os.path.exists(f): os.remove(f)
    # مقطع الراوي المتزامن مع الصوت المعيب يُحذف أيضاً فيُعاد تحريكه على الصوت الجديد (لا شفاه على صوتٍ آخر)
    for s in shots:
        if s.get('lipsync') == k:
            for f in (P('clips', s['id'] + '_av.mp4'), P('clips', s['id'] + '.mp4')):
                if os.path.exists(f): os.remove(f)
    res.pop(k, None)
json.dump(res, open(P('listen_results.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('⛔ نطقٌ لتعليماتٍ إنجليزية في:', ' '.join(leak), '— أُزيل التوجيه وسيُعاد التوليد')
sys.exit(1)
