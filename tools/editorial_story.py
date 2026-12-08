"""Additive, deterministic checks for a long-film editorial review receipt.

Observations are supplied by a reviewer; this module checks their coverage and
consistency, not whether it can recognize a person or an event in a video.
The caller binds reviews to sources and verifies/inspects export artifacts.
"""
from __future__ import annotations

OPENING_MS = (5000, 10000, 15000, 30000, 45000, 55000, 60000)
PROGRESS = {"init", "information", "escalation", "consequence", "turn", "climax", "resolution"}
DEVELOPMENT = PROGRESS - {"init"}
ROLES = PROGRESS | {"end_screen", "cta"}
SHOTS = {"close", "medium", "wide", "detail"}
MOTIONS = {"action", "place", "reaction", "result", "stillness"}


def text(x: object) -> bool:
    return isinstance(x, str) and bool(x.strip())


def norm(x: str) -> str:
    return " ".join(x.casefold().split())


def time(x: object, duration: int) -> bool:
    return type(x) is int and 0 <= x <= duration


def rows(raw: object) -> bool:
    return isinstance(raw, list) and all(isinstance(r, dict) for r in raw)


def check_story(story: dict, duration_ms: int, *, export: bool) -> list[str]:
    """Return blocker codes for both script/storyboard and actual export review."""
    if not isinstance(story, dict) or type(duration_ms) is not int or duration_ms < 60000:
        return ["story.invalid_or_too_short"]
    errors: list[str] = []
    for key in ("protagonist", "opponent", "stakes", "central_conflict", "main_question"):
        if not text(story.get(key)):
            errors.append(f"story.{key}.missing")
    if all(text(story.get(k)) for k in ("protagonist", "opponent")) and (
        norm(story["protagonist"]) == norm(story["opponent"])
    ):
        errors.append("story.identical_sides")

    segments = story.get("segments")
    if not rows(segments) or not segments:
        return errors + ["story.segments.missing"]
    by_id, previous_end = {}, 0
    bad_segments = False
    for idx, row in enumerate(segments):
        a, b, sid = row.get("start_ms"), row.get("end_ms"), row.get("id")
        required = ("id", "beat", "visual", "visual_key", "evidence")
        if (not time(a, duration_ms) or not time(b, duration_ms) or a != previous_end or a >= b
                or not all(text(row.get(k)) for k in required)
                or not isinstance(row.get("role"), str) or row["role"] not in ROLES
                or not isinstance(row.get("shot"), str) or row["shot"] not in SHOTS
                or not isinstance(row.get("motion"), str) or row["motion"] not in MOTIONS):
            errors.append(f"story.segments[{idx}].invalid")
            bad_segments = True
            continue
        if sid in by_id:
            errors.append(f"story.segments[{idx}].duplicate_id")
            bad_segments = True
        by_id[sid] = row
        previous_end = b
    if previous_end != duration_ms:
        errors.append("story.segments.incomplete_coverage")
        bad_segments = True
    if bad_segments:
        return errors

    def at(ms):
        if not time(ms, duration_ms):
            return None
        return next((r for r in segments if r["start_ms"] <= ms < r["end_ms"]), segments[-1])

    def role_at(ms, allowed):
        row = at(ms)
        return row is not None and row["role"] in allowed

    last_progress = max((r["end_ms"] for r in segments if r["role"] in PROGRESS), default=0)
    first = [r for r in segments if r["role"] == "init"]
    peaks = [r for r in segments if r["role"] == "climax"]
    if len(first) != 1:
        errors.append("story.central_conflict.not_single")
    if len(peaks) != 1 or not role_at(story.get("climax_ms"), {"climax"}):
        errors.append("story.main_climax.not_single_or_bad_time")
    climax_end = peaks[0]["end_ms"] if len(peaks) == 1 else duration_ms
    after_story = False
    after_cta = False
    prior_beats = set()
    visual_functions = set()
    for idx, row in enumerate(segments):
        if row["role"] not in PROGRESS:
            after_story |= row["role"] == "end_screen"
            after_cta |= row["role"] == "cta"
            continue
        if after_story:
            errors.append(f"story.segments[{idx}].end_screen_interrupts")
        if after_cta and row["role"] in {"init", "escalation", "turn", "climax"}:
            errors.append(f"story.segments[{idx}].cta_interrupts_escalation")
        beat = norm(row["beat"])
        function = (norm(row["visual_key"]), row["shot"], row["role"], row["motion"], norm(row["visual"]))
        if beat in prior_beats:
            errors.append(f"story.segments[{idx}].repeated_beat")
        if function in visual_functions:
            errors.append(f"story.segments[{idx}].repeated_visual_without_new_function")
        prior_beats.add(beat)
        visual_functions.add(function)
    if len({r["shot"] for r in segments if r["role"] in PROGRESS}) < 3:
        errors.append("story.visual.insufficient_shot_variety")

    stages = (("conflict_ms", 10000, {"init"}), ("orientation_ms", 30000, PROGRESS),
              ("first_development_ms", 60000, DEVELOPMENT))
    for key, upto, allowed in stages:
        ms = story.get(key)
        if not time(ms, duration_ms) or ms > upto or not role_at(ms, allowed):
            errors.append(f"story.opening.{key}")
    when = story.get("conflict_ms"), story.get("orientation_ms"), story.get("first_development_ms")
    if all(time(x, duration_ms) for x in when) and (when[1] < when[0] or when[2] <= when[0]):
        errors.append("story.opening.event_order")
    if first and first[0]["start_ms"] > 10000:
        errors.append("story.opening.cold_intro")

    opening = story.get("opening")
    if not rows(opening) or len(opening) != len(OPENING_MS):
        errors.append("story.opening.checkpoints_missing")
    else:
        opening_evidence = set()
        for ms, row in zip(OPENING_MS, opening):
            active = at(ms)
            e = row.get("evidence")
            if (type(row.get("ms")) is not int or row["ms"] != ms
                    or active is None or row.get("scene_id") != active["id"] or not text(e)):
                errors.append(f"story.opening.checkpoint.{ms}")
            elif norm(e) in opening_evidence:
                errors.append(f"story.opening.repeated_checkpoint_evidence.{ms}")
            else:
                opening_evidence.add(norm(e))

    promises = story.get("promises")
    outcomes = []
    surfaces = set()
    promises_seen = set()
    if not rows(promises) or not promises:
        errors.append("story.promises.missing")
    else:
        for idx, row in enumerate(promises):
            surface = row.get("surface")
            if surface not in ("title", "thumbnail") or not text(row.get("text")) or not text(row.get("evidence")):
                errors.append(f"story.promises[{idx}].invalid")
                continue
            surfaces.add(surface)
            sig = surface, norm(row["text"])
            if sig in promises_seen:
                errors.append(f"story.promises[{idx}].duplicate")
            promises_seen.add(sig)
            h, s, p, f = (row.get(k) for k in ("hint_ms", "start_ms", "partial_ms", "fulfill_ms"))
            if not all(time(x, duration_ms) for x in (h, s, p, f)):
                errors.append(f"story.promises[{idx}].time_invalid")
                continue
            if not (h <= 10000 and h <= s <= p <= f and p <= 60000 and 3*s < 2*duration_ms
                    and role_at(h, PROGRESS) and role_at(s, PROGRESS)
                    and role_at(p, DEVELOPMENT) and role_at(f, DEVELOPMENT)):
                errors.append(f"story.promises[{idx}].late_or_unfulfilled")
            outcomes.append(f)
    if surfaces != {"title", "thumbnail"}:
        errors.append("story.promises.surface_missing")

    # Progress must occur within each window; one long static shot does not
    # count as new progress every 30 seconds merely by spanning those windows.
    if last_progress == 0:
        errors.append("story.visual.no_progress")
    else:
        for start in range(0, last_progress, 30000):
            end = min(start + 30000, last_progress)
            if not any(start <= r["start_ms"] < end and r["role"] in PROGRESS for r in segments):
                errors.append(f"story.visual.no_progress.{start}")

    curiosity = story.get("curiosity")
    if not rows(curiosity) or not curiosity:
        errors.append("story.curiosity.missing")
    else:
        links = []
        prior = set()
        for i, c in enumerate(curiosity):
            begin, end = c.get("ms"), c.get("answer_ms")
            q = c.get("question")
            if (not time(begin, duration_ms) or not time(end, duration_ms)
                    or begin >= end or not text(q) or not text(c.get("evidence"))
                    or not role_at(begin, PROGRESS) or not role_at(end, DEVELOPMENT)
                    or at(begin)["id"] != c.get("scene_id")):
                errors.append(f"story.curiosity[{i}].unearned_or_unanswered")
                continue
            if norm(q) in prior:
                errors.append(f"story.curiosity[{i}].recycled_question")
            prior.add(norm(q))
            links.append((begin, end))
        for start in range(0, last_progress, 60000):
            end = min(start + 60000, last_progress)
            # An unanswered central question may carry a minute if this minute
            # still advances it; it need not invent a new question for its own sake.
            if not any(a < end and b >= start for a, b in links):
                errors.append(f"story.curiosity.no_open_question.{start}")

    cta = story.get("cta")
    if not rows(cta):
        errors.append("story.cta.review_missing")
    else:
        cta_segments = [r for r in segments if r["role"] == "cta"]
        cta_positions = set()
        for i, row in enumerate(cta):
            a, b = row.get("start_ms"), row.get("end_ms")
            if not time(a, duration_ms) or not time(b, duration_ms) or a >= b:
                errors.append(f"story.cta[{i}].time_invalid")
                continue
            if (a, b) in cta_positions:
                errors.append(f"story.cta[{i}].duplicate")
            cta_positions.add((a, b))
            if (not text(row.get("text")) or len(row["text"].split()) > 20
                    or not text(row.get("evidence"))):
                errors.append(f"story.cta[{i}].not_short_or_unevidenced")
            if a < max(240000, climax_end, max(outcomes, default=0)):
                errors.append(f"story.cta[{i}].before_climax_or_promise")
        if cta_positions != {(r["start_ms"], r["end_ms"]) for r in cta_segments}:
            errors.append("story.cta.scene_time_mismatch")
    return errors
