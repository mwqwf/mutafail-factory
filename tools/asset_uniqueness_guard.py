# -*- coding: utf-8 -*-
"""حارس عدم تكرار الصور والأوصاف والصوت (أمر المالك 2026-12-16).

القاعدة: لا تتكرر الصورة نفسها مرتين في فلم واحد، ولا تُعاد صورة من فلم سابق (منشور أو محذوف من القناة)،
ولا يُعاد وصف صورة قريب من وصف سابق أو من وصف آخر في الفلم نفسه. أما الصوت (غير صوت الراوي) فيُمنع منه فقط
ما يوحي بقالب واحد: مقطع محيط أو مؤثر متطابق متصل ثلاث ثوانٍ فأكثر.

المراحل:
  prompts  قبل التوليد: أوصاف الصور في المشروع مقابل فهرس الأوصاف ومقابل بعضها.
  images   بعد التوليد وقبل المونتاج: صور المشروع مقابل صور الفهرس ومقابل بعضها.
  final    بعد المونتاج وقبل الرفع: إطارات الفلم أو الريل النهائي (صورة وصوت) مقابل الفهرس وداخل الفلم.
  all      المراحل الثلاث.

الاستعمال: python tools/asset_uniqueness_guard.py <projectDir> [--stage prompts|images|final|all] [--media ملف]
           python tools/asset_uniqueness_guard.py --media film.mp4 --film-id ID --stage final
لا مفتاح لتجاوز الحارس. كل فحص يُكتب في ops/guards/asset_uniqueness_log.jsonl.
"""
import datetime, difflib, json, os, re, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import asset_index as AI  # noqa: E402

INDEX = AI.INDEX
LOG = Path(os.environ.get("MUTAFAIL_UNIQUENESS_LOG") or (ROOT / "ops" / "guards" / "asset_uniqueness_log.jsonl"))

# ---- عتبات مضبوطة على أفلام القناتين المنشورة (انظر docs/ASSET_UNIQUENESS.md)
STRICT_P, STRICT_D = 8, 10        # مرشح قوي بالبصمتين
LOOSE_P, LOOSE_D = 16, 20         # مرشح واسع
MIN_RATIO, MIN_INL = 0.45, 40     # نسبة التطابقات الهندسية المتسقة وعددها (SIFT + homography)
CONT_INL = 25                    # إطاران متتاليان من اللقطة المتحركة نفسها إذا بلغ عدد التطابقات الهندسية هذا الحد
LOOSE_GC = 0.70                  # ارتباط الصورة بعد المحاذاة للمرشح الواسع
SAME_SHOT_GAP = 6.0              # ثانيتان متتاليتان أو تفصل بينهما لقطة متصلة واحدة
CARD_IOU, CARD_COV = 0.55, 0.85  # بطاقتا رقّ: نص مختلف إذا قلّ التطابق عن هذين
PROMPT_SIM, PROMPT_MIN_WORDS = 0.90, 8
PROMPT_FULL_SIM = 0.985
AUDIO_CORR, AUDIO_MIN_SEC = 0.65, 3.0
AUDIO_SILENCE_DB = -60.0

# ================================================================ السجل
def log_rows(rows):
    if not rows:
        return
    LOG.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    with open(LOG, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"التاريخ": now, **r}, ensure_ascii=False) + "\n")

# ================================================================ الصور
_sift = None
def _cv():
    import cv2
    global _sift
    if _sift is None:
        _sift = cv2.SIFT_create(nfeatures=3000)
    return cv2

def to_bgr(im, w=640, h=360):
    cv2 = _cv()
    a = np.asarray(im.convert("RGB"))[:, :, ::-1].copy()
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)

def sift_feats(bgr):
    cv2 = _cv()
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(2.0, (8, 8)).apply(g)
    return _sift.detectAndCompute(g, None)

def _aligned(fa, fb, a, b):
    cv2 = _cv()
    ka, da = fa; kb, db = fb
    if da is None or db is None or len(ka) < 12 or len(kb) < 12:
        return None
    bf = cv2.BFMatcher(cv2.NORM_L2)
    good = [m for m, n in (p for p in bf.knnMatch(da, db, k=2) if len(p) == 2) if m.distance < 0.75 * n.distance]
    if len(good) < 8:
        return None
    src = np.float32([ka[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kb[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    Hm, mask = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    if Hm is None or mask is None or not (0.5 < Hm[0, 0] < 2.0):
        return None
    h, w = b.shape[:2]
    wa = cv2.warpPerspective(a, Hm, (w, h))
    mk = cv2.warpPerspective(np.ones(a.shape[:2], np.uint8), Hm, (w, h))
    return wa, mk, int(mask.sum()), len(good)

def pair_metrics(A, B):
    """A وB: (bgr640, sift). يعيد أفضل اتجاه: inl, ratio, gc."""
    cv2 = _cv()
    best = dict(inl=0, ratio=0.0, gc=0.0)
    for (fa, a), (fb, b) in ((A, B), (B, A)):
        r = _aligned(fa, fb, a, b)
        if r is None:
            continue
        wa, mk, inl, good = r
        ratio = inl / max(1, good)
        ga = cv2.GaussianBlur(cv2.cvtColor(wa, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2.0)
        gb = cv2.GaussianBlur(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2.0)
        m = mk > 0
        gc = 0.0
        if m.mean() >= 0.25:
            u = ga[m] - ga[m].mean(); v = gb[m] - gb[m].mean()
            gc = float((u * v).sum() / (np.sqrt((u * u).sum() * (v * v).sum()) + 1e-9))
        if ratio > best["ratio"] or (ratio == best["ratio"] and gc > best["gc"]):
            best = dict(inl=inl, ratio=round(ratio, 3), gc=round(gc, 3))
    return best

def card_text_compare(a, b):
    """بطاقتا رقّ: يعيد (IoU للحبر، تغطية الحبر الأصغر)."""
    cv2 = _cv()
    W, H = 854, 480
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA)
    pa, _ = AI._paper_mask(a); pb, _ = AI._paper_mask(b)
    if pa is None or pb is None:
        return None
    ka, da = sift_feats(a); kb, db = sift_feats(b)
    if da is None or db is None:
        return None
    bf = cv2.BFMatcher()
    good = [m for m, n in (p for p in bf.knnMatch(da, db, k=2) if len(p) == 2) if m.distance < 0.75 * n.distance]
    if len(good) < 8:
        return None
    src = np.float32([ka[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kb[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    Hm, _ = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    if Hm is None:
        return None
    wa = cv2.warpPerspective(a, Hm, (W, H))
    wpa = cv2.warpPerspective(pa.astype(np.uint8), Hm, (W, H)) > 0
    pm = cv2.erode((wpa & pb).astype(np.uint8), np.ones((41, 41), np.uint8)) > 0
    def ink(img):
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        bg = cv2.medianBlur(g.astype(np.uint8), 41).astype(np.float32)
        return ((bg - g) > 14) & pm
    ia, ib = ink(wa), ink(b)
    k = np.ones((5, 5), np.uint8)
    iad = cv2.dilate(ia.astype(np.uint8), k) > 0
    ibd = cv2.dilate(ib.astype(np.uint8), k) > 0
    union = float((ia | ib).sum())
    iou = float(((ia & ibd) | (ib & iad)).sum()) / union if union > 10 else 1.0
    na, nb = int(ia.sum()), int(ib.sum())
    cov = 1.0
    if min(na, nb) > 10:
        cov = float((ia & ibd).sum()) / na if na < nb else float((ib & iad).sum()) / nb
    return round(iou, 3), round(cov, 3)

class Img:
    __slots__ = ("film", "key", "t", "p", "d", "blank", "card", "im", "_bgr", "_f")
    def __init__(self, film, key, im, t=None, p=None, d=None, blank=None, card=None):
        self.film, self.key, self.im, self.t = film, key, im, t
        self.p = AI.phash(im) if p is None else p
        self.d = AI.dhash(im) if d is None else d
        self.blank = AI.is_blank(im) if blank is None else blank
        self.card = card
        self._bgr = None; self._f = None
    @property
    def bgr(self):
        if self._bgr is None:
            self._bgr = to_bgr(self.im)
        return self._bgr
    @property
    def f(self):
        if self._f is None:
            self._f = sift_feats(self.bgr)
        return self._f
    def is_card(self):
        if self.card is None:
            cv2 = _cv()
            self.card = AI.is_card(cv2.cvtColor(np.asarray(self.im.convert("RGB")), cv2.COLOR_RGB2BGR))
        return self.card
    def label(self):
        return ("%s @%ss" % (self.film, self.t)) if self.t is not None else ("%s/%s" % (self.film, self.key))

def compare_images(a, b):
    """يعيد (مرشح؟، مكرر؟، تفاصيل)."""
    pd, dd = AI.ham(a.p, b.p), AI.ham(a.d, b.d)
    strict = pd <= STRICT_P and dd <= STRICT_D
    loose = pd <= LOOSE_P and dd <= LOOSE_D
    if not loose:
        # المرشح الواسع يشمل أيضًا التشابه الخشن
        ga = np.asarray(a.im.convert("L").resize((32, 18)), np.float32).ravel()
        gb = np.asarray(b.im.convert("L").resize((32, 18)), np.float32).ravel()
        ga -= ga.mean(); gb -= gb.mean()
        c = float((ga * gb).sum() / (np.sqrt((ga * ga).sum() * (gb * gb).sum()) + 1e-6))
        if c < 0.80:
            return False, False, None
    m = pair_metrics((a.f, a.bgr), (b.f, b.bgr))
    det = dict(p=pd, d=dd, strict=strict, **m)
    ok = m["ratio"] >= MIN_RATIO and m["inl"] >= MIN_INL and (strict or m["gc"] >= LOOSE_GC)
    if ok and a.is_card() and b.is_card():
        ct = card_text_compare(a.bgr, b.bgr)
        det["card_text"] = ct
        if ct is not None and ct[0] < CARD_IOU and ct[1] < CARD_COV:
            ok = False
            det["note"] = "بطاقتا رقّ بنصّين مختلفين"
    return True, ok, det

def _popcnt_matrix(a, b):
    a = np.asarray(a, np.uint64)[:, None]; b = np.asarray(b, np.uint64)[None, :]
    x = a ^ b
    return np.unpackbits(x.view(np.uint8)).reshape(x.shape[0], x.shape[1], 64).sum(axis=2)

def candidate_pairs(Q, R, same_list):
    """أزواج مرشحة بين Q وR بالبصمات والتشابه الخشن."""
    if not Q or not R:
        return []
    P = _popcnt_matrix([q.p for q in Q], [r.p for r in R])
    D = _popcnt_matrix([q.d for q in Q], [r.d for r in R])
    def small(x):
        g = np.asarray(x.im.convert("L").resize((32, 18)), np.float32).ravel(); g -= g.mean()
        return g / (np.sqrt((g * g).sum()) + 1e-6)
    C = np.stack([small(q) for q in Q]) @ np.stack([small(r) for r in R]).T
    cand = ((P <= LOOSE_P) & (D <= LOOSE_D)) | (C >= 0.80) | ((P <= STRICT_P) & (D <= STRICT_D))
    out = []
    for i, j in zip(*np.nonzero(cand)):
        if same_list and j <= i:
            continue
        if Q[i].blank or R[j].blank:
            continue
        out.append((int(i), int(j)))
    return out

def _continuous(a, b):
    """إطاران متتاليان من اللقطة المتحركة نفسها: بصمة قريبة أو تطابق هندسي متسق بين الإطارين."""
    if a.blank or b.blank:
        return a.blank and b.blank
    if AI.ham(a.p, b.p) <= 12 and AI.ham(a.d, b.d) <= 14:
        return True
    m = pair_metrics((a.f, a.bgr), (b.f, b.bgr))
    # الحركة والتقريب داخل اللقطة يخفضان نسبة التطابقات المتسقة، لكن عددها يبقى كبيرًا؛ القطع يخفضه إلى قرب الصفر
    return m["inl"] >= CONT_INL

def shot_ids(frames):
    """رقم اللقطة لكل إطار: اللقطة المتصلة تشمل الحركة والتقريب داخلها، وتنتهي عند القطع."""
    ids = [0] * len(frames)
    for k in range(1, len(frames)):
        ids[k] = ids[k - 1] if _continuous(frames[k - 1], frames[k]) else ids[k - 1] + 1
    return ids

def connected_same_shot(frames, shots, i, j):
    """هل الإطاران في اللقطة المتصلة نفسها (لا يفصل بينهما مشهد مختلف)؟"""
    if j - i <= 1:
        return True
    lo, hi = shots[i], shots[j]
    return all(s == lo for s in shots[i:j + 1]) and lo == hi

# ================================================================ الأوصاف
STOP = set("a an the of in on at to and or with from by for as is are was were be his her its their this that into over under near behind front toward towards up down out off one two three same very".split())
STYLE = re.compile(r"(\b\d+mm\b|\bf/\d|lens|depth of field|deep focus|shallow focus|rule-of-thirds|establishing shot|medium shot|close[- ]shot|close shot|insert detail|camera angle|eye-level camera|aerial view|low camera|high angle|parallax|negative space|layered foreground|cinematic|photoreal|palette|film grain|halation|dynamic range|16:9|9:16|widescreen|vertical)", re.I)
CONSTRAINT = re.compile(r"^(no |only |constraints|style|any |every |all human|adult men|protected|both hands|same face|natural five|not a frozen|clothing is loose|each |his face is never|seen only from behind or as a silhouette)", re.I)

def _sents(t):
    return [s.strip() for s in re.split(r"(?<=[.;:])\s+", t or "") if s.strip()]

class PromptModel:
    def __init__(self, boiler):
        self.boiler = set(boiler)
    def fit(self, texts, boiler_min=4):
        """يضيف جمل القالب المتكررة داخل أوصاف الفلم نفسه (إعداد المكان والحقبة) إلى جمل القالب."""
        import collections
        df = collections.Counter()
        for t in texts:
            df.update({x.strip().lower() for x in _sents(t)})
        self.boiler |= {x for x, c in df.items() if c >= boiler_min}
        return self
    def content(self, t):
        out = []
        for s in _sents(t):
            sl = s.lower()
            if sl in self.boiler or "narrator/narrator_ref" in sl or sl.startswith("the same contemporary muslim man"):
                continue
            if STYLE.search(s) and len(s) < 220:
                continue
            if CONSTRAINT.search(sl) and ("no " in sl or "behind" in sl or "silhouette" in sl):
                continue
            out.append(s)
        return " ".join(out)

def _toks(t):
    return re.findall(r"[a-z0-9'-]+", (t or "").lower())

def similarity_bound(model, a, b, _cache={}):
    """أعلى تشابه ممكن بين وصفين من عدد الكلمات المشتركة وحده (لا يقلّ أبدًا عن prompt_similarity).
    يغني عن المقارنة الكاملة حين لا يمكنها تغيير النتيجة: كان فحص 120 وصفًا أمام الأرشيف يستغرق دقائق."""
    import collections
    def bags(t):
        key = (id(model), len(model.boiler), t)
        if key not in _cache:
            c, f = _toks(model.content(t)), _toks(t)
            _cache[key] = (collections.Counter(c), len(c), collections.Counter(f), len(f))
        return _cache[key]
    ca, na, fa, la = bags(a)
    cb, nb, fb, lb = bags(b)
    x, y, n = (fa, fb, la + lb) if min(na, nb) < PROMPT_MIN_WORDS else (ca, cb, na + nb)
    return 2.0 * sum((x & y).values()) / n if n else 1.0

def prompt_similarity(model, a, b):
    ca, cb = _toks(model.content(a)), _toks(model.content(b))
    full = difflib.SequenceMatcher(None, _toks(a), _toks(b), autojunk=False).ratio()
    if min(len(ca), len(cb)) < PROMPT_MIN_WORDS:
        return full, full, len(ca), len(cb), "النص كاملًا (وصف قصير بعد طرح القالب)"
    r = difflib.SequenceMatcher(None, ca, cb, autojunk=False).ratio()
    return r, full, len(ca), len(cb), "مضمون الوصف بعد طرح جمل القالب"

SAME_IMAGE_REF = re.compile(r"^\s*(?:same image as|reuse|use the same image)\s+([A-Za-z]*\d+[a-z]?)\.(?:jpg|jpeg|png|webp)", re.I)

def image_ref(t):
    m = SAME_IMAGE_REF.search(t or "")
    return m.group(1).upper() if m else None

def prompt_repeat(model, a, b, ida=None, idb=None):
    """وصف يقول «same image as X» يعني إعادة الصورة نفسها: يُرفض إلا إذا قورن بالوصف X نفسه."""
    ra, rb = image_ref(a), image_ref(b)
    r, full, na, nb, how = prompt_similarity(model, a, b)
    if min(na, nb) < PROMPT_MIN_WORDS:
        return full >= PROMPT_FULL_SIM, full, how
    return r >= PROMPT_SIM, r, how

# ================================================================ الصوت
def _peaks(L, nb=(7, 3)):
    T, F = L.shape
    mx = L.copy()
    for dt in range(-nb[0], nb[0] + 1):
        for df in range(-nb[1], nb[1] + 1):
            S = np.full_like(L, -np.inf)
            t0s, t0d = max(0, dt), max(0, -dt)
            t1s, t1d = T - max(0, -dt), T - max(0, dt)
            f0s, f0d = max(0, df), max(0, -df)
            f1s, f1d = F - max(0, -df), F - max(0, df)
            S[t0d:t1d, f0d:f1d] = L[t0s:t1s, f0s:f1s]
            mx = np.maximum(mx, S)
    return L >= mx

def _constellation(L, fan=8, dt_max=30):
    import collections
    ts, fs = np.nonzero(_peaks(L))
    order = np.argsort(ts)
    ts, fs = ts[order], fs[order]
    hashes = collections.defaultdict(list)
    for i in range(len(ts)):
        cnt = 0
        for j in range(i + 1, len(ts)):
            dt = ts[j] - ts[i]
            if dt > dt_max:
                break
            if dt < 1:
                continue
            hashes[(int(fs[i]), int(fs[j]), int(dt))].append(int(ts[i]))
            cnt += 1
            if cnt >= fan:
                break
    return hashes

def _offsets(hA, hB, self_same=False, min_sep=25):
    import collections
    hist = collections.Counter()
    for h, ta in hA.items():
        tb = hB.get(h)
        if not tb or len(ta) * len(tb) > 4000:
            continue
        for a in ta:
            for b in tb:
                o = b - a
                if self_same and o < min_sep:
                    continue
                hist[o] += 1
    return hist

def _corr_series(LA, LB, off):
    TA, TB = LA.shape[0], LB.shape[0]
    t0 = max(0, -off); t1 = min(TA, TB - off)
    if t1 - t0 < 10:
        return None, None
    A = LA[t0:t1]; B = LB[t0 + off:t1 + off]
    Az = A - A.mean(axis=1, keepdims=True); Bz = B - B.mean(axis=1, keepdims=True)
    c = (Az * Bz).sum(axis=1) / (np.sqrt((Az * Az).sum(axis=1) * (Bz * Bz).sum(axis=1)) + 1e-9)
    return t0, c

def _runs(mask, min_len):
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None:
            start = i
        if (not m or i == len(mask) - 1) and start is not None:
            end = i if not m else i + 1
            if end - start >= min_len:
                out.append((start, end))
            start = None
    return out

def audio_matches(LA, lvA, LB, lvB, self_same=False):
    """مقاطع متطابقة متصلة مدتها AUDIO_MIN_SEC فأكثر بين طيفين. يعيد قائمة (ثانية أ، ثانية ب، المدة، الارتباط)."""
    if len(LA) < 30 or len(LB) < 30:
        return []
    hist = _offsets(_constellation(LA), _constellation(LB), self_same=self_same)
    sm = {o: sum(hist.get(o + d, 0) for d in (-2, -1, 0, 1, 2)) for o in hist}
    chosen = []
    for o, c in sorted(sm.items(), key=lambda kv: -kv[1]):
        if c < 8:
            break
        if any(abs(o - p) < 40 for p in chosen):
            continue
        chosen.append(o)
        if len(chosen) >= 25:
            break
    found = []
    need = int(AUDIO_MIN_SEC * 10)
    for oc in chosen:
        for o in range(oc - 3, oc + 4):
            if self_same and o < 25:
                continue
            t0, c = _corr_series(LA, LB, o)
            if c is None:
                continue
            cs = np.convolve(c, np.ones(11) / 11, mode="same")
            for s, e in _runs(cs >= AUDIO_CORR, need):
                ia = np.arange(t0 + s, t0 + e)
                ib = ia + o
                # الصمت الرقمي المتطابق لا يُعدّ تكرارًا
                if np.median(lvA[ia]) < AUDIO_SILENCE_DB or np.median(lvB[ib]) < AUDIO_SILENCE_DB:
                    continue
                found.append(((t0 + s) / 10.0, (t0 + s + o) / 10.0, (e - s) / 10.0, float(cs[s:e].mean())))
    # دمج المقاطع المتداخلة
    found.sort()
    merged = []
    for f in found:
        if merged and f[0] < merged[-1][0] + merged[-1][2] and abs(f[1] - merged[-1][1]) < merged[-1][2] + 1.0:
            if f[2] > merged[-1][2]:
                merged[-1] = f
            continue
        merged.append(f)
    return merged

# ================================================================ المشروع
def project_prompts(proj):
    proj = Path(proj)
    out = []
    for name in ("queue_items.json", "prompts.json"):
        p = proj / name
        if p.exists():
            out += AI._prompts_from(p)
    if (proj / "prompts").is_dir():
        out += AI._prompts_from(proj / "prompts")
    seen, res = set(), []
    for k, t in out:
        if (k, t) in seen:
            continue
        seen.add((k, t)); res.append((k, t))
    return res

def project_images(proj):
    from PIL import Image
    proj = Path(proj)
    res = []
    for d in ("img", "images"):
        p = proj / d
        if p.is_dir():
            for f in sorted(p.iterdir()):
                if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                    try:
                        res.append((f.name, Image.open(f).convert("RGB")))
                    except Exception:
                        pass
    return res

def project_film_ids(proj):
    ids = set()
    p = Path(proj) / "publish.json"
    if p.exists():
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            for k in ("video_id", "videoId", "youtube_id", "id"):
                if isinstance(d.get(k), str):
                    ids.add(d[k])
        except Exception:
            pass
    return ids

# ================================================================ الفحص
class Result:
    def __init__(self):
        self.rejects, self.rows, self.notes = [], [], []

def load_archive(exclude=()):
    rows, images = AI.load_frames(INDEX, with_images=True)
    arch = []
    for r in rows:
        if r["film"] in exclude:
            continue
        arch.append(Img(r["film"], r["k"], images[r["film"]][r["k"]], t=r["t"], p=AI.s2h(r["p"]), d=AI.s2h(r["d"]),
                        blank=r["blank"]))
    return arch

def check_prompts(proj, film, res, exclude_films=()):
    P = project_prompts(proj)
    if not P:
        res.notes.append("لا أوصاف صور في المشروع (queue_items.json أو prompts.json أو prompts/)")
        return
    bp = INDEX / "boilerplate.json"
    model = PromptModel(json.loads(bp.read_text(encoding="utf-8")) if bp.exists() else [])
    model.fit([t for _, t in P])
    arch = [r for r in AI.load_prompts(INDEX) if r["film"] not in exclude_films]
    hits = 0
    for k, t in P:
        if image_ref(t):
            hits += 1
            res.rejects.append("وصف الصورة %s يحيل إلى صورة أخرى («same image as») أي يعيد الصورة نفسها. الإصلاح: اكتب وصفًا لصورة جديدة بمشهد وتكوين مختلفين." % k)
            res.rows.append({"الفلم": film, "المرحلة": "prompts", "النوع": "وصف", "الموضع": k, "المطابق": "صورة %s في الفلم نفسه" % image_ref(t),
                             "التشابه": 1.0, "القرار": "رفض", "الإصلاح": "وصف جديد لصورة جديدة"})
    P = [(k, t) for k, t in P if not image_ref(t)]
    arch = [r for r in arch if not image_ref(r["text"])]
    for i, (k, t) in enumerate(P):
        best = None
        for r in arch:
            bound = similarity_bound(model, t, r["text"])
            if best is not None and bound <= best[0] and bound < PROMPT_SIM:
                continue
            rep, s, how = prompt_repeat(model, t, r["text"], k, r["id"])
            if best is None or s > best[0]:
                best = (s, r, how)
            if rep:
                hits += 1
                msg = ("وصف الصورة %s يشبه وصفًا سابقًا: الفلم %s، الوصف %s (التشابه %.2f، %s). "
                       "الإصلاح: أعد كتابة الوصف بمشهد وتكوين وفعل مختلف، لا بتغيير كلمات الأسلوب." % (k, r["film"], r["id"], s, how))
                res.rejects.append(msg)
                res.rows.append({"الفلم": film, "المرحلة": "prompts", "النوع": "وصف", "الموضع": k, "المطابق": "%s/%s" % (r["film"], r["id"]),
                                 "التشابه": round(s, 3), "القرار": "رفض", "الإصلاح": "وصف جديد بمشهد وتكوين مختلفين"})
        for j in range(i):
            k2, t2 = P[j]
            if similarity_bound(model, t, t2) < PROMPT_SIM:
                continue
            rep, s, how = prompt_repeat(model, t, t2, k, k2)
            if rep:
                hits += 1
                res.rejects.append("وصف الصورة %s يشبه وصف الصورة %s في الفلم نفسه (التشابه %.2f). الإصلاح: غيّر مشهد إحداهما وتكوينها." % (k, k2, s))
                res.rows.append({"الفلم": film, "المرحلة": "prompts", "النوع": "وصف", "الموضع": k, "المطابق": "%s/%s (الفلم نفسه)" % (film, k2),
                                 "التشابه": round(s, 3), "القرار": "رفض", "الإصلاح": "وصف جديد بمشهد وتكوين مختلفين"})
        if best is not None:
            res.rows.append({"الفلم": film, "المرحلة": "prompts", "النوع": "وصف", "الموضع": k, "المطابق": "%s/%s" % (best[1]["film"], best[1]["id"]),
                             "التشابه": round(best[0], 3), "القرار": "اجتاز (أقرب وصف)", "الإصلاح": ""})
    res.notes.append("الأوصاف: %d وصفًا، %d تطابق مرفوض" % (len(P), hits))

def scene_returns(shots):
    """مشهد يعود بعد أن قطعته صورة أخرى: التصدير يرفضه حتمًا، فيُعرف من shots.json قبل أي توليد (خيبر 2026-12-22: 14 مشهدًا)."""
    runs = []
    for s in shots:
        f = Path(str(s.get("file") or "")).stem
        if not f:
            continue
        if runs and runs[-1][0] == f:
            runs[-1][1].append(s["id"])
        else:
            runs.append((f, [s["id"]]))
    seen, out = {}, []
    for f, ids in runs:
        if f in seen:
            out.append((f, seen[f], ids[0]))
        else:
            seen[f] = ids[0]
    return out

def check_returns(proj, film, res):
    p = Path(proj) / "shots.json"
    if not p.exists():
        return
    for f, a, b in scene_returns(json.loads(p.read_text(encoding="utf-8"))):
        res.rejects.append("المشهد %s ظهر في %s ويعود في %s بعد صورة أخرى. الإصلاح: صورة جديدة للموضع الثاني أو ضمّه إلى الأول." % (f, a, b))
        res.rows.append({"الفلم": film, "المرحلة": "prompts", "النوع": "عودة مشهد", "الموضع": b, "المطابق": "%s (الفلم نفسه)" % a,
                         "التشابه": 1.0, "القرار": "رفض", "الإصلاح": "صورة جديدة"})

def check_images(proj, film, res, exclude_films=()):
    from PIL import Image
    I = project_images(proj)
    if not I:
        res.notes.append("لا صور مولّدة في المشروع (img/ أو images/)")
        return
    Q = [Img(film, k, im) for k, im in I]
    arch = load_archive(exclude_films)
    hits = 0
    for i, j in candidate_pairs(Q, arch, False):
        c, dup, det = compare_images(Q[i], arch[j])
        if dup:
            hits += 1
            res.rejects.append("الصورة %s مطابقة لصورة سابقة: %s (النسبة الهندسية %.2f، الارتباط %.2f). الإصلاح: ولّد صورة جديدة بمشهد أو تكوين مختلف."
                               % (Q[i].key, arch[j].label(), det["ratio"], det["gc"]))
            res.rows.append({"الفلم": film, "المرحلة": "images", "النوع": "صورة", "الموضع": Q[i].key, "المطابق": arch[j].label(),
                             "التشابه": det, "القرار": "رفض", "الإصلاح": "صورة جديدة بمشهد أو تكوين مختلف"})
    for i, j in candidate_pairs(Q, Q, True):
        c, dup, det = compare_images(Q[i], Q[j])
        if dup:
            hits += 1
            res.rejects.append("الصورتان %s و%s في الفلم نفسه متطابقتان (النسبة الهندسية %.2f). الإصلاح: استبدل إحداهما بصورة جديدة."
                               % (Q[i].key, Q[j].key, det["ratio"]))
            res.rows.append({"الفلم": film, "المرحلة": "images", "النوع": "صورة", "الموضع": Q[i].key, "المطابق": "%s/%s (الفلم نفسه)" % (film, Q[j].key),
                             "التشابه": det, "القرار": "رفض", "الإصلاح": "استبدال إحدى الصورتين"})
    res.rows.append({"الفلم": film, "المرحلة": "images", "النوع": "صورة", "الموضع": "كل الصور (%d)" % len(Q), "المطابق": "",
                     "التشابه": "", "القرار": "رفض" if hits else "اجتاز", "الإصلاح": ""})
    res.notes.append("الصور المولّدة: %d صورة، %d تطابق مرفوض" % (len(Q), hits))

def check_media(media, film, res, exclude_films=(), check_audio=True):
    frames = [Img(film, k, im, t=t) for k, (t, im) in enumerate(AI.sample_frames(media))]
    shots = shot_ids(frames)
    arch = load_archive(exclude_films)
    hits = 0
    seen = set()
    for i, j in candidate_pairs(frames, arch, False):
        c, dup, det = compare_images(frames[i], arch[j])
        if dup:
            key = (shots[i], arch[j].film, arch[j].key // 3)
            if key in seen:
                continue
            seen.add(key)
            hits += 1
            res.rejects.append("عند الثانية %s صورة مطابقة لصورة سابقة: %s (النسبة الهندسية %.2f، الارتباط %.2f). الإصلاح: استبدل اللقطة بصورة جديدة."
                               % (frames[i].t, arch[j].label(), det["ratio"], det["gc"]))
            res.rows.append({"الفلم": film, "المرحلة": "final", "النوع": "صورة", "الموضع": "الثانية %s" % frames[i].t, "المطابق": arch[j].label(),
                             "التشابه": det, "القرار": "رفض", "الإصلاح": "استبدال اللقطة"})
    inside = set()
    for i, j in candidate_pairs(frames, frames, True):
        if connected_same_shot(frames, shots, i, j):
            continue
        c, dup, det = compare_images(frames[i], frames[j])
        if dup:
            key = (shots[i], shots[j])
            if key in inside:
                continue
            inside.add(key)
            hits += 1
            res.rejects.append("الصورة عند الثانية %s مكررة داخل الفلم عند الثانية %s (النسبة الهندسية %.2f). الإصلاح: استبدل إحدى اللقطتين."
                               % (frames[i].t, frames[j].t, det["ratio"]))
            res.rows.append({"الفلم": film, "المرحلة": "final", "النوع": "صورة", "الموضع": "الثانية %s" % frames[j].t,
                             "المطابق": "%s @%ss (الفلم نفسه)" % (film, frames[i].t), "التشابه": det, "القرار": "رفض", "الإصلاح": "استبدال إحدى اللقطتين"})
    res.notes.append("الإطارات النهائية: %d إطارًا، %d لقطة، %d تطابق صورة مرفوض" % (len(frames), shots[-1] + 1 if shots else 0, hits))
    if check_audio:
        check_audio_media(media, film, res, exclude_films)

def check_audio_media(media, film, res, exclude_films=()):
    LA, lvA = AI.audio_features(AI.load_audio(media))
    hits = 0
    adir = INDEX / "audio"
    for p in sorted(adir.glob("*.npz")) if adir.exists() else []:
        vid = p.stem
        if vid in exclude_films:
            continue
        LB, lvB = AI.audio_load(p)
        for ta, tb, dur, corr in audio_matches(LA, lvA, LB, lvB):
            hits += 1
            res.rejects.append("صوت محيط/مؤثر من الثانية %.1f (%.1f ث) مطابق لصوت في فلم سابق %s عند الثانية %.1f (الارتباط %.2f). الإصلاح: استبدل هذا المقطع الصوتي بمؤثر أو محيط آخر."
                               % (ta, dur, vid, tb, corr))
            res.rows.append({"الفلم": film, "المرحلة": "final", "النوع": "صوت", "الموضع": "الثانية %.1f" % ta, "المطابق": "%s @%.1fs" % (vid, tb),
                             "التشابه": {"المدة": dur, "الارتباط": round(corr, 3)}, "القرار": "رفض", "الإصلاح": "استبدال المقطع الصوتي"})
    for ta, tb, dur, corr in audio_matches(LA, lvA, LA, lvA, self_same=True):
        hits += 1
        res.rejects.append("صوت محيط/مؤثر من الثانية %.1f مكرر داخل الفلم عند الثانية %.1f (%.1f ث، الارتباط %.2f). الإصلاح: استبدل أحد المقطعين."
                           % (tb, ta, dur, corr))
        res.rows.append({"الفلم": film, "المرحلة": "final", "النوع": "صوت", "الموضع": "الثانية %.1f" % tb, "المطابق": "%s @%.1fs (الفلم نفسه)" % (film, ta),
                         "التشابه": {"المدة": dur, "الارتباط": round(corr, 3)}, "القرار": "رفض", "الإصلاح": "استبدال أحد المقطعين"})
    res.rows.append({"الفلم": film, "المرحلة": "final", "النوع": "صوت", "الموضع": "كامل الملف", "المطابق": "", "التشابه": "",
                     "القرار": "رفض" if hits else "اجتاز", "الإصلاح": ""})
    res.notes.append("الصوت: %d تطابق مرفوض" % hits)

def find_media(proj, report=None):
    proj = Path(proj)
    if report and report.get("file"):
        p = proj / report["file"]
        if p.exists():
            return p
    for pat in ("out/*.mp4", "*.mp4", "export/*.mp4"):
        fs = sorted(proj.glob(pat), key=lambda p: -p.stat().st_mtime)
        if fs:
            return fs[0]
    return None

def run(proj=None, stage="all", media=None, film=None, log=True, ns_exclude=()):
    t0 = time.time()
    res = Result()
    if not (INDEX / "films.json").exists():
        res.rejects.append("فهرس الأصول ops/asset_index غير موجود؛ لا يمكن التحقق من عدم التكرار")
        return res
    film = film or (Path(proj).name if proj else Path(media).stem)
    excl = project_film_ids(proj) if proj else set()
    if film:
        excl.add(film)
    if ns_exclude:
        excl |= set(ns_exclude)
    if stage in ("prompts", "all") and proj:
        check_prompts(proj, film, res, excl)
        check_returns(proj, film, res)
    if stage in ("images", "all") and proj:
        check_images(proj, film, res, excl)
    if stage in ("final", "all"):
        m = Path(media) if media else (find_media(proj) if proj else None)
        if m is None:
            if stage == "final":
                res.rejects.append("لا ملف فلم نهائي لفحصه")
        else:
            check_media(m, film, res, excl)
    res.notes.append("الزمن %.1f ث" % (time.time() - t0))
    if log:
        log_rows(res.rows)
    return res

def require_export(root, media, report=None):
    """يُستدعى من production_review.check_export قبل الرفع: يفحص الفلم أو الريل النهائي كاملًا."""
    res = run(root, "all", media=media)
    if res.rejects:
        raise ValueError("حارس عدم تكرار الصور والأوصاف والصوت رفض التصدير (%d): %s" % (len(res.rejects), " | ".join(res.rejects[:6])))

def main(argv=None):
    import argparse
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("project", nargs="?")
    a.add_argument("--stage", default="all", choices=["prompts", "images", "final", "all"])
    a.add_argument("--media")
    a.add_argument("--film-id")
    a.add_argument("--no-log", action="store_true")
    a.add_argument("--exclude", nargs="*", default=[], help="معرّفات أفلام في الفهرس تُستثنى (نسخ الفلم نفسه)")
    ns = a.parse_args(argv)
    if not ns.project and not ns.media:
        a.error("يلزم مجلد مشروع أو --media")
    res = run(ns.project, ns.stage, ns.media, ns.film_id, log=not ns.no_log, ns_exclude=ns.exclude)
    for n in res.notes:
        print("·", n)
    if res.rejects:
        print("⛔ حارس عدم التكرار: %d رفض" % len(res.rejects))
        for r in res.rejects:
            print("  ·", r)
        return 1
    print("✅ حارس عدم التكرار: لا صورة ولا وصف ولا صوت محيط مكرر")
    return 0

if __name__ == "__main__":
    sys.exit(main())
