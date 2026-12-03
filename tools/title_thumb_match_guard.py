# -*- coding: utf-8 -*-
"""حارس توافق العنوان والمصغّرة للأفلام الطويلة في القناتين
(أمر المالك 3 ديسمبر 2026).

يفشل إن خالف عدد العناوين عدد مصغّرات الاختبار، أو تطابق عنوانان،
أو لم يُسجَّل لكل زوج عنوان ومصغّرة مبررُ التكامل ونصُّ المصغّرة،
أو تجاوز العنوان 50 حرفًا. الريلات العمودية مستثناة.

الاستعمال:
  python tools/title_thumb_match_guard.py PROJECT
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MAX_TITLE = 50
HARAKAT = re.compile(r"[\u064B-\u0652ٰـ]")
TITLES_NAME = "titles.json"
THUMBS_NAME = "thumbs.json"


def norm_title(text):
    text = HARAKAT.sub("", (text or "").strip())
    return re.sub(r"\s+", " ", text)


def _load_json(path, label):
    if not path.is_file():
        raise ValueError("غياب " + label)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(label + " ليس كائنًا")
    return data


def _thumb_keys(thumb, index):
    keys = []
    ident = str(thumb.get("id") or "").strip()
    file = str(thumb.get("file") or "").strip()
    if ident:
        keys.append(("id", ident))
    if file:
        keys.append(("file", file))
        keys.append(("file", Path(file).name))
    if not keys:
        raise ValueError(f"مصغّرة رقم {index + 1} بلا معرّف ولا ملف")
    return keys, ident, file


def _pair_field(row, *names):
    for name in names:
        if name in row and row[name] is not None:
            return row[name]
    return None


def _as_text(value):
    if isinstance(value, list):
        return " ".join(str(v).strip() for v in value if str(v).strip())
    return str(value or "").strip()


def check_project(root, kind=None):
    if kind == "reel":
        return
    root = Path(root)
    thumbs_meta = _load_json(root / THUMBS_NAME, THUMBS_NAME)
    titles_meta = _load_json(root / TITLES_NAME, TITLES_NAME)
    thumbs = thumbs_meta.get("thumbs")
    if not isinstance(thumbs, list) or not thumbs:
        raise ValueError("thumbs.json بلا مصغّرات للاختبار")
    pairs = titles_meta.get("pairs")
    if not isinstance(pairs, list):
        raise ValueError("titles.json بلا قائمة pairs")
    if len(pairs) != len(thumbs):
        raise ValueError(
            f"عدد العناوين ({len(pairs)}) لا يساوي عدد المصغّرات في الاختبار ({len(thumbs)})"
        )

    unused = {}
    for i, thumb in enumerate(thumbs):
        if not isinstance(thumb, dict):
            raise ValueError(f"مصغّرة رقم {i + 1} غير صالحة")
        for key in _thumb_keys(thumb, i)[0]:
            unused.setdefault(key, i)

    seen_titles = {}
    covered = set()
    errors = []
    for i, row in enumerate(pairs):
        label = f"الزوج {i + 1}"
        if not isinstance(row, dict):
            errors.append(label + " ليس كائنًا")
            continue
        ident = str(_pair_field(row, "id") or "").strip()
        file = str(_pair_field(row, "thumb_file", "file") or "").strip()
        title = _as_text(_pair_field(row, "title"))
        reason = _as_text(_pair_field(row, "complement_reason", "تكامل", "justification"))
        thumb_text = _as_text(_pair_field(row, "thumb_text", "text", "نص_المصغرة"))
        if ident:
            label = f"الزوج {ident}"
        if not title:
            errors.append(f"{label}: عنوان فارغ")
        elif len(title) > MAX_TITLE:
            errors.append(f"{label}: العنوان {len(title)} حرفًا يتجاوز {MAX_TITLE}")
        else:
            key = norm_title(title)
            if key in seen_titles:
                errors.append(f"{label}: عنوان مكرر تطابق زوجًا آخر")
            else:
                seen_titles[key] = i
        if not reason:
            errors.append(f"{label}: لم يُسجَّل مبرر التكامل")
        if not thumb_text:
            errors.append(f"{label}: لم يُسجَّل نص المصغّرة")
        matched = None
        for key in (("id", ident), ("file", file), ("file", Path(file).name if file else "")):
            if key[1] and key in unused:
                matched = unused.pop(key)
                break
        if matched is None:
            errors.append(f"{label}: لا يطابق مصغّرة فريدة في الاختبار")
        else:
            covered.add(matched)
            # أزل بقية مفاتيح المصغّرة ذاتها حتى لا تُطابق زوجًا ثانيًا
            drop = [k for k, idx in unused.items() if idx == matched]
            for k in drop:
                unused.pop(k, None)

    if len(covered) != len(thumbs):
        errors.append("لم يُغطَّ كل مصغّرات الاختبار بزوج عنوان مستقل")
    if errors:
        raise ValueError("؛ ".join(errors))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--kind", choices=("film", "reel"), default="film")
    args = parser.parse_args(argv)
    try:
        check_project(args.project, kind=args.kind)
        print("نجح حارس توافق العنوان والمصغّرة:", args.project)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as error:
        parser.exit(1, f"توقّف حارس توافق العنوان والمصغّرة: {error}\n")


if __name__ == "__main__":
    main()
