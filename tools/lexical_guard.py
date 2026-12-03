# -*- coding: utf-8 -*-
"""الحارس اللفظي والدلالي الملزم للقناتين — أمر المالك 2026-12-03 بعد فيلم طُليحة.

القاعدة العامة: أي لفظ قد يُفهم خطأً أو يسبب سوء فهم يُتجنَّب. يفحص الحارس كلام الراوي
(script.md وscript_lines.txt وblocks.json) والعناوين ونصوص المصغّرات والبطاقات وشاشة النهاية
والفصول والأوصاف والتعليق المثبت، ويرفض:
  1) فعل الموت والهلاك على جناب النبوة والصحابة («مات رسول الله» ← «توفي رسول الله ﷺ»).
  2) تسمية مدّعي النبوة نبيًّا، أو ذكر النبوة/النبي، بلا صلاة وسلام أو وصف ناقص صريح
     (الكذاب، المتنبئ، مدّعي النبوة، الدجال…). علامات الاقتباس «نبيّ» لا تكفي.
  3) اتجاه الأفعال المتبادلة (بايع، قتل، أسر، هزم، عاهد، بارز، استخلف، عزل، ولّاه، أسلم على يد):
     - «فبايعه عمر» ونحوها مرفوضة دائمًا: الخليفة يُبايَع، فاكتب الفاعل صريحًا «فبايع طُليحةُ عمرَ».
     - كل فعل منها في كلام الراوي أو على الشاشة يلزمه سطر في `lexical_review.json › direction`
       فيه النص والفاعل والمفعول والفعل والمصدر والمراجع؛ ويُرفض ما يخالف رتبة الخلافة أو يوهم
       ترتيبُه عكس الفاعل.
اقتباس صحيح يذكر نبيًّا حقًّا بلا صلاة في لفظه يُسجَّل في `lexical_review.json › prophet_mentions`
(النص، ومن يُراد، والمصدر، والمراجع)؛ ولا يُقبل فيه مدّعٍ للنبوة.
وما سوى ذلك فلا استثناء إلا بأمر المالك المكتوب في `lexical_review.json › exceptions`.

الاستعمال:
  python tools/lexical_guard.py PROJECT            # يفشل بالخروج 1 عند أي مخالفة
  python tools/lexical_guard.py PROJECT --template # يطبع هيكل سطور المراجعة الناقصة
  python tools/lexical_guard.py --text "نص"        # فحص نص مفرد (عنوان أو بطاقة)
تستدعيه production_review.preflight (ومنها pre_generate وcheck_export وpublish_youtube)،
وخطوة «الحارس اللفظي» في sealed-publish.yml.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES_PATH = HERE / "data" / "lexical_rules.json"
REVIEW_FILE = "lexical_review.json"

DIAC_RX = re.compile(r"[\u064B-\u065F\u0670\u0640\u06E1]")
TOKEN_RX = re.compile(r"[\u0621-\u064A]+|\uFDFA")
LINE_RX = re.compile(r"^\s*([A-Za-z][\w-]*)\|([A-Za-z]+)\|(.*)$")
PREFIXES = ("", "و", "ف", "ب", "ل", "ك", "وب", "فب", "ول", "فل", "وك", "فك")
SCREEN_KEYS = {"title", "titles", "thumb_text", "text", "overlay", "card", "cards", "end_screen",
               "endscreen", "label", "caption", "on_screen_text", "headline", "teaser", "chapters"}
DESC_KEYS = {"description", "pinned_comment", "comment", "community_post", "desc"}
JSON_FILES = ("publish.json", "thumbs.json", "titles.json", "reels.json", "cards.json",
              "end_screen.json", "endscreen.json", "chapters.json", "sections.json", "blocks.json")
TEXT_FILES = {"script.md": "narration", "script_lines.txt": "narration",
              "تعليق-مثبت.txt": "desc", "pinned_comment.txt": "desc", "الفصول.txt": "screen"}


def norm(text: str) -> str:
    text = DIAC_RX.sub("", text)
    return re.sub("[أإآٱ]", "ا", text)


def tokens(text: str) -> list[str]:
    return TOKEN_RX.findall(norm(text))


def load_rules() -> dict:
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


def _phrases(words):
    return [tokens(w) for w in words if tokens(w)]


def tok_is(tok: str, word: str, definite: bool = True) -> bool:
    """يطابق الكلمة مع السوابق المتصلة (و ف ب ل ك) وأداة التعريف."""
    for p in PREFIXES:
        if tok == p + word:
            return True
        if definite and not word.startswith("ال") and tok == p + "ال" + word:
            return True
        if definite and p in ("ل", "ول", "فل") and word.startswith("ال") and tok == p + "ل" + word[2:]:
            return True
    return False


def phrase_at(toks: list[str], i: int, phrase: list[str]) -> bool:
    if i < 0 or i + len(phrase) > len(toks):
        return False
    if not tok_is(toks[i], phrase[0]):
        return False
    return all(toks[i + k] == phrase[k] for k in range(1, len(phrase)))


def any_phrase_at(toks, i, phrases):
    return next((p for p in phrases if phrase_at(toks, i, p)), None)


def any_phrase_in(toks, start, stop, phrases):
    for j in range(max(0, start), min(len(toks), stop)):
        if any_phrase_at(toks, j, phrases):
            return True
    return False


class Guard:
    def __init__(self, rules: dict | None = None, review: dict | None = None):
        r = rules or load_rules()
        self.death = _phrases(r["death_verbs"])
        self.prophet_refs = _phrases(r["prophet_refs"])
        self.revered = _phrases(r["revered_refs"])
        self.pwords = [norm(w) for w in r["prophet_words"]]
        self.plural = {norm(w) for w in r["plural_prophet_words"]}
        self.salut = _phrases(r["salutations"])
        self.quals = _phrases(r["claim_qualifiers"])
        self.negs = {norm(w) for w in r["negations"]}
        self.claimants = _phrases(r["claimants"])
        self.caliphs = [_phrases(group) for group in r["caliphs_in_order"]]
        self.verbs = {k: [norm(f) for f in forms] for k, forms in r["direction_verbs"].items()}
        self.suffixes = tuple(norm(s) for s in r["pronoun_suffixes"])
        self.review = review or {}

    # ---------- القاعدة 1: الموت والهلاك على جناب النبوة والصحابة
    def death_errors(self, toks):
        out = []
        for i, _ in enumerate(toks):
            verb = any_phrase_at(toks, i, self.death)
            if not verb:
                continue
            j = i + len(verb)
            hit = any_phrase_at(toks, j, self.prophet_refs + self.revered)
            if not hit and j < len(toks) and toks[j] in ("من", "فيها", "فيه", "يومئذ", "يومها"):
                hit = any_phrase_at(toks, j + 1, self.prophet_refs + self.revered)
            back = i - 1
            if back >= 0 and toks[back] == "\uFDFA":
                back -= 1
            for p in self.prophet_refs:
                if back - len(p) + 1 >= 0 and phrase_at(toks, back - len(p) + 1, p):
                    hit = p
            if hit:
                who = " ".join(hit)
                prophet = hit in self.prophet_refs
                out.append(("death", "«%s %s»: لفظ لا يليق بجناب %s؛ اكتب «%s»" % (
                    " ".join(verb), who, "النبوة" if prophet else "الصحابة",
                    "تُوفّي رسول الله ﷺ / وفاة النبي ﷺ" if prophet else "تُوفّي / استُشهد")))
        return out

    # ---------- القاعدة 2: النبوة والنبي ومدّعوها
    def qualified(self, toks, i):
        return any_phrase_in(toks, i - 3, i, self.quals) or any_phrase_in(toks, i + 1, i + 4, self.quals)

    def saluted(self, toks, i):
        return any_phrase_in(toks, i + 1, i + 6, self.salut)

    def prophet_errors(self, toks):
        out = []
        for i, t in enumerate(toks):
            word = next((w for w in self.pwords if tok_is(t, w)), None)
            if word is None:
                # «رسول» قرب اسم مدّعٍ بلا وصف ناقص
                if tok_is(t, "رسول") or tok_is(t, "رسولا") or tok_is(t, "رسولهم"):
                    near = any_phrase_in(toks, i - 3, i + 4, self.claimants)
                    if near and not self.saluted(toks, i) and not self.qualified(toks, i):
                        out.append(("prophet", "«%s» قرب اسم مدّعي النبوة بلا وصف ناقص صريح" % t))
                continue
            if self.saluted(toks, i) or self.qualified(toks, i):
                continue
            if word in self.plural and any(x in self.negs for x in toks[max(0, i - 2):i]):
                continue
            if any(t.endswith(x) for x in ("النبي",)) and len(t) <= 6 and not any_phrase_in(toks, i - 4, i + 5, self.claimants):
                out.append(("prophet", "«%s» بلا ﷺ: أتبِع ذكر النبي بالصلاة عليه" % t))
            else:
                out.append(("prophet", "«%s» بلا صلاة وسلام ولا وصف ناقص صريح (الكذاب، المتنبئ، مدّعي النبوة، الدجال…)؛ "
                                       "لا يُسمّى مدّعي النبوة نبيًّا ولا تكفي علامات الاقتباس" % t))
        return out

    # ---------- القاعدة 3: اتجاه الأفعال المتبادلة
    def caliph_rank(self, name):
        nt = tokens(name)
        for rank, group in enumerate(self.caliphs):
            if any(nt[:len(p)] == p or (nt and tok_is(nt[0], p[0]) and nt[1:len(p)] == p[1:]) for p in group):
                return rank
        return None

    def verb_hits(self, toks):
        for i, t in enumerate(toks):
            for root, forms in self.verbs.items():
                for f in forms:
                    ft = f.split()
                    if (len(ft) == 1 and any(t == p + f for p in ("", "و", "ف"))) or \
                       (len(ft) > 1 and phrase_at(toks, i, ft)):
                        yield i, root, t
                        break
                else:
                    continue
                break

    def direction_errors(self, toks, text, category, where):
        out = []
        nt = " ".join(tokens(text))
        entries = [e for e in self.review.get("direction", []) if isinstance(e, dict)]
        for i, root, t in self.verb_hits(toks):
            suffixed = t.endswith(self.suffixes) and root == "بايع"
            nxt = toks[i + 1] if i + 1 < len(toks) else ""
            if root == "بايع" and suffixed and any(any_phrase_at(toks, i + 1, g) for g in self.caliphs[1:]):
                out.append(("direction", "«%s %s»: يوهم أن الخليفة هو المبايِع؛ الخليفة يُبايَع، فاكتب الفاعل صريحًا "
                                         "(مثل «فبايع طُليحةُ عمرَ»)" % (t, nxt)))
                continue
            if category == "desc":
                continue
            entry = next((e for e in entries if " ".join(tokens(str(e.get("text", "")))) and
                          " ".join(tokens(str(e["text"]))) in nt and
                          ({t, t[1:] if t[:1] in "وف" else t} & set(tokens(str(e["text"]))))), None)
            if entry is None:
                out.append(("direction", "فعل «%s» بلا مراجعة اتجاه مسجلة في %s › direction (الفاعل والمفعول والمصدر)" % (t, REVIEW_FILE)))
                continue
            missing = [k for k in ("subject", "object", "verb", "source", "reviewer") if not str(entry.get(k, "")).strip()]
            if missing:
                out.append(("direction", "مراجعة «%s» ناقصة: %s" % (t, "، ".join(missing))))
                continue
            subj, obj = str(entry["subject"]).strip(), str(entry["object"]).strip()
            if tokens(subj) == tokens(obj):
                out.append(("direction", "الفاعل والمفعول متطابقان في «%s»" % entry["text"]))
                continue
            if root == "بايع":
                rs, ro = self.caliph_rank(subj), self.caliph_rank(obj)
                if rs and (ro is None or ro >= rs):
                    out.append(("direction", "«%s» مبايِعًا «%s»: الخليفة لا يبايع من دونه؛ راجع المصدر (%s)" % (subj, obj, entry["source"])))
                    continue
            if not t.endswith(self.suffixes) and tokens(obj) and i + 1 < len(toks) and tok_is(toks[i + 1], tokens(obj)[0]):
                out.append(("direction", "«%s %s…»: يلي الفعلَ المفعولُ «%s» فيُقرأ فاعلًا؛ قدّم الفاعل «%s»" % (t, toks[i + 1], obj, subj)))
        return out

    def real_prophet_mention(self, nt):
        """اقتباس صحيح يذكر نبيًّا حقًّا بلا صلاة في لفظه (مثل «إن الرجل لنبي» عن النبي ﷺ):
        يُقبل بسطر في lexical_review.json › prophet_mentions فيه النص ومن يُراد والمصدر والمراجع،
        ولا يُقبل إن كان المراد مدّعيًا للنبوة."""
        for e in self.review.get("prophet_mentions", []):
            if not isinstance(e, dict) or not all(str(e.get(k, "")).strip() for k in ("text", "refers_to", "source", "reviewer")):
                continue
            et = " ".join(tokens(str(e["text"])))
            target = tokens(str(e["refers_to"]))
            if et and et in nt and not any(any_phrase_in(target, 0, len(target), [c]) for c in self.claimants):
                return True
        return False

    def check_text(self, text, category="screen", where="نص"):
        toks = tokens(text)
        nt0 = " ".join(toks)
        prophet = self.prophet_errors(toks)
        if prophet and self.real_prophet_mention(nt0):
            prophet = []
        errs = self.death_errors(toks) + prophet + self.direction_errors(toks, text, category, where)
        ex = [e for e in self.review.get("exceptions", []) if isinstance(e, dict)
              and all(str(e.get(k, "")).strip() for k in ("text", "reason", "owner_order"))]
        nt = " ".join(toks)
        if any(" ".join(tokens(e["text"])) in nt for e in ex):
            return []
        return [(where, kind, msg, text.strip()[:160]) for kind, msg in errs]


def _walk(obj, key=None, out=None, path=""):
    out = [] if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            _walk(v, k, out, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for n, v in enumerate(obj):
            _walk(v, key, out, f"{path}[{n}]")
    elif isinstance(obj, str) and key:
        k = key.lower()
        if k in DESC_KEYS or k.startswith("description"):
            out.append((path, "desc", obj))
        elif k in SCREEN_KEYS or k.startswith("title") or k.startswith("thumb_text"):
            out.append((path, "screen", obj))
    return out


def collect(root: Path) -> list[tuple[str, str, str]]:
    items = []
    for name, cat in TEXT_FILES.items():
        p = root / name
        if not p.exists():
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("#") or not line.strip():
                continue
            m = LINE_RX.match(line)
            if name.endswith(".md") or name == "script_lines.txt":
                if not m:
                    continue
                items.append((f"{name}:{n} {m.group(1)}", cat, m.group(3)))
            else:
                items.append((f"{name}:{n}", cat, line))
    folders = [root] + sorted(p for p in (root / "reels").glob("*") if p.is_dir()) if (root / "reels").is_dir() else [root]
    for folder in folders:
        for name in JSON_FILES:
            p = folder / name
            if not p.exists():
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except ValueError as error:
                raise ValueError(f"تعذّرت قراءة {p.name}: {error}")
            rel = p.relative_to(root)
            for path, cat, text in _walk(data):
                if name == "blocks.json" and path.endswith(".text"):
                    cat = "narration"
                items.append((f"{rel}:{path}", cat, text))
        for p in sorted(folder.glob("*.review.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            for n, text in enumerate(data.get("on_screen_text") or []):
                if isinstance(text, str):
                    items.append((f"{p.relative_to(root)}:on_screen_text[{n}]", "screen", text))
    return items


def load_review(root: Path) -> dict:
    p = root / REVIEW_FILE
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def check_project(root: Path) -> list[tuple[str, str, str, str]]:
    root = Path(root)
    guard = Guard(review=load_review(root))
    errors, seen = [], set()
    for where, cat, text in collect(root):
        key = (cat, " ".join(tokens(text)))
        if key in seen:
            continue
        seen.add(key)
        errors.extend(guard.check_text(text, cat, where))
    return errors


def require_clean(root: Path) -> None:
    """تستدعيها production_review.preflight: ترفع ValueError عند أي مخالفة."""
    errors = check_project(root)
    if errors:
        first = errors[0]
        raise ValueError("الحارس اللفظي رفض %d موضعًا؛ أولها %s: %s — «%s» (شغّل tools/lexical_guard.py للتفصيل)"
                         % (len(errors), first[0], first[2], first[3]))


def template(root: Path) -> list[dict]:
    guard = Guard(review=load_review(root))
    rows = []
    for where, cat, text in collect(root):
        if cat == "desc":
            continue
        toks = tokens(text)
        for i, root_verb, t in guard.verb_hits(toks):
            rows.append({"text": " ".join(toks[max(0, i - 2):i + 4]), "verb": root_verb,
                         "subject": "", "object": "", "source": "", "reviewer": "", "where": where})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", type=Path)
    ap.add_argument("--text")
    ap.add_argument("--category", default="screen", choices=("screen", "narration", "desc"))
    ap.add_argument("--template", action="store_true")
    args = ap.parse_args(argv)
    if args.text is not None:
        errors = Guard().check_text(args.text, args.category, "--text")
    elif args.project:
        if args.template:
            print(json.dumps({"direction": template(args.project)}, ensure_ascii=False, indent=2))
            return 0
        errors = check_project(args.project)
    else:
        ap.error("حدّد مجلد الحلقة أو --text")
    for where, kind, msg, text in errors:
        print(f"✗ [{kind}] {where}: {msg}\n    «{text}»")
    if errors:
        print(f"⛔ الحارس اللفظي: {len(errors)} مخالفة — تُصحَّح الصياغة ولا تُخفَّض القاعدة")
        return 1
    print("✅ الحارس اللفظي: لا لفظ موهم ولا اتجاه فعل غير مراجَع")
    return 0


if __name__ == "__main__":
    sys.exit(main())
