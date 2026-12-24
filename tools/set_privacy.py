# -*- coding: utf-8 -*-
"""تغيير خصوصية فيديو منشور بالواجهة البرمجيّة (عامّ ⇄ غير مدرج)، بلا حذفٍ ولا لمسٍ لغير الخصوصية.

أمر المالك 2026-10-05: المقطعان «3 أوت 2026» رُفعا عمداً، أحدهما لتطبيق منبر والآخر لمصحفك، ومرتبطان بالمتجر:
«اجعلهما غير مدرجين إن كانت سياسة المتجر تسمح بذلك دون حذفهما».
- سياسة Google Play في فيديو صفحة التطبيق: عامٌّ أو غير مدرج، لا خاصّ، وقابلٌ للتضمين، بلا تحقيقٍ للدخل، وبلا قيد عمر.
  ⇒ «غير مدرج» جائز، و«خاصّ» ممنوع هنا. والأداة ترفض «خاصّ» لكلّ فيديو موسومٍ بالمتجر.
- يُقرأ وضع الفيديو كاملاً أوّلاً. ثم يُرسَل في التحديث كلُّ حقلٍ قابلٍ للكتابة كما هو، وتتغيّر الخصوصية وحدها.
  (part=status يعيد ما لم يُرسل إلى افتراضه، وقد يُطفئ التضمين الذي يشترطه المتجر.)
- ثم يُقرأ مرّةً ثانية للتحقّق: الخصوصية الجديدة، والتضمين باقٍ.
- ⛔ لا حذف بحال (أمر المالك الدائم).

الطلب: ops/privacy_pending/<videoId>.json = {"privacy": "unlisted", "store": true, "سبب": "…"}.
ما نجح يُنقل إلى ops/state/privacy_done/، وما رُفض يبقى في الطابور مع سببه.

أمر المالك 2026-12-23 (ريلز الحكايات): «اجعل القائمة عامة وواحدة فقط من تلك الريلزات عامة». فأُضيف:
- "channel": "hikayat" في الطلب يختار تفويض قناة الحكايات (python tools/set_privacy.py --channel يطبعه للسير)،
  ولا يُكتب شيء إن كان الحساب المفوَّض لغيرها. وطلبات الدفعة الواحدة لقناة واحدة.
- "kind": "playlist" لقائمةٍ تشغيل: يُحفظ عنوانها ووصفها وتتغيّر خصوصيتها وحدها، وتُنفَّذ بعد الفيديوهات.
- "public_members": [معرّفات] في طلب القائمة: تُقرأ خصوصية كل فيديو فيها بعد التنفيذ، ويسقط الشوط إن كان العامّ غيرَ هذه.

الشوط 37377637752: تغيّر 9umHdqczPJQ، وقُرئ CL4RGstCWc0 «عامّاً» بعد تحديثه مباشرةً. ⇒ يُقرأ جوابُ التحديث نفسه، ثم يُعاد
التحقّق بمهلٍ متزايدة (قراءة يوتيوب تتأخّر أحياناً عن الكتابة)، وإن بقي على حاله أُعيد التحديث مرّةً واحدة،
وإن أخفق طُبعت حقول الحالة التي تفسّر الرفض (لا سرّ فيها: الفيديو عامّ).
"""
import glob, io, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PENDING = os.path.join('ops', 'privacy_pending')
DONE = os.path.join('ops', 'state', 'privacy_done')
WRITABLE = ('embeddable', 'license', 'publicStatsViewable', 'selfDeclaredMadeForKids', 'containsSyntheticMedia')
ALLOWED = {'public', 'unlisted', 'private'}
WAITS = (0, 5, 10, 20)                          # ثوانٍ بين قراءات التحقّق
WHY = ('uploadStatus', 'failureReason', 'rejectionReason', 'publishAt', 'madeForKids', 'selfDeclaredMadeForKids')
SLEEP = time.sleep
APPEAL = os.path.join('ops', 'state', 'appeal')   # فيديوهات طلب إعادة النظر (tools/appeal_upload.py)


def appeal_ids(folder: str = APPEAL) -> set:
    """معرّفات فيديوهات الاعتراض المسجَّلة: غير مدرجة دائماً، ولا تُجعل عامّة من هنا (طلب المالك 2026-12-11)."""
    out = set()
    for f in glob.glob(os.path.join(folder, '*.json')):
        with io.open(f, encoding='utf-8') as fh:
            vid = json.load(fh).get('video_id')
        if vid:
            out.add(vid)
    return out


CHANNELS = {'history': 'UCda-VgyvZwAH5_Pl1elVEnw', 'hikayat': 'UC7owFa1Z0P8vv5tSzhRYfPw'}


def pending() -> list:
    """(المعرّف، المسار، الطلب) لكل طلب، والقوائم بعد الفيديوهات."""
    out = []
    for f in sorted(glob.glob(os.path.join(PENDING, '*.json'))):
        with io.open(f, encoding='utf-8') as fh:
            out.append((os.path.splitext(os.path.basename(f))[0], f, json.load(fh)))
    return sorted(out, key=lambda x: x[2].get('kind') == 'playlist')


def batch_channel(reqs: list) -> str:
    """قناة الدفعة: واحدة لكل طلباتها، وhistory عند السكوت (كما كانت)."""
    chans = {r.get('channel', 'history') for _, _, r in reqs} or {'history'}
    if len(chans) != 1 or not chans <= set(CHANNELS):
        raise SystemExit('⛔ طلبات الدفعة لقناة واحدة معروفة: %s' % sorted(chans))
    return chans.pop()


def set_playlist(svc, pid: str, req: dict, quota=None) -> tuple[bool, dict]:
    """خصوصية قائمة تشغيل وحدها، ثم قراءتها وقراءة خصوصية أعضائها من يوتيوب."""
    def read():
        quota and quota.spend('read', pid)
        items = svc.playlists().list(part='snippet,status', id=pid).execute().get('items', [])
        return items[0] if items else None
    cur, want = read(), req.get('privacy')
    if cur is None or want not in ALLOWED:
        print('⛔ %s: %s' % (pid, 'لا توجد القائمة' if cur is None else 'خصوصيةٌ غير معروفة')); return False, {}
    title = cur['snippet'].get('title')
    if cur['status']['privacyStatus'] != want:
        # ⛔ playlists.update يمحو ما لم يُرسل من الوصف واللغة ⇒ تُعاد كما قُرئت
        sn = {k: cur['snippet'][k] for k in ('title', 'description', 'defaultLanguage') if k in cur['snippet']}
        svc.playlists().update(part='snippet,status', body={
            'id': pid, 'snippet': sn, 'status': {'privacyStatus': want}}).execute()
        quota and quota.spend('video_update', pid)
        for w in WAITS:
            SLEEP(w)
            cur = read()
            if cur and cur['status']['privacyStatus'] == want:
                break
    got = cur and cur['status']['privacyStatus']
    ok = got == want
    print('%s القائمة %s «%s»: %s' % ('✅' if ok else '⛔', pid, title, got))
    members, tok = [], None
    while True:
        r = svc.playlistItems().list(part='contentDetails', playlistId=pid, maxResults=50, pageToken=tok).execute()
        members += [i['contentDetails']['videoId'] for i in r.get('items', [])]
        tok = r.get('nextPageToken')
        if not tok:
            break
    seen = {}
    for i in range(0, len(members), 50):
        for v in svc.videos().list(part='status', id=','.join(members[i:i + 50])).execute().get('items', []):
            seen[v['id']] = v['status']['privacyStatus']
    quota and quota.spend('read', pid)
    for v in members:
        print('   %s: %s' % (v, seen.get(v, 'لم يُقرأ')))
    if 'public_members' in req:
        public = {v for v, p in seen.items() if p == 'public'}
        if public != set(req['public_members']) or set(seen) != set(members):
            print('⛔ العامّ في القائمة %s والمطلوب %s' % (sorted(public), sorted(req['public_members']))); ok = False
    return ok, {'النتيجة': got, 'العنوان': title, 'الأعضاء': seen}


def plan(status: dict, req: dict) -> tuple[dict | None, str]:
    """جسم status للتحديث من الوضع الحاليّ والطلب، أو (None، السبب) إن لم يلزم تحديثٌ أو لم يجز."""
    want = req.get('privacy')
    if want not in ALLOWED:
        return None, 'خصوصيةٌ غير معروفة: %r' % want
    if req.get('appeal') and want == 'public':
        return None, 'فيديو طلب إعادة النظر لا يكون عامّاً (يبقى غير مدرج)'
    if req.get('store') and want == 'private':
        return None, 'فيديو صفحةٍ في المتجر لا يكون خاصّاً (سياسة Google Play: عامٌّ أو غير مدرج)'
    if status.get('privacyStatus') == want and (not req.get('store') or status.get('embeddable', True)):
        return None, 'على الحال المطلوبة أصلاً'
    body = {k: status[k] for k in WRITABLE if k in status}
    body['privacyStatus'] = want
    if req.get('store'):
        body['embeddable'] = True               # شرط المتجر: يُضمَّن في صفحة التطبيق
    return body, ''


def run(svc, quota=None) -> int:
    bad = 0
    os.makedirs(DONE, exist_ok=True)
    reqs = pending()
    if any('channel' in r for _, _, r in reqs):
        want = CHANNELS[batch_channel(reqs)]
        got = svc.channels().list(part='id', mine=True).execute()['items'][0]['id']
        quota and quota.spend('read', 'channel')
        if got != want:
            raise SystemExit('⛔ تفويض يوتيوب لقناةٍ أخرى (%s) — لا تعديل' % got)
    for vid, f, req in reqs:
        if req.get('kind') == 'playlist':
            ok, res = set_playlist(svc, vid, req, quota)
            if not ok:
                bad += 1; continue
            with io.open(os.path.join(DONE, vid + '.json'), 'w', encoding='utf-8') as fh:
                fh.write(json.dumps(dict(req, **res), ensure_ascii=False, indent=1))
            os.remove(f)
            continue
        if vid in appeal_ids():
            req['appeal'] = True
        items = svc.videos().list(part='status,snippet', id=vid).execute().get('items', [])
        quota and quota.spend('read', vid)
        if not items:
            print('⛔ %s: لا يوجد في القناة' % vid); bad += 1; continue
        st = items[0]['status']
        body, why = plan(st, req)
        if body is None:
            print('%s %s: %s' % ('✅' if why.startswith('على الحال') else '⛔', vid, why))
            if not why.startswith('على الحال'):
                bad += 1; continue
        else:
            ok = False
            for attempt in (1, 2):                  # تحديثٌ ثم إعادةٌ واحدة إن لم يظهر أثره
                r = svc.videos().update(part='status', body={'id': vid, 'status': body}).execute()
                quota and quota.spend('video_update', vid)
                print('%s: جوابُ التحديث %d: %s' % (vid, attempt, ((r or {}).get('status') or {}).get('privacyStatus')))
                for w in WAITS:
                    SLEEP(w)
                    st = svc.videos().list(part='status', id=vid).execute()['items'][0]['status']
                    quota and quota.spend('read', vid)
                    ok = st.get('privacyStatus') == req['privacy'] and (not req.get('store') or st.get('embeddable'))
                    if ok:
                        break
                if ok:
                    break
            print('%s %s: %s، التضمين %s' % ('✅' if ok else '⛔', vid, st.get('privacyStatus'), st.get('embeddable')))
            if not ok:
                print('   حالةُ الفيديو:', {k: st[k] for k in WHY if k in st})
                bad += 1; continue
        rec = dict(req, النتيجة=st.get('privacyStatus'), التضمين=st.get('embeddable'), العنوان=items[0]['snippet'].get('title'))
        io.open(os.path.join(DONE, vid + '.json'), 'w', encoding='utf-8').write(json.dumps(rec, ensure_ascii=False, indent=1))
        os.remove(f)
    return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--channel']:           # للسير: أيُّ خانة تفويض تُجلب
        print(batch_channel(pending())); sys.exit(0)
    import quota as q
    if len(sys.argv) < 2:
        sys.argv.append('proj')                 # publish_youtube يقرأ sys.argv[1] عند الاستيراد
    from publish_youtube import yt
    sys.exit(run(yt(), q))
