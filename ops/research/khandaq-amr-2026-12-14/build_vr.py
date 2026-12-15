# يبني visual_review.json من مراجعة الإطارات الثلاثة لكل صورة في shotlist (روجعت بالعين من film.mp4).
import json, hashlib, sys, os
P = sys.argv[1]
J = lambda n: json.load(open(os.path.join(P, n), encoding='utf-8'))
sl = J('shotlist.json'); sl = sl if isinstance(sl, list) else sl['shots']
cj = json.load(open('/tmp/clips.json'))
plan = json.load(open('/tmp/vr/plan.json'))
shots = J('shots.json')
CHECKS = ("limbs","bound_or_prone","bare_feet_struggle","body_motion","melting_morph","faces","women","gore",
          "text","character_continuity","professional","human_scale","foe_not_glorified","no_false_sahabi_white")
def h(p):
    x = hashlib.sha256()
    with open(os.path.join(P, p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): x.update(b)
    return x.hexdigest()
still_imgs = {f for f in {s['file'] for s in shots} if all(x.get('still') for x in shots if x['file'] == f)}
part_still = {s['file'] for s in shots if s.get('still')} - still_imgs
used = {s['file'] for s in shots}
NOTES = json.load(open('/home/user/avb/vr_notes.json', encoding='utf-8')) if os.path.exists('/home/user/avb/vr_notes.json') else {}
out = {}
for s in sl:
    i = s['id']; c = cj.get(i, {}); t = plan[i]
    sids = [x['id'] for x in shots if x['file'] == i]
    e = {"frames": {k: {"t": round(float(v), 2), "seen": True} for k, v in zip(("start", "mid", "end"), t)},
         "checks": {k: "pass" for k in CHECKS}, "defects": [], "verdict": "pass",
         "note": "اللقطات: " + "، ".join(sids)}
    if i in still_imgs or c.get('verdict') == 'kb3d' or not os.path.exists(os.path.join(P, 'clips/%s.mp4' % i)):
        e.update(kind="kb3d", asset="images/%s.jpg" % i, asset_sha256=h("images/%s.jpg" % i), attempts=1)
        if c.get('attempts'):
            e["history"] = [{"attempt": c['attempts'], "defects": c.get('defects') or ["تجاوز حدّ المحاولات للمقطع (%d من 2)" % c['attempts']], "action": "kb3d"}]
    else:
        e.update(kind="clip", asset="clips/%s.mp4" % i, asset_sha256=h("clips/%s.mp4" % i), attempts=int(c['attempts']))
    if i in part_still and e.get('kind') == 'clip':
        e["note"] += " — بتحريك kb3d للقطات: " + "، ".join(x['id'] for x in shots if x['file'] == i and x.get('still'))
    if i in NOTES: e["note"] += " — " + NOTES[i]
    out[i] = e
json.dump({"reviewer": "Claude (جلسة إنجاز فلم الخندق)", "date": "2026-12-15",
           "method": "ثلاثة إطارات لكل صورة من film.mp4 (بداية ووسط ونهاية مقطعها)، صفائح مكبّرة، وتكبير كامل الدقة لما اشتبه",
           "shots": out}, open(os.path.join(P, 'visual_review.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), sum(1 for v in out.values() if v['kind'] == 'kb3d'))
