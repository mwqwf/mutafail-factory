# -*- coding: utf-8 -*-
"""حارس البطاقات وشاشات النهاية وتنظيف آثار الحذف — قاعدة المالك 2026-12-17.

القواعد الملزمة:
  1) شاشة النهاية دائمًا عنصران فقط: زر اشتراك + «الأفضل للمشاهد».
     لا قائمة سلسلة، ولا فيديو محدد، ولا عنصر ثالث.
  2) البطاقات تُقسَّم بعدل بين أنجح الأفلام لتروّج الضعيفة أو القابلة
     للإحياء: في كل جولة كل هدف ≤ بطاقة واحدة، وكل مصدر من الأنجح
     ≤ بطاقتين، وعدد الأهداف المميزة ≥ نصف البطاقات، ولا مصدر ضعيف
     يروّج بينما فيلم ناجح بلا بطاقة في الجولة نفسها.
  3) لا مرجع لفيديو محذوف في أي موضع: بطاقة، أو عنصر قائمة تشغيل
     (ومنها عنصر «فيديو محذوف» placeholder)، أو شاشة نهاية، أو وصف
     فيلم باقٍ (عنوان المحذوف أو معرّفه أو رابط watch?v= له).
  4) جرد غير مكتمل ليس نظافة: ما دام inventory_status في سجل
     البطاقات غير «complete» يرفض الحارس، فلا يُدّعى تنظيف لم يقع.

المدخلات (كلها JSON في ops/state/):
  cards_ledger.json            البطاقات وقوائم التشغيل بعناصرها وشاشات
                               النهاية وقائمة الفيديوهات المحذوفة
  film_registry.json           سجل الأفلام (حالة كل فيلم وعناوينه)
  published_metadata_catalog.json  كتالوج الأفلام العامة وأوصافها ومشاهداتها
  playlists.json               مرجع القوائم (بلا عناصر؛ العناصر في السجل)
  deletion_cleanup.json        سجل الحذف وقائمة التحقق (يُدمج محذوفوه)

شكل cards_ledger.json:
  {"inventory_status": "pending_studio|complete",
   "deleted_videos": [{"video_id": "...", "title": "...",
                       "aliases": ["حديقة الموت"], "deleted_at": "2026-12-17"}],
   "cards": [{"source_video_id": "...", "target_video_id": "...",
              "at_s": 240, "status": "active|planned|removed",
              "round": "2026-12-17"}],
   "playlists": [{"playlist_id": "PL...", "items": ["video_id",
                  {"video_id": "...", "title": "..."}]}],
   "end_screens": [{"video_id": "...",
                    "elements": [{"type": "subscribe"},
                                 {"type": "best_for_viewer"}]}],
   "successful_source_ids": ["..."]}   # اختياري؛ وإلا تُشتق من المشاهدات

الاستعمال:
  python tools/cards_guard.py check [--ledger P] [--registry P]
                                    [--catalog P] [--playlists P]
                                    [--deletion-cleanup P]
يستدعيه tools/studio_stage.py عند فحص مرحلة الاستوديو.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "ops" / "state"

ACTIVE_CARD_STATUSES = {"active", "planned", "live", "pending"}
REMOVED_CARD_STATUSES = {"removed", "deleted", "inactive"}
DELETED_STATUSES = {"deleted", "private", "unlisted", "removed", "محذوف", "خاص"}
PLACEHOLDER_MARKERS = ("فيديو محذوف", "deleted video", "private video", "فيديو خاص")
SUBSCRIBE_TYPES = {"subscribe", "subscription", "اشتراك", "زر اشتراك", "زر الاشتراك"}
BEST_TYPES = {
    "best_for_viewer", "best for viewer", "best-for-viewer",
    "الأفضل للمشاهد", "الافضل للمشاهد", "contenu adapté au spectateur",
}


def _films(doc) -> list[dict]:
    if isinstance(doc, dict):
        films = doc.get("films") or doc.get("videos") or []
    elif isinstance(doc, list):
        films = doc
    else:
        films = []
    return [f for f in films if isinstance(f, dict)]


def _norm(text: str) -> str:
    """تطبيع عربي خفيف لمقارنة العناوين: بلا تشكيل ولا علامات ترقيم."""
    text = unicodedata.normalize("NFKC", str(text or ""))
    text = re.sub(r"[\u064b-\u065f\u0670\u0640]", "", text)
    text = text.replace("إ", "ا").replace("أ", "ا").replace("آ", "ا")
    text = text.replace("ة", "ه").replace("ى", "ي")
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip().lower()


def _deleted_entries(ledger: dict, registry, catalog) -> dict[str, dict]:
    """معرّف المحذوف/الخاص ← {title, aliases} من السجل والحالتين."""
    deleted: dict[str, dict] = {}

    def add(video_id, title="", aliases=()):
        if not video_id:
            return
        entry = deleted.setdefault(str(video_id), {"title": "", "aliases": []})
        if title and not entry["title"]:
            entry["title"] = str(title)
        for alias in aliases or ():
            if alias and str(alias) not in entry["aliases"]:
                entry["aliases"].append(str(alias))

    for item in (ledger or {}).get("deleted_videos") or []:
        if isinstance(item, dict):
            add(item.get("video_id") or item.get("id"), item.get("title"),
                item.get("aliases"))
        elif item:
            add(item)
    for doc in (registry, catalog):
        for film in _films(doc):
            status = str(film.get("status") or film.get("privacy") or "").strip().lower()
            if status in DELETED_STATUSES or film.get("deleted") is True:
                titles = film.get("titles") or []
                add(film.get("video_id") or film.get("id"),
                    film.get("title") or (titles[0] if titles else ""),
                    titles[1:])
    return deleted


def _public_ids(registry, catalog, deleted: dict) -> set[str]:
    """الأفلام العامة: الكتالوج إن وُجد (أحدث من السجل)، وإلا المنشور في السجل."""
    catalog_ids = {str(f["video_id"]) for f in _films(catalog) if f.get("video_id")}
    if catalog_ids:
        public = catalog_ids
    else:
        public = {str(f["video_id"]) for f in _films(registry)
                  if f.get("video_id") and f.get("published") is True}
    return public - set(deleted)


def _views(catalog) -> dict[str, int]:
    out = {}
    for film in _films(catalog):
        if not film.get("video_id"):
            continue
        try:
            out[str(film["video_id"])] = int(str(film.get("views") or 0).replace(",", ""))
        except ValueError:
            out[str(film["video_id"])] = 0
    return out


def _successful_and_weak(ledger: dict, public: set[str], views: dict):
    """الأنجح: قائمة صريحة في السجل، وإلا الثلث الأعلى مشاهدة؛ الضعيف الثلث الأدنى."""
    explicit = [str(v) for v in (ledger or {}).get("successful_source_ids") or []]
    ranked = sorted((v for v in public if v in views),
                    key=lambda v: views[v], reverse=True)
    if explicit:
        successful = [v for v in explicit if v in public]
    elif len(ranked) >= 3:
        successful = ranked[: max(1, len(ranked) // 3)]
    else:
        successful = ranked[:1]
    weak = set(ranked[-max(1, len(ranked) // 3):]) if len(ranked) >= 3 else set()
    return set(successful), weak - set(successful)


def _element_type(element) -> tuple[str, str]:
    """(نوع مطبّع، معرّف فيديو إن وُجد) لعنصر شاشة نهاية."""
    if isinstance(element, dict):
        raw = str(element.get("type") or element.get("kind") or "").strip().lower()
        video_id = str(element.get("video_id") or element.get("target_video_id") or "")
    else:
        raw, video_id = str(element or "").strip().lower(), ""
    if raw in SUBSCRIBE_TYPES:
        return "subscribe", video_id
    if raw in BEST_TYPES:
        return "best_for_viewer", video_id
    return raw or "unknown", video_id


def check(ledger, registry=None, catalog=None, playlists=None) -> list[str]:
    """يفحص سجل البطاقات ضد السجل والكتالوج؛ يعيد قائمة المخالفات (فارغة = ناجح)."""
    ledger = ledger or {}
    errs: list[str] = []

    if str(ledger.get("inventory_status") or "") != "complete":
        errs.append(
            "جرد البطاقات وشاشات النهاية وقوائم التشغيل غير مكتمل "
            f"(inventory_status={ledger.get('inventory_status')!r}، يلزم «complete» "
            "بعد جرد الاستوديو الفعلي)؛ الجرد الناقص لا يثبت خلوّ المواضع من مرجع محذوف")

    deleted = _deleted_entries(ledger, registry, catalog)
    public = _public_ids(registry, catalog, deleted)
    views = _views(catalog)
    successful, weak = _successful_and_weak(ledger, public, views)

    # --- البطاقات: لا هدف/مصدر محذوف أو خاص أو خارج العامة ---
    rounds: dict[str, list[dict]] = defaultdict(list)
    for n, card in enumerate(ledger.get("cards") or []):
        if not isinstance(card, dict):
            errs.append(f"cards[{n}]: ليست كائنًا")
            continue
        status = str(card.get("status") or "active").strip().lower()
        if status in REMOVED_CARD_STATUSES:
            continue
        tag = f"cards[{n}] {card.get('source_video_id')}←{card.get('target_video_id')}"
        if status not in ACTIVE_CARD_STATUSES:
            errs.append(f"{tag}: حالة بطاقة غير معروفة «{status}»")
            continue
        for role, key in (("المصدر", "source_video_id"), ("الهدف", "target_video_id")):
            video_id = str(card.get(key) or "")
            if not video_id:
                errs.append(f"{tag}: بلا {key}")
            elif video_id in deleted:
                errs.append(f"{tag}: {role} فيديو محذوف/خاص ({video_id})؛ "
                            "تُزال البطاقة أو تُعاد توجيهها لفيلم عام")
            elif public and video_id not in public:
                errs.append(f"{tag}: {role} غير موجود في الأفلام العامة ({video_id})")
        if card.get("source_video_id") == card.get("target_video_id"):
            errs.append(f"{tag}: البطاقة تشير إلى فيلمها نفسه")
        rounds[str(card.get("round") or "current")].append(card)

    # --- العدل في كل جولة ---
    for round_name, cards in sorted(rounds.items()):
        targets = Counter(str(c.get("target_video_id")) for c in cards)
        sources = Counter(str(c.get("source_video_id")) for c in cards)
        for target, count in sorted(targets.items()):
            if count > 1:
                errs.append(f"جولة {round_name}: الهدف {target} أخذ {count} بطاقات؛ "
                            "العدل بطاقة واحدة لكل هدف في الجولة")
        for source, count in sorted(sources.items()):
            if count > 2:
                errs.append(f"جولة {round_name}: المصدر {source} يحمل {count} بطاقات؛ "
                            "الحد بطاقتان لكل مصدر من الأنجح في الجولة")
        if len(targets) * 2 < len(cards):
            errs.append(f"جولة {round_name}: {len(targets)} أهداف مميزة من {len(cards)} "
                        "بطاقات؛ يلزم أن تكون الأهداف المميزة نصف البطاقات على الأقل")
        weak_sources = sorted(set(sources) & weak)
        idle_successful = sorted(successful - set(sources))
        if weak_sources and idle_successful:
            errs.append(f"جولة {round_name}: مصدر ضعيف يروّج ({'، '.join(weak_sources)}) "
                        f"بينما فيلم ناجح بلا بطاقة ({'، '.join(idle_successful)})؛ "
                        "البطاقات من الأنجح أولًا")

    # --- قوائم التشغيل: لا عنصر محذوف ولا placeholder ---
    playlist_records = list(ledger.get("playlists") or [])
    if isinstance(playlists, dict) and isinstance(playlists.get("playlists"), list):
        playlist_records += playlists["playlists"]
    for playlist in playlist_records:
        if not isinstance(playlist, dict):
            continue
        pid = playlist.get("playlist_id") or playlist.get("id") or "?"
        for item in playlist.get("items") or []:
            if isinstance(item, dict):
                video_id = str(item.get("video_id") or item.get("id") or "")
                title = str(item.get("title") or "")
            else:
                video_id, title = str(item or ""), ""
            if any(marker in title.lower() or marker in video_id.lower()
                   for marker in PLACEHOLDER_MARKERS) or not video_id:
                errs.append(f"قائمة {pid}: عنصر «فيديو محذوف» placeholder باقٍ؛ يُزال من القائمة")
            elif video_id in deleted:
                errs.append(f"قائمة {pid}: عنصر لفيديو محذوف ({video_id})؛ يُزال من القائمة")
            elif public and video_id not in public:
                errs.append(f"قائمة {pid}: عنصر غير موجود في الأفلام العامة ({video_id})")

    # --- شاشات النهاية: اشتراك + الأفضل للمشاهد فقط ---
    for screen in ledger.get("end_screens") or []:
        if not isinstance(screen, dict):
            continue
        if str(screen.get("status") or "").strip().lower() in REMOVED_CARD_STATUSES:
            continue
        video_id = str(screen.get("video_id") or "?")
        if video_id in deleted:
            errs.append(f"شاشة نهاية {video_id}: سجل شاشة لفيديو محذوف باقٍ؛ يُنظَّف")
            continue
        elements = [_element_type(e) for e in screen.get("elements") or []]
        kinds = [kind for kind, _ in elements]
        for kind, target in elements:
            if target and target in deleted:
                errs.append(f"شاشة نهاية {video_id}: عنصر يشير إلى فيديو محذوف ({target})")
        if sorted(kinds) != ["best_for_viewer", "subscribe"]:
            errs.append(f"شاشة نهاية {video_id}: العناصر {kinds or '[]'}؛ قاعدة المالك "
                        "2026-12-17 عنصران فقط: اشتراك + الأفضل للمشاهد، "
                        "لا قائمة سلسلة ولا فيديو محدد")

    # --- أوصاف الأفلام الباقية: لا عنوان/معرّف/رابط لفيلم محذوف ---
    deleted_needles = []
    for video_id, entry in deleted.items():
        names = [entry["title"], *entry["aliases"]]
        deleted_needles.append((video_id, [n for n in names if n]))
    for film in _films(catalog):
        video_id = str(film.get("video_id") or "")
        if not video_id or video_id in deleted:
            continue
        description = str(film.get("description") or "")
        if not description:
            continue
        norm_desc = _norm(description)
        for dead_id, names in deleted_needles:
            if dead_id == video_id:
                continue
            if dead_id in description or f"watch?v={dead_id}" in description \
                    or f"youtu.be/{dead_id}" in description:
                errs.append(f"وصف {video_id}: يذكر معرّف/رابط فيلم محذوف ({dead_id})؛ يُنظَّف")
                continue
            for name in names:
                if _norm(name) and _norm(name) in norm_desc:
                    errs.append(f"وصف {video_id}: يذكر عنوان فيلم محذوف «{name}» "
                                f"({dead_id})؛ يُنظَّف")
                    break
    return errs


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def load_state(ledger_path=None, registry_path=None, catalog_path=None,
               playlists_path=None, deletion_cleanup_path=None):
    """يقرأ ملفات الحالة ويدمج محذوفي سجل الحذف في سجل البطاقات."""
    ledger = _load(Path(ledger_path) if ledger_path else STATE / "cards_ledger.json") or {}
    cleanup = _load(Path(deletion_cleanup_path) if deletion_cleanup_path
                    else STATE / "deletion_cleanup.json") or {}
    known = {str(d.get("video_id")) for d in ledger.get("deleted_videos") or []
             if isinstance(d, dict)}
    for record in cleanup.get("deletions") or []:
        if isinstance(record, dict) and str(record.get("video_id")) not in known:
            ledger.setdefault("deleted_videos", []).append({
                "video_id": record.get("video_id"),
                "title": record.get("title", ""),
                "aliases": record.get("aliases", []),
                "deleted_at": record.get("deleted_at", ""),
            })
    registry = _load(Path(registry_path) if registry_path else STATE / "film_registry.json")
    catalog = _load(Path(catalog_path) if catalog_path
                    else STATE / "published_metadata_catalog.json")
    playlists = _load(Path(playlists_path) if playlists_path else STATE / "playlists.json")
    return ledger, registry, catalog, playlists


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="حارس البطاقات وشاشات النهاية وتنظيف الحذف")
    parser.add_argument("command", nargs="?", default="check", choices=["check"])
    parser.add_argument("--ledger")
    parser.add_argument("--registry")
    parser.add_argument("--catalog")
    parser.add_argument("--playlists")
    parser.add_argument("--deletion-cleanup")
    args = parser.parse_args(argv)
    ledger, registry, catalog, playlists = load_state(
        args.ledger, args.registry, args.catalog, args.playlists, args.deletion_cleanup)
    errs = check(ledger, registry, catalog, playlists)
    for err in errs:
        print("✗", err)
    print(f"⛔ حارس البطاقات: {len(errs)} مخالفة" if errs
          else "✅ حارس البطاقات: لا مرجع لمحذوف، وشاشات النهاية اشتراك + الأفضل للمشاهد، والتوزيع عادل")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
