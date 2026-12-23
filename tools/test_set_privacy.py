# -*- coding: utf-8 -*-
"""تغيير الخصوصية (tools/set_privacy.py) بلا شبكة: التحديث يحفظ كلّ حقلٍ ويغيّر الخصوصية وحدها، والمتجر يرفض «خاصّ»
ويُبقي التضمين، وما على حاله لا يُحدَّث، ولا حذف."""
import io, json, os, sys, tempfile, unittest
import unittest.mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import set_privacy as sp  # noqa: E402

ST = {'privacyStatus': 'public', 'embeddable': True, 'license': 'youtube', 'publicStatsViewable': True,
      'selfDeclaredMadeForKids': False, 'uploadStatus': 'processed'}


class Fake:
    def __init__(self, status, lag=0, ignore=False):
        # lag: قراءاتٌ تعيد الحال القديمة بعد التحديث (تأخّر القراءة عن الكتابة)؛ ignore: يوتيوب يقبل ولا يغيّر
        self.status, self.updates, self.deleted, self.lag, self.ignore, self.old = dict(status), [], False, lag, ignore, None

    def videos(self):
        me = self

        class V:
            def list(self, part, id):
                class R:
                    def execute(_):
                        if me.old is not None and me.lag > 0:
                            me.lag -= 1
                            return {'items': [{'status': dict(me.old), 'snippet': {'title': '3 أوت 2026'}}]}
                        return {'items': [{'status': dict(me.status), 'snippet': {'title': '3 أوت 2026'}}]}
                return R()

            def update(self, part, body):
                class R:
                    def execute(_):
                        me.updates.append(body)
                        if me.ignore:
                            return {'id': body['id'], 'status': dict(me.status)}
                        me.old = dict(me.status) if me.old is None else me.old
                        me.status.update(body['status']); return body
                return R()

            def delete(self, id):
                me.deleted = True
        return V()


class PlanTest(unittest.TestCase):
    def test_only_privacy_changes_and_store_rules(self):
        body, _ = sp.plan(ST, {'privacy': 'unlisted', 'store': True})
        self.assertEqual(body, {'embeddable': True, 'license': 'youtube', 'publicStatsViewable': True,
                                'selfDeclaredMadeForKids': False, 'privacyStatus': 'unlisted'})
        self.assertIsNone(sp.plan(ST, {'privacy': 'private', 'store': True})[0])          # المتجر لا يقبل الخاصّ
        self.assertIsNone(sp.plan(dict(ST, privacyStatus='unlisted'), {'privacy': 'unlisted', 'store': True})[0])
        self.assertIsNone(sp.plan(ST, {'privacy': 'hidden'})[0])


class RunTest(unittest.TestCase):
    def test_queue_update_verify_move_no_delete(self):
        d = tempfile.mkdtemp(); cwd = os.getcwd(); os.chdir(d)
        try:
            os.makedirs(sp.PENDING)
            json.dump({'privacy': 'unlisted', 'store': True}, open(os.path.join(sp.PENDING, 'CL4RGstCWc0.json'), 'w'))
            yt = Fake(ST)
            self.assertEqual(sp.run(yt), 0)
            self.assertEqual(yt.status['privacyStatus'], 'unlisted')
            self.assertTrue(yt.status['embeddable'])
            self.assertFalse(yt.deleted)
            self.assertFalse(os.path.exists(os.path.join(sp.PENDING, 'CL4RGstCWc0.json')))
            rec = json.load(io.open(os.path.join(sp.DONE, 'CL4RGstCWc0.json'), encoding='utf-8'))
            self.assertEqual(rec['النتيجة'], 'unlisted')
        finally:
            os.chdir(cwd)


class LagTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.cwd = os.getcwd(); os.chdir(self.d)
        os.makedirs(sp.PENDING)
        json.dump({'privacy': 'unlisted', 'store': True}, open(os.path.join(sp.PENDING, 'CL4RGstCWc0.json'), 'w'))
        self.slept = []
        self.p = unittest.mock.patch.object(sp, 'SLEEP', self.slept.append)
        self.p.start()

    def tearDown(self):
        self.p.stop(); os.chdir(self.cwd)

    def test_stale_read_is_waited_out_not_failed(self):         # الشوط 37377637752
        yt = Fake(ST, lag=2)
        self.assertEqual(sp.run(yt), 0)
        self.assertEqual(len(yt.updates), 1)                     # لا تحديثَ ثانٍ ما دامت القراءة لحقت
        self.assertEqual(self.slept, [0, 5, 10])

    def test_ignored_update_retried_once_then_reported(self):
        yt = Fake(ST, ignore=True)
        self.assertEqual(sp.run(yt), 1)
        self.assertEqual(len(yt.updates), 2)
        self.assertTrue(os.path.exists(os.path.join(sp.PENDING, 'CL4RGstCWc0.json')))   # يبقى في الطابور
        self.assertFalse(yt.deleted)


class _R:
    def __init__(self, v):
        self.v = v

    def execute(self):
        return self.v


class FakeChannel:
    """قناة فيها قائمة خاصّة وثلاثة ريلز خاصّة."""
    def __init__(self, cid):
        self.cid, self.writes = cid, []
        self.vids = {v: {'privacyStatus': 'private', 'embeddable': True} for v in ('a', 'b', 'c')}
        self.pl = {'id': 'PL1', 'snippet': {'title': 'كنوز', 'description': 'وصف', 'defaultLanguage': 'ar'},
                   'status': {'privacyStatus': 'private'}}

    def channels(self):
        return unittest.mock.Mock(list=lambda **k: _R({'items': [{'id': self.cid}]}))

    def playlistItems(self):
        return unittest.mock.Mock(list=lambda **k: _R({'items': [{'contentDetails': {'videoId': v}} for v in self.vids]}))

    def playlists(self):
        def update(part, body):
            self.writes.append(body['id'])
            self.pl.update(snippet=body['snippet'], status=body['status']); return _R(body)
        return unittest.mock.Mock(list=lambda **k: _R({'items': [json.loads(json.dumps(self.pl))]}), update=update)

    def videos(self):
        def update(part, body):
            self.writes.append(body['id']); self.vids[body['id']].update(body['status']); return _R(body)
        return unittest.mock.Mock(update=update, list=lambda part, id: _R({'items': [
            {'id': v, 'status': dict(self.vids[v]), 'snippet': {'title': v}} for v in id.split(',')]}))


class PlaylistTest(unittest.TestCase):
    """أمر المالك 2026-12-23: القائمة عامّة وريل واحد فقط عامّ في قناة الحكايات."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.cwd = os.getcwd(); os.chdir(self.d); os.makedirs(sp.PENDING)
        self.p = unittest.mock.patch.object(sp, 'SLEEP', lambda s: None); self.p.start()
        self.put('PL1', {'channel': 'hikayat', 'kind': 'playlist', 'privacy': 'public', 'public_members': ['b']})
        self.put('b', {'channel': 'hikayat', 'privacy': 'public'})

    def tearDown(self):
        self.p.stop(); os.chdir(self.cwd)

    def put(self, name, req):
        with open(os.path.join(sp.PENDING, name + '.json'), 'w') as f:
            json.dump(req, f)

    def test_one_reel_and_playlist_public_rest_private(self):
        yt = FakeChannel(sp.CHANNELS['hikayat'])
        self.assertEqual(sp.run(yt), 0)
        self.assertEqual(yt.writes, ['b', 'PL1'])
        self.assertEqual([v['privacyStatus'] for v in yt.vids.values()], ['private', 'public', 'private'])
        self.assertEqual(yt.pl['snippet'], {'title': 'كنوز', 'description': 'وصف', 'defaultLanguage': 'ar'})
        self.assertEqual(os.listdir(sp.PENDING), [])

    def test_unexpected_public_member_fails(self):
        yt = FakeChannel(sp.CHANNELS['hikayat']); yt.vids['c']['privacyStatus'] = 'public'
        self.assertEqual(sp.run(yt), 1)

    def test_wrong_account_or_mixed_channels_write_nothing(self):
        yt = FakeChannel(sp.CHANNELS['history'])
        with self.assertRaises(SystemExit):
            sp.run(yt)
        self.assertEqual(yt.writes, [])
        self.put('x', {'privacy': 'public'})
        with self.assertRaises(SystemExit):
            sp.batch_channel(sp.pending())


if __name__ == '__main__':
    unittest.main()
