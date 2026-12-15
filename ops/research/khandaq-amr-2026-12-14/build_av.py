"""يبني av_timeline.json من المزج الفعلي لفلم الخندق: أزمنة الكتل كما يضعها mont_hybrid (atempo 1.05 والفجوة والإمساكات)،
ولقطات timeline.json، ومدد المقاطع، والمؤثرات بنوافذ sfx_cues."""
import json, os, sys, subprocess as sp
sys.path.insert(0, '/home/user/mutafail-factory/tools')
import sfx_cues, make_subs
P = sys.argv[1]
J = lambda n: json.load(open(os.path.join(P, n), encoding='utf-8'))
shots, tl, blocks = J('shots.json'), J('timeline.json'), make_subs.film_blocks(P)
rows = make_subs.cues(P, blocks)
BT = {}
for b, (s, e, _) in zip(blocks, rows):
    d = make_subs.audio_dur(os.path.join(P, 'audio', b['id'] + '.wav'))
    BT[b['id']] = (s, s + d / 1.05)
dur = lambda f: float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',f],capture_output=True,text=True).stdout)
# الإمساك الصامت المقصود (لقطة hold بلا كتل في mont_hybrid) صمتٌ مسجّل: يُعلَّم pause على الكتلة التي تسبقه
HOLD_AFTER = set()
for i, s in enumerate(shots):
    if s.get('hold') and not s.get('blocks'):
        prev = [b for t in shots[:i] for b in (t.get('blocks') or [])]
        if prev: HOLD_AFTER.add(prev[-1])
out_b = [{"id": k, "start": round(a, 3), "end": round(z, 3), "words": [], "pause": k in HOLD_AFTER} for k, (a, z) in BT.items()]
out_s = []
for s in shots:
    st, ln = tl[s['id']]
    c = os.path.join(P, 'clips', s['id'] + '.mp4')
    e = {"id": s['id'], "start": round(st, 3), "end": round(st + ln, 3), "blocks": s.get('blocks') or []}
    if os.path.exists(c) and not s.get('still'):
        kd = dur(c); L = ln + 2 * 0.04 * 0  # النافذة المرئية
        e["kind"] = "clip"
        if ln <= kd * 1.15:
            e["clip_dur"] = round(ln, 3)
        else:
            e["clip_dur"] = round(kd * 1.15, 3); e["fill_kb3d_s"] = round(ln - kd * 1.15, 3)
    else:
        e["kind"] = "card" if s.get('kind') in ('map', 'compare') or s.get('map') else "kb3d"
    if not e["blocks"] and s.get('hold'):
        e["hold_reason"] = "إمساك صامت مقصود في الافتتاح بعد ذروة (hold %.1f ث)" % s['hold']
    out_s.append(e)
cs = J('sfx_cues.json'); by = {b['id']: b for b in blocks}
# زمن الفعل المرئي من المعاينة البصرية المسجّلة (av_sync_review.json: visible_action_t) لا من تقدير
RV = J('av_sync_review.json').get('sfx', {}) if os.path.exists(os.path.join(P, 'av_sync_review.json')) else {}
out_x = []
for c in cs['cues']:
    a, _ = sfx_cues.cue_window(c, BT, by)
    out_x.append({"id": c['id'], "t": round(a, 3), "action_t": (RV.get(c['id']) or {}).get('visible_action_t'), "anchor_block": c['block'], "event": c.get('event'), "silence": False})
json.dump({"blocks": out_b, "shots": out_s, "sfx": out_x}, open(os.path.join(P, 'av_timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out_b), len(out_s), len(out_x))
