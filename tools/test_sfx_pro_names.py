# -*- coding: utf-8 -*-
"""اختبار فرز الأرشيف الاحترافي بالاسم (2026-12-21): لا يرفض الاسم السليم لمقطع داخل كلمة، ويرفض الموسيقى والخيال والرعب."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx_pro  # noqa: E402


class Names(unittest.TestCase):
    def test_kept(self):
        for name, cat in [
            ('SWRD_Sword Passing Whoosh 01_344 Audio_Medieval Weapons.wav', 'whoosh'),
            ('HORS_Horse Gallop Crossing River_X_Horses.wav', 'horses'),
            ('FIRE_Torch Rising Flame_X_Fire.wav', 'torch'),
            ('CHAIN_Chains Dragging Rusty Metal Mechanism_X.wav', 'chains'),
            ('BOW_Bow String Release_X_Archery.wav', 'bowstring'),
            ('SIEGE_Siege Engine Trebuchet Release_X.wav', 'catapult'),
            ('WIND_Desert Wind Howling Velocity_X.wav', 'wind'),
        ]:
            self.assertEqual(sfx_pro.categorize(name), cat, name)

    def test_banned(self):
        for name in [
            'IMPT_Bubble Sci Fi Hit 04_344 Audio_Elemental Palette Designed Vol 1.wav',
            "FIRE_Witch's Cauldron Fire Crackling_344 Audio_Haunting Ambiences Vol 5.wav",
            'BRTH_Specimen Breathing, Mad Scientist Lab_344 Audio.wav',
            'MUSC_Female Choir Singing_X.wav',
            'SONG_Folk Song Guitar.wav',
            'CROWD_Stadium Applause_X.wav',
            'BELL_Church Bells Toll_X.wav',
        ]:
            self.assertIsNone(sfx_pro.categorize(name), name)


if __name__ == '__main__':
    unittest.main()
