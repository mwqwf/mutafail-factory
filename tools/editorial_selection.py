"""Editorial receipt checks: demand, packaging, feature end screens and reels.

These checks supplement existing factory guard thresholds. Evidence references
are intentionally separate from claims and must be resolved by the caller.
Performance targets are descriptive post-publication benchmarks, not passes.
"""
from datetime import date
import math
import re
import unicodedata
from urllib.parse import parse_qs, urlsplit


PERFORMANCE_TARGETS = {
    "film": {"retention_55s_percent": 59, "average_viewed_percent": 45, "organic_ctr_percent": 8},
    "reel": {"stayed_to_watch_percent": 70, "average_viewed_percent": 90},
}
REEL_TARGET_MS = (25_000, 28_000)
_ID = re.compile(r"^[a-zA-Z0-9_][a-zA-Z0-9_.:-]{0,127}$")
_DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
_HOLLOW = {"pass", "ok", "yes", "done", "true", "todo", "tbd", "na", "none",
           "موافق", "تم", "نجح", "جيد", "ممتاز", "صحيح", "غير متاح", "لا يوجد", "لا شيء"}


def _obj(x):
    return x if isinstance(x, dict) else {}


def _list(x):
    return x if isinstance(x, list) else []


def _normal(x):
    if not isinstance(x, str):
        return ""
    s = unicodedata.normalize("NFKC", x).casefold().translate(
        str.maketrans("أإآٱىـ", "ااااي "))
    return " ".join(re.sub(r"[^\w\s]", "", s).split())


def _detail(x):
    s = _normal(x)
    return len(s) >= 6 and s not in _HOLLOW and len(s.split()) >= 2


def _label(x):
    s = _normal(x)
    return bool(s) and s not in _HOLLOW


def _id(x):
    return isinstance(x, str) and bool(_ID.fullmatch(x))


def _url(x):
    if not isinstance(x, str) or any(c.isspace() for c in x):
        return False
    try:
        p = urlsplit(x)
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password
    except ValueError:
        return False


def _observed(x):
    if not isinstance(x, str) or not _DATE.fullmatch(x):
        return False
    try:
        return date.fromisoformat(x) <= date.today()
    except ValueError:
        return False


def _measure(x):
    d = _obj(x)
    v = d.get("value")
    return (_label(d.get("name")) and _label(d.get("unit")) and
            (type(v) is int or (type(v) is float and math.isfinite(v))) and v >= 0)


def _ms(value, duration):
    return type(value) is int and 0 <= value <= duration


def _youtube_id(url):
    if not _url(url):
        return None
    p = urlsplit(url)
    if p.hostname in {"www.youtube.com", "youtube.com", "m.youtube.com"} and p.path == "/watch":
        ids = parse_qs(p.query).get("v", [])
        v = ids[0] if len(ids) == 1 else None
    elif p.hostname == "youtu.be":
        v = p.path.strip("/")
    else:
        return None
    return v if v and re.fullmatch(r"[a-zA-Z0-9_-]+", v) else None


def _demand(data):
    demand = _obj(data.get("demand"))
    rows = _list(demand.get("candidates"))
    errors, ids, topics, prior_urls = [], set(), set(), set()
    if len(rows) < 3:
        errors.append("demand: at least three distinct candidates are required")
    for i, x in enumerate(rows):
        c = _obj(x)
        label = f"demand.candidates[{i}]"
        cid, title = c.get("id"), _normal(c.get("topic"))
        if not _id(cid) or cid in ids or not _label(title) or title in topics:
            errors.append(f"{label}: unique id and topic required")
        else:
            ids.add(cid)
            topics.add(title)
        if not (_url(c.get("source_url")) and _observed(c.get("observed_at"))
                and _measure(c.get("measure")) and _id(c.get("evidence"))):
            errors.append(f"{label}: dated demand measurement, source and evidence required")
        audience = _obj(c.get("audience"))
        flag = audience.get("status")
        if not _detail(audience.get("detail")) or flag not in ("measured", "unavailable"):
            errors.append(f"{label}: document audience signal or why it is unavailable")
        elif flag == "measured" and not (_url(audience.get("source_url"))
                and _observed(audience.get("observed_at")) and _id(audience.get("evidence"))):
            errors.append(f"{label}: measured audience signal lacks source evidence")
        similar = _list(c.get("similar"))
        if not similar or any(not (_label(s.get("title")) and _url(s.get("source_url"))
                and _observed(s.get("observed_at")) and _measure(s.get("measure"))
                and _id(s.get("evidence"))) for s in map(_obj, similar)):
            errors.append(f"{label}: comparable performance with real source evidence is required")
        if not all(_detail(c.get(k)) for k in ("conflict", "confrontation", "non_repeat_reason")):
            errors.append(f"{label}: conflict, confrontation and prior-film distinction required")
        prior = list(map(_obj, _list(c.get("prior_films_checked"))))
        if not prior or any(not _label(p.get("title")) or not _url(p.get("source_url")) for p in prior):
            errors.append(f"{label}: identify the prior films actually checked")
        if title and any(_normal(p.get("title")) == title for p in prior):
            errors.append(f"{label}: repeats the title of a prior film")
        if cid == demand.get("selected_id"):
            prior_urls.update(v for p in prior if (v := _youtube_id(p.get("source_url"))))
    compared = set()
    reasons = set()
    for x in _list(demand.get("comparison")):
        row = _obj(x)
        cid, why = row.get("candidate_id"), row.get("why")
        if (not _id(cid) or cid not in ids or cid in compared or not _detail(why)
                or _normal(why) in reasons):
            errors.append("demand.comparison: compare each candidate once with a distinct reason")
        else:
            compared.add(cid)
            reasons.add(_normal(why))
    if compared != ids or not _id(demand.get("selected_id")) or demand["selected_id"] not in ids:
        errors.append("demand: comparison must cover every candidate and identify the actual selection")
    if not _detail(demand.get("selection_reason")):
        errors.append("demand: justify the selected candidate against alternatives")
    return errors, prior_urls


def _packaging(data):
    pack = _obj(data.get("packaging"))
    rows = _list(pack.get("concepts"))
    ids, pictures, axes, errors = set(), set(), [], []
    if len(rows) < 3:
        errors.append("packaging: at least three independent concepts required")
    for i, x in enumerate(rows):
        c = _obj(x)
        label = f"packaging.concepts[{i}]"
        cid = c.get("id")
        if not _id(cid) or cid in ids:
            errors.append(f"{label}: unique id required")
        else:
            ids.add(cid)
        visual_axes = ("focus", "composition", "dramatic_element")
        concept = tuple(_normal(c.get(k)) for k in visual_axes)
        if not _label(c.get("title")) or not all(_detail(c.get(k)) for k in
                (*visual_axes, "conflict", "content_match")):
            errors.append(f"{label}: identify visible conflict, composition, element and scene match")
        if any(sum(a != b for a, b in zip(old, concept)) < 2 for old in axes):
            errors.append(f"{label}: concept cannot differ only by minor edits or a single visual field")
        axes.append(concept)
        if c.get("important_elements_clear") is not True or c.get("uncluttered") is not True:
            errors.append(f"{label}: essential elements must be clear and uncluttered")
        screens = [_obj(c.get(k)) for k in ("phone", "tv")]
        imgs = [c.get("asset"), *(s.get("asset") for s in screens)]
        if any(not _id(x) for x in imgs) or len(set(imgs)) != 3 or pictures.intersection(imgs):
            errors.append(f"{label}: unique thumbnail, phone, and TV evidence required")
        else:
            pictures.update(imgs)
        if any(not _detail(s.get("observation")) for s in screens):
            errors.append(f"{label}: record separate readability observations for phone and TV")
    selected = pack.get("selected_id")
    if not _id(selected) or selected not in ids:
        errors.append("packaging: select an audited concept")
    return errors


def _end_screen(data, duration, prior_urls):
    e = _obj(data.get("end_screen"))
    prior = _obj(e.get("prior_film"))
    expected = _youtube_id(prior.get("url"))
    errors = []
    if (not expected or expected != prior.get("id") or not _label(prior.get("title"))
            or not _detail(prior.get("relationship"))):
        errors.append("end_screen: identify a previous linked film and explain direct relevance")
    if expected and expected not in prior_urls:
        errors.append("end_screen: linked film must appear in the selected topic's prior-film check")
    if not _id(e.get("scene_id")) or not _id(e.get("evidence")) or not _detail(e.get("transition")):
        errors.append("end_screen: scene, timed evidence and natural transition required")
    a, b, c = e.get("start_ms"), e.get("end_ms"), e.get("climax_end_ms")
    if not all(_ms(v, duration) for v in (a, b, c)) or not 0 < c <= a < b <= duration:
        errors.append("end_screen: end-screen interval must start after the climax has ended")
    return errors


def _reel(data, duration):
    r = _obj(data.get("reel"))
    onset, climax = r.get("onset_ms"), r.get("climax_ms")
    errors = []
    if not _ms(onset, duration) or onset > 1_000:
        errors.append("reel: actual event must start within one second")
    if not _ms(climax, duration) or not _ms(onset, duration) or not onset < climax < duration:
        errors.append("reel: one climax must follow the opening and precede the ending")
    if not all(_detail(r.get(k)) for k in ("conflict", "climax", "ending")):
        errors.append("reel: describe a single conflict, climax, and natural replayable ending")
    a, b = r.get("opening_evidence"), r.get("closing_evidence")
    if not _id(a) or not _id(b) or a == b:
        errors.append("reel: separate onset and ending evidence required")
    if r.get("intro") is True or r.get("filler") is True or r.get("manufactured_loop") is True:
        errors.append("reel: no intro, filler, or manufactured loop")
    if duration > 60_000:
        review = _obj(r.get("long_review"))
        if not _detail(review.get("reason")) or not _id(review.get("evidence")):
            errors.append("reel: over 60 seconds requires a documented special review")
    return errors


def check_selection(data: dict, duration_ms: int, *, reel: bool, export: bool) -> list[str]:
    """Validate claims for the authoritative duration; bind references at both stages."""
    if not isinstance(data, dict) or type(duration_ms) is not int or duration_ms <= 0:
        return ["editorial: invalid receipt or authoritative duration"]
    if reel:
        return _reel(data, duration_ms)
    demand_errors, prior_urls = _demand(data)
    return demand_errors + _packaging(data) + _end_screen(data, duration_ms, prior_urls)


def selection_evidence(data: dict, *, reel: bool) -> list[tuple[str, str]]:
    """Evidence IDs with required semantic kind for authoritative binding."""
    refs = []

    def include(kind, value):
        if _id(value):
            refs.append((value, kind))

    d = _obj(data)
    if reel:
        r = _obj(d.get("reel"))
        for k in ("opening_evidence", "closing_evidence"):
            include("timestamp", r.get(k))
        include("timestamp", _obj(r.get("long_review")).get("evidence"))
    else:
        for c in map(_obj, _list(_obj(d.get("demand")).get("candidates"))):
            include("source", c.get("evidence"))
            aud = _obj(c.get("audience"))
            if aud.get("status") == "measured":
                include("source", aud.get("evidence"))
            for s in map(_obj, _list(c.get("similar"))):
                include("source", s.get("evidence"))
        for c in map(_obj, _list(_obj(d.get("packaging")).get("concepts"))):
            include("thumbnail", c.get("asset"))
            for k in ("phone", "tv"):
                include(k, _obj(c.get(k)).get("asset"))
        include("timestamp", _obj(d.get("end_screen")).get("evidence"))
    return list(dict.fromkeys(refs))
