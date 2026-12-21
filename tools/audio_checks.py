# -*- coding: utf-8 -*-
"""فحوص الصوت الآلية بعد التوليد (دروس «اليرموك» 2026-09-27) — تُسقط الشوط عند أيّ خلل.
الاستعمال: python tools/audio_checks.py <proj>
١) الترويسة: لا RIFF مكرّرة (طقطقة كل كتلة) ولا ضجيج في أوّل 240 عيّنة.
٢) الإيقاع: ث/حرف بين 0.09 و0.19 (توجيه الأداء المنطوق يضاعفه) — والشعر 3–10 ث للبيت.
٣) النقرات المعزولة: قفزة > 8000 بعد صمت.
٤) الطول: لا يتجاوز تقدير اللقطة بأكثر من ثانيتين ونسبة 1.15 (أمر 2026-11-22).
يكتب <proj>/audio_checks.json ويخرج بـ1 إن وُجد خلل (الكتل المعيبة تُحذف لتُعاد)."""
import io, json, os, re, sys, wave
import numpy as np

PROJ = sys.argv[1]
blocks = json.load(io.open(os.path.join(PROJ, 'blocks.json'), encoding='utf-8'))
DIAC = re.compile(r'[ً-ْ\s\.،؛:!؟«»\-]')
bad = {}
# ⭐ مؤتة 2026-10-06 (الشوط 96): n_051 وn_105 جاءتا أبطأ من الحدّ بنحو الربع في ستّ محاولاتٍ وسبع، فأُعيدتا حتى نفدت الحصّة.
#    البطء الثابت إلقاءٌ متمهّل لا توجيهٌ منطوق: ذاك يكشفه حارس ②ب بالاستماع، والإصغاء ② يطابق الكلام بالنصّ.
#    ⇒ عدّاد البطء لكلّ كتلة في audio/.pace_tries.json (يعبر بين الأشواط مع الصوت)، والبطء دون SLOW_SOFT ضعف الحدّ
#    يُقبل من المحاولة الثانية المتتالية ويُسمّى للإصغاء، ولا يُعاد. وما فوقه يبقى معيباً.
SLOW_SOFT = float(os.environ.get('PACE_SLOW_SOFT', '1.5'))
TRIES_F = os.path.join(PROJ, 'audio', '.pace_tries.json')
try: tries = json.load(io.open(TRIES_F, encoding='utf-8'))
except Exception: tries = {}
slow_ok = {}
PAD = 0.06                                          # صمتٌ قبل كلامٍ يبدأ فوراً (ث)


def fix_start(f, a, r):
    """يصلح أوّل الكتلة في مكانه ويعيد العيّنات: نقرةٌ ثمّ صمت ⇐ تصفير، وكلامٌ فوريّ ⇐ صمت PAD وتلاشٍ داخل 5 م.ث."""
    a = a.copy()
    if np.abs(a[240:2400]).max() < 1500:            # ضجيج ترويسة يليه صمت
        a[:240] = 0
    else:                                           # بداية كلام
        n = max(1, int(r * 0.005)); a[:n] = (a[:n] * np.linspace(0, 1, n)).astype(int)
        a = np.concatenate([np.zeros(int(r * PAD), dtype=int), a])
    w0 = wave.open(f); ch, sw = w0.getnchannels(), w0.getsampwidth(); w0.close()
    w1 = wave.open(f, 'wb'); w1.setnchannels(ch); w1.setsampwidth(sw); w1.setframerate(r)
    w1.writeframes(np.clip(a, -32768, 32767).astype(np.int16).tobytes()); w1.close()
    return a


for b in blocks:
    f = os.path.join(PROJ, 'audio', b['id'] + '.wav')
    if not os.path.exists(f): bad[b['id']] = 'غائب'; continue
    # كتلةٌ قُصّ أولها (lead_cut) مربوطةٌ بمقطع راوٍ مدفوع الثمن: إعادة توليدها تُفسد مزامنة الشفاه ⇒ لا تُحكم بالإيقاع
    if b.get('lead_cut'): continue
    raw = open(f, 'rb').read()
    if raw[44:48] == b'RIFF':                       # إصلاحٌ فوريّ لا إعادة توليد
        open(f, 'wb').write(raw[44:])
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(int); r = w.getframerate()
    d = len(a) / r; chars = len(DIAC.sub('', b['text']))
    if np.abs(a[:240]).max() > 1500:
        # ⭐ عمّورية 2026-12-19 (الشوط 50525913329): نموذج 3.8 يبدأ الكلام في أوّل 10 م.ث بلا صمت، فكان هذا الفحص يعدّ بداية
        #    الكلام «ضجيجاً» ويحذف ثماني كتلٍ سليمة ويعيد توليدها عشرات المرّات حتى نفدت الحصّة. ⇒ إصلاحٌ فوريّ لا إعادة توليد:
        #    نقرةٌ يليها صمت (ضجيج الترويسة الحقيقيّ) تُصفَّر، وبدايةُ كلامٍ تُسبق بصمتٍ قصير وتلاشٍ داخل، ثمّ يُكمل الفحص.
        a = fix_start(f, a, r); open(f + '.fs', 'w').close()
    # بداية الكلام بعد الصمت المضاف ليست «نقرةً معزولة»: يُتخطّى ما قبلها كما يُتخطّى أوّل 240 عيّنة في الكتلة غير المصلحة
    skip = 240 + (int(r * PAD) + 240 if os.path.exists(f + '.fs') else 0)
    if np.abs(a[:240]).max() > 1500: bad[b['id']] = 'ضجيج في البداية'
    elif b.get('role') == 'P':
        # البيت بشطريه 3–10 ث، والشطر الواحد (بلا «…») 1.5–6 ث (مؤتة: «أَلَا خَالِدٌ فِي الْقَوْمِ لَيْسَ لَهُ مِثْلُ»)
        lo, hi = (3, 10) if '…' in b['text'] else (1.5, 6)
        if not lo <= d <= hi: bad[b['id']] = 'بيت شعر %.1f ث (توجيه منطوق؟)' % d
    # الجملُ القصيرة (حوار الشخصيات 2026-09-27: «فقال ربعي:»، «ببايه!») يغلب فيها صمتُ الطرفين، فيُسمح بنحو 1.2 ث زائدة
    elif chars:
        pace, hi = d / chars, 0.19 + 1.2 / chars
        soft = hi < pace <= hi * SLOW_SOFT
        if 0.09 <= pace <= hi: tries.pop(b['id'], None)
        elif soft and tries.get(b['id'], 0) >= 1:
            tries[b['id']] += 1; slow_ok[b['id']] = round(pace, 3)
        else:
            if soft: tries[b['id']] = tries.get(b['id'], 0) + 1
            bad[b['id']] = 'إيقاع %.3f ث/حرف' % pace
    dd = np.abs(np.diff(a)); idx = np.where(dd > 8000)[0]
    iso = [i for i in idx if i > skip and np.abs(a[i - 240:i - 24]).max() < 2000]
    if len(iso) > 1 and not os.path.exists(f + '.dc'):
        # إزالة النقرات بالمرشّح قبل الحكم بالحذف: نقرات Schedar في جملة d_016 بقيت بعد ست إعادات (الزلاقة 2026-09-28)
        import subprocess as sp
        sp.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', 'adeclick=w=55:o=75,adeclip', f + '.tmp.wav'], check=True)
        os.replace(f + '.tmp.wav', f); open(f + '.dc', 'w').close()
        w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(int)
        dd = np.abs(np.diff(a)); idx = np.where(dd > 8000)[0]
        iso = [i for i in idx if i > skip and np.abs(a[i - 240:i - 24]).max() < 2000]
    if len(iso) > 1: bad.setdefault(b['id'], 'نقرات معزولة %d' % len(iso))
# ⛔ عمّورية 2026-12-20: اثنتا عشرة كتلة قُرئت جملتها مرّتين (إيقاعها ضعف وسيط الفيلم تقريباً) فمرّت كلّها:
#    الحدّ المطلق للإيقاع يقبل البطء «اللّيّن» من المحاولة الثانية، والإصغاء لم يمسك إلا خمساً منها.
#    ⇒ الكتلة التي يبلغ إيقاعها REPEAT_RATIO من وسيط إيقاع الفيلم نفسه تُعدّ تكراراً محتملاً، لا يقبلها البطء اللّيّن،
#    وتُعاد بنصّها وحده بلا توجيه (gen25.js يقرأ «تكرار»). ويحميها سقف الإعادة أدناه من حرق الحصّة.
REPEAT_RATIO = float(os.environ.get('AUDIO_REPEAT_RATIO', '1.7'))
_paces = {}
for b in blocks:
    f = os.path.join(PROJ, 'audio', b['id'] + '.wav')
    ch = len(DIAC.sub('', b['text']))
    if os.path.exists(f) and ch >= 8 and not b.get('lead_cut') and b.get('role') != 'P':
        w = wave.open(f); _paces[b['id']] = w.getnframes() / float(w.getframerate()) / ch; w.close()
if len(_paces) >= 10:
    _med = float(np.median(list(_paces.values())))
    for i, p in _paces.items():
        if p >= _med * REPEAT_RATIO:
            bad[i] = 'تكرار محتمل: إيقاع %.3f ث/حرف (×%.2f من وسيط الفيلم)' % (p, p / _med)
            slow_ok.pop(i, None)

# ⭐ أمر المالك 2026-11-22: بوّابة الطول بعد TTS (أجنادين: 71 كتلة قُدّرت 499 ث وجاءت 616.8 ث)
#    الكتلة التي تتجاوز تقديرها بأكثر من LENGTH_SLACK ثانية وLENGTH_RATIO تُعاد. بلا تقدير تُتخطّى (اختبارات الوحدة).
LENGTH_SLACK = float(os.environ.get("AUDIO_LENGTH_SLACK", "2.0"))
LENGTH_RATIO = float(os.environ.get("AUDIO_LENGTH_RATIO", "1.15"))

def _block_est(b, shots):
    if b.get("est_dur") or b.get("target_dur") or b.get("duration"):
        try:
            return float(b.get("est_dur") or b.get("target_dur") or b.get("duration"))
        except (TypeError, ValueError):
            pass
    if not shots:
        return None
    tot = 0.0
    hit = False
    for s in shots:
        if b["id"] in (s.get("blocks") or []):
            hit = True
            try:
                tot += float(s.get("est_dur") or s.get("duration") or s.get("hold") or 0)
            except (TypeError, ValueError):
                pass
    return tot if hit and tot > 0 else None

_shots = []
_sp = os.path.join(PROJ, "shots.json")
if os.path.exists(_sp):
    try:
        _shots = json.load(io.open(_sp, encoding="utf-8"))
    except ValueError:
        _shots = []
_over = {}
for b in blocks:
    if b["id"] in bad or b.get("lead_cut") or b.get("role") == "P":
        continue
    f = os.path.join(PROJ, "audio", b["id"] + ".wav")
    if not os.path.exists(f):
        continue
    est = _block_est(b, _shots)
    if not est:
        continue
    w = wave.open(f); act = w.getnframes() / float(w.getframerate()); w.close()
    if act > est + LENGTH_SLACK and act > est * LENGTH_RATIO:
        bad[b["id"]] = "أطول من التقدير %.1f ث (الصوت %.1f ث)" % (est, act)
        _over[b["id"]] = (est, act)
if _over:
    print("⚠ بوّابة الطول: %d كتلة تجاوزت التقدير" % len(_over))

# ⭐ سقف الإعادة (أمر المالك 2026-12-19 بعد عمّورية: «تأكّد أنه لن يتكرّر في أيّ فيلم»): الكتلة التي يُعاد توليدها لعيبٍ آليّ
#    MAX_REGEN مرّاتٍ متتالية (عبر الأشواط، في audio/.defect_tries.json) لا تُحذف بعدها، بل تُحفظ وتُسمّى للإصغاء وأذن المالك
#    في audio_checks_held.json. فلا يحرق فحصٌ واحدٌ حصّة اليوم كلّها على كتلٍ قليلة. «غائب» لا يُعدّ.
MAX_REGEN = int(os.environ.get('AUDIO_MAX_REGEN', '3'))
DEF_F = os.path.join(PROJ, 'audio', '.defect_tries.json')
try: dtries = json.load(io.open(DEF_F, encoding='utf-8'))
except Exception: dtries = {}
held = {}
for b in blocks:
    k = b['id']
    if k not in bad: dtries.pop(k, None); continue
    if bad[k] == 'غائب': continue
    dtries[k] = dtries.get(k, 0) + 1
    if dtries[k] > MAX_REGEN:
        held[k] = bad.pop(k)
if held:
    print('⚠ كتلٌ بلغت سقف الإعادة (%d) فحُفظت للإصغاء لا للحذف:' % MAX_REGEN, held)
json.dump(held, io.open(os.path.join(PROJ, 'audio_checks_held.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if os.path.isdir(os.path.dirname(DEF_F)):
    json.dump(dtries, io.open(DEF_F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(bad, io.open(os.path.join(PROJ, 'audio_checks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if os.path.isdir(os.path.dirname(TRIES_F)):
    json.dump(tries, io.open(TRIES_F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('فحوص الصوت: %d كتلة · معيب %d %s' % (len(blocks), len(bad), bad))
if slow_ok: print('⚠ إيقاعٌ بطيء مقبول من المحاولة الثانية المتتالية (للإصغاء وأذن المالك):', slow_ok)
for k in bad:                                       # تُحذف لتُولَّد من جديد في الشوط التالي
    p = os.path.join(PROJ, 'audio', k + '.wav')
    if os.path.exists(p): os.remove(p)
    if os.path.exists(p + '.dc'): os.remove(p + '.dc')
    if os.path.exists(p + '.fs'): os.remove(p + '.fs')
# REEL_SOFT=1: كتلُ الريلزات (r_) الناقصة لا توقف الفيلم (عين جالوت 2026-09-29: كتلة ريلزٍ واحدة
# نفدت حصّتها فأسقطت شوطاً ولّد 192 كتلة ولم يبلغ التحريك). ما عداها يبقى مانعاً.
# ⭐ درس عمّورية 2026-12-21: الأفلام التي انفجرت 73–82 كلمة في الدقيقة بوقفاتها، وعمّورية 99 بلا وقفات فجاء الصوت لاهثاً
#    غير مهيب. يُقاس الفيلم كلّه هنا بعد TTS وقبل الصور والتحريك (لا عند المونتاج)، ولا تُحذف كتلة: العلاج توجيهٌ أبطأ
#    وأثقل للراوي في blocks.json ثم إعادة الصوت (formula_gate يمسك التوجيه قبل التوليد أصلاً).
PACE_MAX = float(os.environ.get('AUDIO_PACE_MAX_WPM', '90'))
_GAP = float(os.environ.get('MONT_GAP', '0.30'))
_wn, _sec = 0, 0.0
for b in blocks:
    if b['id'].startswith('r_') or b.get('role') not in (None, 'N'):
        continue
    f = os.path.join(PROJ, 'audio', b['id'] + '.wav')
    if not os.path.exists(f):
        continue
    w = wave.open(f); _sec += w.getnframes() / float(w.getframerate()) + _GAP; w.close()
    _wn += len(re.findall(r'[\u0621-\u064A]+', re.sub(r'[\u064B-\u0652\u0670]', '', b.get('text', ''))))
if _sec > 60:
    _wpm = _wn / (_sec / 60)
    print('إيقاع الراوي: %.0f كلمة في الدقيقة بالوقفات (الحدّ %.0f؛ الناجحة 73–82)' % (_wpm, PACE_MAX))
    if _wpm > PACE_MAX and os.environ.get('AUDIO_PACE_SKIP') != '1':
        print('⛔ الراوي أسرع من الحدّ: أبطئ توجيهه وأثقله في blocks.json (Pace: measured, Style: grave and epic) وأعد الصوت')
        sys.exit(1)
if bad and os.environ.get('REEL_SOFT') and all(k.startswith('r_') for k in bad):
    print('⚠ كتلُ ريلز ناقصة لا توقف الفيلم:', sorted(bad)); sys.exit(0)
sys.exit(1 if bad else 0)
