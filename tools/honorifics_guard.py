# -*- coding: utf-8 -*-
"""حارس الصلاة والترضي والترحم — أمر المالك 2026-12-16.

يفحص السيناريو ونص الراوي والترجمات والوصف والعناوين والتعليقات المصاحبة:
  1) كل ذكر للنبي ﷺ بأي اسم أو لقب (محمد، رسول الله، النبي، نبينا، المصطفى…) تتبعه الصلاة عليه
     خلال ست كلمات. في نص الراوي المنطوق تُكتب الصلاة كاملة «صلى الله عليه وسلم» لتُنطق،
     والرمز ﷺ مقبول في المكتوب غير المنطوق (الوصف، العنوان، التعليق، البطاقة).
  2) كل ذكر لصحابي من القائمة تتبعه «رضي الله عنه/عنها/عنهما/عنهم/عنهن» بحسب الجنس والعدد.
  3) كل ذكر لعَلَم مسلم سنّي غير صحابي من القائمة (صلاح الدين، قطز، يوسف بن تاشفين، محمد الفاتح،
     العلماء…) يتبعه «رحمه الله/رحمها الله/رحمهم الله».
  4) الأنبياء غير محمد ﷺ يُقال فيهم «عليه السلام»، ولا يُصلّى بصيغة النبي ﷺ على غيره.
لا ترضّي ولا ترحّم على الكفار والخصوم، ولا يُعامل مدّعو النبوة معاملة الصحابة.
لا يُدخل في الفحص: كلام الخصم المنقول (دور I)، ونصّ الشهادة «لا إله إلا الله محمد رسول الله»،
والاسم الواقع نسبًا لغيره («عبد الرحمن بن أبي بكر»)، و«بنو/بني» القبيلة، والأسماء المشتركة المستثناة.

كل رفض يذكر الملف والسطر والجملة والاسم والصيغة المطلوبة. و--suggest يكتب نسخة مقترحة
بالإضافات دون أن يمسّ الأصل، والقرار لكاتب النص. لا مفتاح تجاوز.
كل فحص يُلحق أسطره في ops/guards/honorifics_log.jsonl.

الاستعمال:
  python tools/honorifics_guard.py PROJECT [--film NAME] [--suggest OUT_DIR] [--no-log]
  python tools/honorifics_guard.py --text "نص" [--spoken]
  python tools/honorifics_guard.py --record-name "الاسم" --list companions|figures|excluded --why "السبب"
تستدعيه بوابة ما قبل الإنتاج (قبل التوليد) وحارس سياسة يوتيوب (قبل النشر).
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RULES_PATH = HERE / "data" / "honorifics_rules.json"

DIAC = set(chr(c) for c in range(0x064B, 0x0660)) | {"\u0670", "\u0640", "\u06E1"} | set(chr(c) for c in range(0x06D6, 0x06EE))
ALEF = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"}
PREFIXES = ("", "و", "ف", "ب", "ل", "ك", "وب", "فب", "ول", "فل", "وك", "فك", "لل", "ولل", "فلل")
WORD = re.compile(r"[\u0621-\u064A\u0671]+|\uFDFA")

RADI = {"m": "رضي الله عنه", "f": "رضي الله عنها", "d": "رضي الله عنهما", "p": "رضي الله عنهم", "pf": "رضي الله عنهن"}
RAHM = {"m": "رحمه الله", "f": "رحمها الله", "d": "رحمهما الله", "p": "رحمهم الله", "pf": "رحمهن الله"}
KIND_AR = {"prophet": "نبي", "companion": "صحابي", "figure": "عَلَم", "other_prophet": "نبي غير محمد ﷺ"}


def load_rules() -> dict:
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


def normalize_with_map(text: str):
    """يعيد النص المطبَّع (بلا حركات، وألف موحّدة) وخريطة من كل حرف مطبَّع إلى موضعه في الأصل."""
    out, idx = [], []
    for i, ch in enumerate(text):
        if ch in DIAC:
            continue
        out.append(ALEF.get(ch, ch))
        idx.append(i)
    return "".join(out), idx


def norm(text: str) -> str:
    return normalize_with_map(text)[0]


class Tok:
    __slots__ = ("t", "s", "e", "raw")

    def __init__(self, t, s, e, raw=""):
        self.t, self.s, self.e, self.raw = t, s, e, raw


def tokenize(ntext: str, orig: str = "", imap: list | None = None) -> list[Tok]:
    out = []
    for m in WORD.finditer(ntext):
        raw = ""
        if imap is not None:
            raw = orig[imap[m.start()]:imap[m.end() - 1] + 1]
        out.append(Tok(m.group(0), m.start(), m.end(), raw))
    return out


FATHA = "\u064E"
KASRA = "\u0650"


def ali_is_preposition(raw: str) -> bool:
    """«عَلَيَّ» (عليّ الجارّة) تُكتب بفتحة على اللام، و«عَلِيّ» الصحابي بكسرة. إن شُكّلت اللام حُكم بها."""
    letters = [ch for ch in raw if ch not in DIAC]
    core = "".join(letters)
    if not core.endswith("علي") and "علي" not in core:
        return False
    # ابحث عن حركة اللام: الحرف ل ثم حركة
    pos = raw.find("ل")
    if pos < 0 or pos + 1 >= len(raw):
        return False
    nxt = raw[pos + 1]
    if nxt == FATHA:
        return True
    return False


def strip_prefix(tok: str, base_first: str) -> str:
    """يحذف السابقة المتصلة إن بقي بعدها ما يبدأ بحرف الاسم."""
    for p in sorted(PREFIXES, key=len, reverse=True):
        if p and tok.startswith(p) and tok[len(p):].startswith(base_first):
            return tok[len(p):]
    return tok


def word_eq(tok: str, word: str, first: bool) -> bool:
    if tok == word:
        return True
    if first:
        t2 = strip_prefix(tok, word[0])
        if t2 == word:
            return True
        # «للنبي» = ل + النبي
        if word.startswith("ال") and t2 in ("ل" + word[2:],):
            return True
    # تنوين النصب: محمدا، خالدا
    if tok == word + "ا" and not word.endswith("ا"):
        return True
    if first:
        t2 = strip_prefix(tok, word[0])
        if t2 == word + "ا" and not word.endswith("ا"):
            return True
    return False


def match_phrase(toks: list[Tok], i: int, phrase: list[str]) -> bool:
    if i + len(phrase) > len(toks):
        return False
    for k, w in enumerate(phrase):
        if not word_eq(toks[i + k].t, w, first=(k == 0)):
            return False
    return True


def phrase_tokens(p: str) -> list[str]:
    return [t.t for t in tokenize(norm(p))]


class Guard:
    def __init__(self, rules: dict | None = None):
        r = rules or load_rules()
        self.r = r
        self.window = int(r.get("window_tokens", 6))
        p = r["prophet"]
        self.p = p
        self.titles = sorted((phrase_tokens(x) for x in p["titles"]), key=len, reverse=True)
        self.muhammad = set(phrase_tokens(" ".join(p["muhammad"]))) | {"محمد", "محمدا"}
        self.kunya = [phrase_tokens(x) for x in p["kunya"]]
        self.muh_other_next = set(norm(x) for x in p["muhammad_other_next"])
        self.other_prophets = set(norm(x) for x in p["other_prophets"])
        self.claim_q = set(norm(x) for x in p["claim_qualifiers"])
        self.claimants = [phrase_tokens(x) for x in p["claimants"]]
        self.salah = [phrase_tokens(x) for x in p["salah_phrases"]]
        self.alayhi = [phrase_tokens(x) for x in p["alayhi_salam"]]
        self.companions = self._index(r["companions"])
        self.figures = self._index(r["figures"])
        self.excluded = []
        for x in r.get("excluded_people", []):
            for n in x["names"]:
                self.excluded.append(phrase_tokens(n))
        self.excluded.sort(key=len, reverse=True)
        self.tribe = set(r.get("tribe_before", ["بنو", "بني"]))
        self.nasab = set(r.get("nasab_before", ["بن", "ابن", "بنت"]))
        self.opponent_roles = set(r.get("opponent_roles", ["I"]))

    @staticmethod
    def _index(groups):
        out = []
        for g in groups:
            for n in g["names"]:
                pt = phrase_tokens(n)
                if pt:
                    out.append((pt, g["g"], n, g))
        out.sort(key=lambda x: len(x[0]), reverse=True)
        return out

    def _constrained_out(self, toks, i, j, g) -> bool:
        prev = self._prev(toks, i)
        if prev and prev in set(norm(x) for x in g.get("not_prev", [])):
            return True
        if j < len(toks):
            nxt = toks[j].t
            for nn in g.get("not_next", []):
                parts = phrase_tokens(nn)
                if match_phrase(toks, j, parts):
                    return True
        if g.get("diac_reject_fatha_lam") and ali_is_preposition(toks[i].raw):
            return True
        if g.get("verb_next") and j < len(toks) and toks[j].t in set(norm(x) for x in g["verb_next"]):
            core = toks[i].t
            # «عَمَّرَ» فعل: فتحة على العين وشدّة على الميم إن شُكّل، وإلا يُعرف بما بعده («العادل»)
            if "\u0651" in toks[i].raw or "\u064e\u0645" in toks[i].raw or not any(c in toks[i].raw for c in "\u064b\u064c\u064d\u064e\u064f\u0650"):
                return True
        if g.get("no_tanwin_alif"):
            base = strip_prefix(toks[i].t, g["names"][0][0] if g["names"][0].isascii() is False else toks[i].t[0])
            if toks[i].t.endswith("ا") and not any(toks[i].t == strip_prefix(toks[i].t, p) and False for p in []):
                # «عمراً» = مدة الحياة، لا اسم عمر
                raw_core = toks[i].t
                if raw_core.endswith("ا") and strip_prefix(raw_core[:-1], "ع") in ("عمر",) or raw_core.endswith("عمرا"):
                    return True
        return False

    # ---------- أدوات ----------
    def _any_phrase_near(self, toks, a, b, phrases) -> bool:
        a = max(a, 0)
        for j in range(a, min(b, len(toks))):
            for ph in phrases:
                if match_phrase(toks, j, ph):
                    return True
        return False

    def _has_symbol(self, ntext, toks, a, b) -> bool:
        a = max(a, 0)
        for j in range(a, min(b, len(toks))):
            if toks[j].t == "ﷺ":
                return True
        return False

    def _next_is(self, toks, j, words) -> bool:
        return j < len(toks) and toks[j].t in words

    def _prev(self, toks, i) -> str:
        return toks[i - 1].t if i > 0 else ""

    def _is_shahada(self, toks, i) -> bool:
        # «لا إله إلا الله محمد رسول الله» أو «لا إله إلا الله، محمد رسول الله»
        seg = [t.t for t in toks[max(0, i - 5):i]]
        s = " ".join(seg)
        return "لا اله الا الله" in s

    def _claimed(self, toks, i, j) -> bool:
        near = [t.t for t in toks[max(0, i - 3):j + 3]]
        if any(w in self.claim_q for w in near):
            return True
        for ph in self.claimants:
            for k in range(max(0, i - 4), min(len(toks), j + 4)):
                if match_phrase(toks, k, ph):
                    return True
        return False

    def _companion_between(self, toks, a, b) -> bool:
        for q in range(a, b):
            for ph, _g, _n, _grp in self.companions:
                if match_phrase(toks, q, ph):
                    return True
            # عطفٌ بالواو على اسمٍ بعده «بن/ابن»، مثل «وثابت بن أكرم» ولو اختلف رسم الاسم
            t = toks[q].t
            if q >= a and t.startswith("و") and len(t) > 2 and q + 1 < b and toks[q + 1].t in ("بن", "ابن"):
                return True
        return False

    def _radi_ok(self, toks, j, g, grp: dict | None = None) -> tuple[bool, str | None]:
        want = {"m": "عنه", "f": "عنها", "d": "عنهما", "p": "عنهم", "pf": "عنهن"}[g]
        for k in range(j, min(j + self.window, len(toks) - 2)):
            if toks[k].t in ("رضي", "رضى") and toks[k + 1].t == "الله":
                m = k + 2
                if m < len(toks) and toks[m].t in ("تعالى",):
                    m += 1
                if m < len(toks) and toks[m].t.startswith("عن"):
                    got = toks[m].t
                    if got == want or (g == "p" and got == "عنهم") or (g in ("m",) and got == "عنه"):
                        return True, None
                    if g == "d" and got == "عنهما":
                        return True, None
                    # «عكاشة بن محصن وثابت بن أقرم رضي الله عنهما»: صيغة المثنى أو الجمع تشمل من سبقها من الصحابة
                    # «عبد الله بن عمرو رضي الله عنهما»: مثنًّى يشمل أباه الصحابي
                    if got == "عنهما" and g == "m" and (grp or {}).get("dual_ok"):
                        return True, None
                    if g in ("m", "f") and got in ("عنهما", "عنهم", "عنهن") and self._companion_between(toks, j, k):
                        return True, None
                    return False, got
            if toks[k].t == "رضوان" and k + 2 < len(toks) and toks[k + 1].t == "الله":
                return True, None
        return False, None

    def _rahm_ok(self, toks, j, g) -> tuple[bool, str | None]:
        want = {"m": "رحمه", "f": "رحمها", "d": "رحمهما", "p": "رحمهم", "pf": "رحمهن"}[g]
        for k in range(j, min(j + self.window, len(toks) - 1)):
            t = toks[k].t
            if t.startswith("رحم") and t.endswith(("ه", "ها", "هم", "هما", "هن")) and toks[k + 1].t == "الله":
                if t == want or (g == "m" and t == "رحمه"):
                    return True, None
                return False, t
            if t in ("رحمة",) and k + 2 < len(toks) and toks[k + 1].t == "الله" and toks[k + 2].t.startswith("علي"):
                return True, None
        return False, None

    def _salah_before(self, ntext, toks, i) -> bool:
        a = max(0, i - 8)
        if self._any_phrase_near(toks, a, i, self.salah):
            return True
        return self._has_symbol(ntext, toks, a, i)

    def _salah_state(self, ntext, toks, j, spoken: bool) -> str:
        """ok | symbol_spoken | missing"""
        full = self._any_phrase_near(toks, j, j + self.window, self.salah)
        if full:
            return "ok"
        if self._has_symbol(ntext, toks, j, j + self.window):
            return "symbol_spoken" if spoken else "ok"
        return "missing"

    # ---------- الفحص ----------
    def check_text(self, text: str, spoken: bool = False, role: str = "") -> list[dict]:
        role_code = (role or "").split(":")[0].strip()
        if role_code in self.opponent_roles:
            return []
        ntext, imap = normalize_with_map(text)
        toks = tokenize(ntext, text, imap)
        found = []
        covered = [False] * len(toks)
        i = 0
        while i < len(toks):
            if covered[i]:
                i += 1
                continue
            hit = self._at(ntext, toks, i, spoken)
            if hit is None:
                i += 1
                continue
            length, rec = hit
            for k in range(i, i + length):
                covered[k] = True
            if rec is not None:
                s = imap[toks[i].s]
                e = imap[toks[i + length - 1].e - 1] + 1
                while e < len(text) and text[e] in DIAC:
                    e += 1
                rec["start"], rec["end"] = s, e
                rec["sentence"] = text.strip()
                found.append(rec)
            i += length
        return found

    def _excluded_at(self, toks, i) -> int:
        for ph in self.excluded:
            if match_phrase(toks, i, ph):
                return len(ph)
        return 0

    def _at(self, ntext, toks, i, spoken):
        t = toks[i].t
        ex = self._excluded_at(toks, i)
        # الأسماء المستثناة (خصوم، مدّعون) لا تُفحص، لكن «محمد» داخلها لا يقع
        if ex and not any(match_phrase(toks, i, ph) for ph in self.companions_phrases_starting(i, toks)):
            return ex, None

        # ---- الأنبياء الآخرون: «موسى عليه السلام»، و«نبي الله موسى»
        # ---- النبي ﷺ
        for ph in self.titles:
            if match_phrase(toks, i, ph):
                j = i + len(ph)
                # «النبي» بعد اسم نبي آخر: «موسى النبي»؟ نادر؛ نفحص ما قبله
                prev = self._prev(toks, i)
                if prev in self.other_prophets:
                    return len(ph), self._other_prophet(toks, i, j)
                if self._claimed(toks, i, j):
                    return len(ph), None
                if ph == ["رسول", "الله"] and self._is_shahada(toks, i):
                    return len(ph), None
                # «رسول الله» قد يسبقه «محمد»
                return len(ph), self._prophet_rec(ntext, toks, i, j, spoken, " ".join(x.t for x in toks[i:j]))
        # «نبي الله X»
        if match_phrase(toks, i, ["نبي", "الله"]):
            j = i + 2
            if j < len(toks) and toks[j].t in self.other_prophets:
                return 3, self._other_prophet(toks, i, j + 1)
            if self._claimed(toks, i, j):
                return 2, None
            return 2, self._prophet_rec(ntext, toks, i, j, spoken, "نبي الله")
        # محمد
        base = strip_prefix(t, "م")
        # «محمد الفاتح» و«محمد بن مسلمة» في القائمتين: يُحكم عليهما هناك، وكان هذا الفرع يعفيهما من الترحم والترضي (2026-12-24)
        listed = any(len(ph) > 1 and match_phrase(toks, i, ph) for ph, *_ in self.companions + self.figures)
        if base in ("محمد", "محمدا") and not listed:
            j = i + 1
            nxt = toks[j].t if j < len(toks) else ""
            if nxt in self.muh_other_next:
                # «محمد الفاتح» عَلَم، و«محمد بن …» شخص آخر إلا «محمد رسول الله»
                if nxt in ("بن", "ابن") and j + 2 < len(toks) and toks[j + 1].t == "عبد" and toks[j + 2].t == "الله" \
                        and not (j + 3 < len(toks) and toks[j + 3].t in ("بن", "ابن")):
                    return 4, self._prophet_rec(ntext, toks, i, j + 3, spoken, "محمد بن عبد الله")
                return 1, None
            if self._claimed(toks, i, j):
                return 1, None
            if self._prev(toks, i) in self.nasab:
                return 1, None
            prevs = [x.t for x in toks[max(0, i - 2):i]]
            if any(w in set(norm(x) for x in self.p.get("muhammad_not_prev", [])) for w in prevs):
                return 1, None
            # «محمد عبد الله عنان» بلا «بن»
            if nxt == "عبد" and j + 2 < len(toks) and toks[j + 1].t == "الله" and j + 2 < len(toks) and toks[j + 2].t not in ("",) and toks[j + 2].t == "عنان":
                return 1, None
            end = j
            if j + 1 < len(toks) and toks[j].t == "رسول" and toks[j + 1].t == "الله":
                end = j + 2
                if self._is_shahada(toks, i):
                    return end - i, None
            return end - i, self._prophet_rec(ntext, toks, i, end, spoken, "محمد")
        for ph in self.kunya:
            if match_phrase(toks, i, ph):
                j = i + len(ph)
                # أبو القاسم مشترك؛ لا يُعدّ النبي إلا إذا سبقه أو لحقه لقب نبوي أو اسم محمد
                near = [x.t for x in toks[max(0, i - 3):j + 3]]
                if not any(w in ("محمد", "النبي", "رسول") for w in near):
                    return len(ph), None
                return len(ph), self._prophet_rec(ntext, toks, i, j, spoken, "أبو القاسم")

        # ---- أسماء الأنبياء الآخرين صراحة مع «عليه السلام» لا تُلزم هنا إلا إن ذُكر «النبي X»
        # ---- الصحابة
        for ph, g, name, grp in self.companions:
            if match_phrase(toks, i, ph):
                j = i + len(ph)
                prev = self._prev(toks, i)
                if prev in self.tribe:
                    return len(ph), None
                if prev in self.nasab and not ph[0] in ("ابن",):
                    return len(ph), None
                if self._constrained_out(toks, i, j, grp):
                    return len(ph), None
                if grp.get("diac_reject_fatha_lam") and len(ph) == 1:
                    praw = self._prev(toks, i)
                    pvs = {praw, strip_prefix(praw, "ا")} if praw else set()
                    for pre in ("ف", "و"):  # «فسهل عليّ»، «وسهل عليّ»
                        if praw.startswith(pre) and len(praw) > 2:
                            pvs.add(praw[1:])
                    cues = set(norm(x) for x in self.r.get("ali_preposition_prev", []))
                    if pvs & cues:
                        return len(ph), None
                    # «فلله عليّ» قسمٌ بالجارّ
                    if self._prev(toks, i) in ("لله", "فلله", "ولله"):
                        return len(ph), None
                # «خالد بن سعيد» صحابي آخر مدرج؛ إن لم يكن الاسم المركب مدرجًا وطابقت الكلمة الأولى فقط فلا مشكلة
                ok, got = self._radi_ok(toks, j, g, grp)
                if ok:
                    return len(ph), None
                req = RADI[g]
                why = "صيغة الترضي لا توافق الجنس أو العدد (الموجود: %s)" % got if got else "صحابي بلا ترضٍّ"
                return len(ph), {"kind": "companion", "name": " ".join(x.t for x in toks[i:j]), "required": req,
                                 "problem": why, "gender": g}
        # ---- الأعلام
        for ph, g, name, grp in self.figures:
            if match_phrase(toks, i, ph):
                j = i + len(ph)
                if self._constrained_out(toks, i, j, grp):
                    return len(ph), None
                prev = self._prev(toks, i)
                if prev in self.tribe or prev in self.nasab:
                    return len(ph), None
                ok, got = self._rahm_ok(toks, j, g)
                if ok:
                    return len(ph), None
                # إن تُرضّي عن عَلَم غير صحابي فهو خطأ صيغة
                rok, _ = self._radi_ok(toks, j, g)
                req = RAHM[g]
                why = "عَلَم مسلم غير صحابي تُرضّي عنه؛ الصيغة الترحم" if rok else (
                    "صيغة الترحم لا توافق الجنس أو العدد" if got else "عَلَم مسلم بلا ترحم")
                return len(ph), {"kind": "figure", "name": " ".join(x.t for x in toks[i:j]), "required": req,
                                 "problem": why, "gender": g}
        return None

    def companions_phrases_starting(self, i, toks):
        return []

    def _prophet_rec(self, ntext, toks, i, j, spoken, label):
        st = self._salah_state(ntext, toks, j, spoken)
        if st != "ok" and label == "محمد" and self._salah_before(ntext, toks, i):
            # «فقال ﷺ: والذي نفس محمد بيده» — الصلاة سبقت الاسم في الجملة نفسها
            around = " ".join(t.t for t in toks[max(0, i - 2):i + 4])
            if "نفس محمد" in around:
                return None
        if st == "ok":
            return None
        if st == "symbol_spoken":
            return {"kind": "prophet", "name": label, "required": "صلى الله عليه وسلم",
                    "problem": "الرمز ﷺ في نص منطوق؛ تُكتب الصلاة كاملة لتُنطق"}
        return {"kind": "prophet", "name": label, "required": "صلى الله عليه وسلم" if spoken else "صلى الله عليه وسلم أو ﷺ",
                "problem": "ذكر النبي ﷺ بلا صلاة عليه"}

    def _other_prophet(self, toks, i, j):
        if self._any_phrase_near(toks, j, j + self.window, self.alayhi):
            return None
        return {"kind": "other_prophet", "name": " ".join(x.t for x in toks[i:j]), "required": "عليه السلام",
                "problem": "نبي غير محمد ﷺ بلا «عليه السلام»"}


# ---------- جمع نصوص المشروع ----------
LINE_RX = re.compile(r"^\s*([\w\-]+)\|([A-Za-z]+)\|(.*)$")
SPOKEN_FILES = {"script.md", "script_lines.txt", "script.txt"}
JSON_SPOKEN = {"blocks.json"}
WRITTEN_JSON = ("publish.json", "thumbs.json", "titles.json", "reels.json", "cards.json", "chapters.json")
TEXT_KEYS_WRITTEN = {"title", "titles", "description", "pinned_comment", "comment", "text", "thumb_text", "caption"}


def _walk_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for n, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{n}]")


def collect(root: Path) -> list[dict]:
    items = []
    folders = [root]
    if (root / "reels").is_dir():
        folders += sorted(p for p in (root / "reels").glob("*") if p.is_dir())
    for folder in folders:
        for name in sorted(SPOKEN_FILES):
            p = folder / name
            if not p.exists():
                continue
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if line.lstrip().startswith("#") or not line.strip():
                    continue
                m = LINE_RX.match(line)
                if m:
                    items.append({"file": str(p.relative_to(root)), "line": n, "id": m.group(1), "role": m.group(2),
                                  "text": m.group(3), "spoken": True})
                elif name == "script.txt":
                    items.append({"file": str(p.relative_to(root)), "line": n, "role": "", "text": line, "spoken": True})
        for p in sorted(folder.glob("*.srt")) + sorted(folder.glob("*.vtt")):
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if line.strip() and "-->" not in line and not line.strip().isdigit() and line.strip() != "WEBVTT":
                    items.append({"file": str(p.relative_to(root)), "line": n, "role": "", "text": line, "spoken": True})
        for name in ("blocks.json",) + WRITTEN_JSON:
            p = folder / name
            if not p.exists():
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if name == "blocks.json" and isinstance(data, list):
                for n, b in enumerate(data):
                    if isinstance(b, dict) and isinstance(b.get("text"), str):
                        role = str(b.get("role") or "")
                        if b.get("speaker") and role in ("", "Q"):
                            pass
                        items.append({"file": str(p.relative_to(root)), "line": n + 1, "role": role,
                                      "text": b["text"], "spoken": True, "id": b.get("id", "")})
                continue
            for path, s in _walk_strings(data):
                key = re.sub(r"\[\d+\]", "", path.split(".")[-1])
                if key in TEXT_KEYS_WRITTEN or key.startswith("description") or key.startswith("title"):
                    items.append({"file": str(p.relative_to(root)), "line": path, "role": "", "text": s, "spoken": False})
        for name in ("تعليق-مثبت.txt", "pinned_comment.txt"):
            p = folder / name
            if p.exists():
                for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                    if line.strip():
                        items.append({"file": name, "line": n, "role": "", "text": line, "spoken": False})
    return items


def _base_id(it: dict) -> str:
    ident = str(it.get("id") or "")
    if not ident:
        return ""
    return re.sub(r"_\d+$", "", ident) if re.search(r"_\d+_\d+$", ident) else ident


def stitch(items: list[dict]) -> list[dict]:
    """الكتل المقسّمة (d_006_2، d_006_3…) جملة واحدة؛ تُدمج قبل الفحص حتى لا تنقطع «صلى الله عليه | وسلم».
    ويُلحق بالكتلة ما بعدها من الملف نفسه إن انتهت قبل تمام الصيغة."""
    out = []
    i = 0
    while i < len(items):
        it = dict(items[i])
        ident = str(it.get("id") or "")
        if it.get("spoken") and re.search(r"_\d+_\d+$", ident):
            base = re.sub(r"_\d+$", "", ident)
            j = i + 1
            parts = [it["text"]]
            while j < len(items) and items[j].get("file") == it["file"] and re.sub(r"_\d+$", "", str(items[j].get("id") or "")) == base \
                    and re.search(r"_\d+_\d+$", str(items[j].get("id") or "")):
                parts.append(items[j]["text"])
                j += 1
            it["text"] = " ".join(parts)
            spans, pos = [], 0
            for k, ptxt in enumerate(parts):
                spans.append((items[i + k]["line"], pos, pos + len(ptxt)))
                pos += len(ptxt) + 1
            it["spans"] = spans
            it["parts"] = j - i
            out.append(it)
            i = j
            continue
        out.append(it)
        i += 1
    # نظرة إلى الأمام: إن انتهى النص قبل تمام الصلاة أو الترضي، يُلحق أول الكلمات التالية من النص التالي في الملف نفسه
    for k, it in enumerate(out):
        if not it.get("spoken"):
            continue
        tail = []
        for nxt in out[k + 1:k + 3]:
            if nxt.get("file") != it.get("file") or not nxt.get("spoken"):
                break
            tail.append(nxt["text"])
        it["lookahead"] = " ".join(tail)
    for k, it in enumerate(out):
        back = []
        for prv in out[max(0, k - 4):k]:
            if prv.get("file") == it.get("file"):
                back.append(prv["text"])
        it["lookbehind"] = " ".join(back)
    return out


def check_items(items: list[dict], guard: Guard | None = None) -> list[dict]:
    """الإخلالات بعد استثناء الكلام المنقول (قرار المالك). الإعفاءات الأخيرة في LAST_EXEMPT."""
    global LAST_EXEMPT
    guard = guard or Guard()
    found = _check_items_raw(items, guard)
    kept, exempt = split_quoted(items, found, guard.r)
    LAST_EXEMPT = exempt
    return kept


def _check_items_raw(items: list[dict], guard: Guard) -> list[dict]:
    out = []
    for it in stitch(items):
        text = it["text"]
        look = it.get("lookahead") or ""
        joined = text + (" " + look if look else "")
        limit = len(text)
        for rec in guard.check_text(joined, spoken=it.get("spoken", False), role=it.get("role", "")):
            if rec["start"] >= limit:
                continue  # الذكر في النص التالي، يُفحص هناك
            if rec["kind"] == "prophet" and rec["name"] == "محمد":
                # «فأمر محمد أن تبنى…» في سياق السلطان العثماني: محمد الفاتح، بشرط قرينة عثمانية قريبة
                back = norm(it.get("lookbehind", "") + " " + text[:rec["start"]]).split()
                near_sultan = any(w.endswith("سلطان") or w.endswith("السلطان") for w in back[-25:])
                cues = set(norm(x) for x in guard.p.get("muhammad_ottoman_cues", []))
                ctx = set(norm(it.get("lookbehind", "") + " " + joined).split())
                if near_sultan and (ctx & cues):
                    continue
            rec = dict(rec)
            if it.get("spans"):
                for ln, a, b in it["spans"]:
                    if a <= rec["start"] <= b:
                        rec["line"] = ln
                        rec["start"] -= a
                        rec["end"] = min(rec["end"], b) - a
                        rec["sentence"] = text[a:b].strip()
                        break
            else:
                rec["sentence"] = text.strip()
            rec.update({"file": it["file"], "role": it.get("role", "")})
            rec.setdefault("line", it["line"])
            out.append(rec)
    return out


def check_project(root: Path) -> list[dict]:
    return check_items(collect(Path(root)))



# ---------- الكلام المنقول (قرار المالك: «لا، يُستثنى الكلام المنقول») ----------
# النداء أو الذكر داخل كلام منقول عن قائله لا يُشترط بعده الصلاة ولا الترضي ولا الترحم.
# الكلام المنقول: ما بين «» أو "" أو “” المغلقة، أو كتلة منطوقة دورها دور اقتباس،
# أو ما يلي فعل قول متبوعًا بنقطتين «فقال:» في الكتلة نفسها، أو الكتلة التالية مباشرة لكتلة تنتهي بفعل قول ونقطتين.
# الاقتباس غير المغلق لا يُعفي شيئًا، وللامتداد حد أقصى حتى لا تنجو كتلة سردية طويلة.
# آخر الإعفاءات في LAST_EXEMPT ليُسجَّل.
LAST_EXEMPT: list[dict] = []

SPEECH_WORDS = r"(?:و|ف)?(?:قال|قالت|قالوا|يقول|تقول|قلت|قلنا|نادى|نادت|صاح|صاحت|أجاب|أجابت|بقوله|بقولها|بقولهم|قوله|قولهم)"
SPEECH_COLON_RX = re.compile(r"(?:^|[\s،.…؟!])" + SPEECH_WORDS + r"(?:\s+[^\s:：،.؟!]+){0,4}\s*[:：]\s*")
ENDS_SPEECH_RX = re.compile(r"(?:^|\s)" + SPEECH_WORDS + r"(?:\s+\S+){0,4}\s*[:：]$")
QUOTE_ROLE_LETTERS = {"E", "C"}  # حرفا الاقتباس والإنشاد في script.md، ويقابلهما Q وP في blocks.json


def _role_is_quote(role: str, quote_roles: set) -> bool:
    r = (role or "").strip()
    return bool(r) and (r in quote_roles or r.split(":")[0] in quote_roles or r in QUOTE_ROLE_LETTERS)


def _quote_spans(text: str, max_chars: int) -> list:
    spans = []
    for op, cl in (("«", "»"), ("“", "”")):
        i = 0
        while True:
            a = text.find(op, i)
            if a < 0:
                break
            b = text.find(cl, a + 1)
            if b < 0:
                break  # غير مغلق: لا يُعفي ما بعده
            if b - a - 1 <= max_chars:
                spans.append((a + 1, b))
            i = b + 1
    pos = [m.start() for m in re.finditer('"', text)]
    for k in range(0, len(pos) - 1, 2):
        if pos[k + 1] - pos[k] - 1 <= max_chars:
            spans.append((pos[k] + 1, pos[k + 1]))
    return spans


def _ends_with_speech_colon(text: str) -> bool:
    return bool(ENDS_SPEECH_RX.search(norm(text.rstrip())))


def quoted_reason(by_key: dict, order: list, key, start: int, end: int, rules: dict):
    cfg = rules.get("quoted_speech_exemption", {})
    if not cfg.get("enabled", True):
        return None
    max_chars = int(cfg.get("max_quote_chars", 600))
    quote_roles = set(rules.get("quote_roles", []))
    it = by_key[key]
    text = it["text"]
    spoken = bool(it.get("spoken", False))
    if spoken and _role_is_quote(it.get("role", ""), quote_roles):
        return "كتلة كلام منقول (دور %s)" % it.get("role", "")
    for a, b in _quote_spans(text, max_chars):
        if a <= start and end <= b:
            return "داخل علامتي اقتباس"
    for m in SPEECH_COLON_RX.finditer(text):
        if start >= m.end() and start - m.end() <= max_chars:
            return "بعد فعل قول ونقطتين"
    if spoken and cfg.get("next_block_after_speech", True):
        idx = order.index(key) if key in order else -1
        if idx > 0:
            prev = by_key[order[idx - 1]]
            if prev.get("file") == it.get("file") and prev.get("spoken", False) \
                    and _ends_with_speech_colon(prev["text"]) and len(text) <= max_chars:
                return "الكتلة التالية لفعل قول ونقطتين"
    return None


def split_quoted(items: list, found: list, rules: dict) -> tuple:
    by_key, order = {}, []
    for it in stitch(items):
        key = (it["file"], it["line"])
        if key not in by_key:
            by_key[key] = it
            order.append(key)
        for ln, a, b in it.get("spans") or []:
            k2 = (it["file"], ln)
            if k2 not in by_key:
                sub = dict(it)
                sub["text"] = it["text"][a:b]
                by_key[k2] = sub
                order.append(k2)
    kept, exempt = [], []
    for v in found:
        key = (v.get("file"), v.get("line"))
        why = None
        if key in by_key and "start" in v:
            src = by_key[key]["text"]
            st = v["start"]
            en = min(v.get("end", st), len(src))
            if st <= len(src):
                why = quoted_reason(by_key, order, key, st, en, rules)
        if why:
            v = dict(v)
            v["exempt_reason"] = why
            exempt.append(v)
        else:
            kept.append(v)
    return kept, exempt


def exempt_log_rows(film: str, exempt: list, guard_name: str) -> list:
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    rows = []
    for v in exempt:
        rows.append({"التاريخ": now, "الفلم": film, "الملف": v.get("file", ""), "السطر": v.get("line", ""),
                     "الجملة": v.get("sentence", ""), "الاسم": v.get("name", ""),
                     "النوع": KIND_AR.get(v.get("kind", ""), v.get("kind", "")),
                     "الصيغة_المطلوبة": v.get("required", ""),
                     "القرار": "مُعفى (%s): كلام منقول — %s" % (guard_name, v.get("exempt_reason", "")),
                     "الإصلاح": ""})
    return rows

# ---------- السجل ----------
def log_path() -> Path:
    env = os.environ.get("HONORIFICS_LOG")
    return Path(env) if env else ROOT / "ops" / "guards" / "honorifics_log.jsonl"


def append_log(rows: list[dict]) -> None:
    if not rows:
        return
    p = log_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def log_rows(film: str, violations: list[dict], checked: int) -> list[dict]:
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    if not violations:
        return [{"التاريخ": now, "الفلم": film, "الملف": "*", "السطر": "", "الجملة": "", "الاسم": "",
                 "النوع": "", "الصيغة_المطلوبة": "", "القرار": "سليم", "الإصلاح": "", "مواضع_مفحوصة": checked}]
    rows = []
    for v in violations:
        rows.append({"التاريخ": now, "الفلم": film, "الملف": v["file"], "السطر": v["line"],
                     "الجملة": v["sentence"], "الاسم": v["name"], "النوع": KIND_AR.get(v["kind"], v["kind"]),
                     "الصيغة_المطلوبة": v["required"], "القرار": "مرفوض: " + v["problem"],
                     "الإصلاح": "أضف «%s» بعد «%s»" % (v["required"].split(" أو ")[0], v["name"])})
    return rows


# ---------- الإصلاح المقترح ----------
def suggest_text(text: str, violations: list[dict]) -> str:
    ins = sorted(((v["end"], v["required"].split(" أو ")[0]) for v in violations), reverse=True)
    for end, phrase in ins:
        text = text[:end] + " " + phrase + text[end:]
    return text


def suggest_project(root: Path, out_dir: Path, violations: list[dict]) -> list[str]:
    root = Path(root)
    out_dir = Path(out_dir)
    written = []
    by_file = {}
    for v in violations:
        by_file.setdefault(v["file"], []).append(v)
    for rel in sorted({it["file"] for it in collect(root)}):
        src = root / rel
        dst = out_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        vs = by_file.get(rel, [])
        if not vs:
            dst.write_bytes(src.read_bytes())
            continue
        if rel.endswith(".json"):
            data = json.loads(src.read_text(encoding="utf-8"))
            if rel.endswith("blocks.json") and isinstance(data, list):
                for v in vs:
                    b = data[int(v["line"]) - 1]
                    b["text"] = None  # placeholder
                # أعد الحساب لكل كتلة دفعة واحدة
                data = json.loads(src.read_text(encoding="utf-8"))
                groups = {}
                for v in vs:
                    groups.setdefault(int(v["line"]) - 1, []).append(v)
                for idx, gv in groups.items():
                    data[idx]["text"] = suggest_text(data[idx]["text"], gv)
                dst.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            else:
                # النصوص المكتوبة في json: استبدال نصي حذر داخل القيمة
                raw = src.read_text(encoding="utf-8")
                for v in vs:
                    old = json.dumps(v["sentence"], ensure_ascii=False)[1:-1]
                    new = json.dumps(suggest_text(v["sentence"], [x for x in vs if x["sentence"] == v["sentence"] and x["line"] == v["line"]]), ensure_ascii=False)[1:-1]
                    raw = raw.replace(old, new)
                dst.write_text(raw, encoding="utf-8")
        else:
            lines = src.read_text(encoding="utf-8").splitlines(keepends=True)
            groups = {}
            for v in vs:
                groups.setdefault(int(v["line"]), []).append(v)
            for ln, gv in groups.items():
                line = lines[ln - 1]
                nl = "\n" if line.endswith("\n") else ""
                body = line[:len(line) - len(nl)]
                m = LINE_RX.match(body)
                if m:
                    cut = m.start(3)
                    lines[ln - 1] = body[:cut] + suggest_text(body[cut:], gv) + nl
                else:
                    lines[ln - 1] = suggest_text(body, gv) + nl
            dst.write_text("".join(lines), encoding="utf-8")
        written.append(str(dst))
    return written


class Blocked(Exception):
    pass


def require_clean(root: Path) -> None:
    v = check_project(Path(root))
    append_log(exempt_log_rows(Path(root).name, LAST_EXEMPT, "نص"))
    if v:
        f = v[0]
        raise ValueError("حارس الصلاة والترضي والترحم رفض %d موضعًا؛ أولها %s:%s «%s» — %s، المطلوب «%s»"
                         % (len(v), f["file"], f["line"], f["name"], f["problem"], f["required"]))


def fmt(v: dict) -> str:
    return "✗ %s:%s [%s] «%s» (%s): %s — المطلوب: «%s»\n    الجملة: %s" % (
        v["file"], v["line"], v.get("role", ""), v["name"], KIND_AR.get(v["kind"], v["kind"]),
        v["problem"], v["required"], v["sentence"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="حارس الصلاة على النبي ﷺ والترضي عن الصحابة والترحم على أعلام المسلمين")
    ap.add_argument("project", nargs="?")
    ap.add_argument("--film", default="")
    ap.add_argument("--text")
    ap.add_argument("--spoken", action="store_true")
    ap.add_argument("--suggest")
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--record-name")
    ap.add_argument("--list", choices=["companions", "figures", "excluded"])
    ap.add_argument("--why", default="")
    a = ap.parse_args(argv)
    if a.record_name:
        if not a.list or not a.why:
            print("يلزم --list و--why")
            return 2
        now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        append_log([{"التاريخ": now, "الفلم": "", "الملف": "tools/data/honorifics_rules.json", "السطر": "",
                     "الجملة": "", "الاسم": a.record_name, "النوع": a.list, "الصيغة_المطلوبة": "",
                     "القرار": "تسجيل اسم في القوائم", "الإصلاح": a.why}])
        print("سُجّل في السجل. عدّل القائمة نفسها في tools/data/honorifics_rules.json.")
        return 0
    if a.text is not None:
        vs = Guard().check_text(a.text, spoken=a.spoken)
        for v in vs:
            v.update({"file": "--text", "line": 1})
            print(fmt(v))
        if not a.no_log:
            append_log(log_rows(a.film or "--text", vs, 1))
        print("✅ سليم" if not vs else "⛔ %d إخلال" % len(vs))
        return 1 if vs else 0
    if not a.project:
        ap.print_help()
        return 2
    root = Path(a.project)
    items = collect(root)
    vs = check_items(items)
    for v in vs:
        print(fmt(v))
    if not a.no_log:
        append_log(log_rows(a.film or root.name, vs, len(items)))
        append_log(exempt_log_rows(a.film or root.name, LAST_EXEMPT, "نص"))
    for v in LAST_EXEMPT:
        print("◦ مُعفى (كلام منقول — %s): %s:%s «%s»" % (v["exempt_reason"], v["file"], v["line"], v["name"]))
    if a.suggest:
        w = suggest_project(root, Path(a.suggest), vs)
        print("اقتراح الإصلاح كُتب في %s (الأصل لم يُمسّ، والقرار لكاتب النص): %d ملفًا" % (a.suggest, len(w)))
    if vs:
        print("⛔ حارس الصلاة والترضي والترحم: %d إخلال" % len(vs))
        return 1
    print("✅ حارس الصلاة والترضي والترحم: سليم (%d نصًا)" % len(items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
