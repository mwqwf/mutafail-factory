# -*- coding: utf-8 -*-
"""الحركة المجانية لصور «ajaib5» كلها إلا الخمس التي لجروك: tools/hybrid_motion.py على لوحة عمودية.

    python3 ops/research/ajaib5/motion.py <مجلد العمل وفيه images/ بصور مكبّرة وخرائط عمقها، وaudio/>
يقصّ اللقطات القريبة، ويقصّ كل صورة 9:16 إلى WORK/hy، ويكتب WORK/hybrid.json بمدد من الصوت الحقيقي. ثم:
    python3 tools/hybrid_motion.py WORK/hybrid.json WORK/hy WORK/clips --portrait --jobs 4
الإحداثيات أدناه بنقاط على صورة عرضها 500 (كما تُرى في صحيفة المعاينة)؛ B عرضه غير ذلك.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import mkreel_short as m  # noqa: E402

CROPS = {"e01m": ("e01h", (.115, .335, .575)), "e03o": ("e03g", (.230, 0, .850)), "e01n": ("e01k", (.52, .165, 1.0))}      # مصدر، ويسار وأعلى ويمين
B = {"e02k": 600, "e01m": 600, "e03o": 600, "e01n": 600}
MIST, DUST, TEAL = [226, 212, 192], [214, 180, 132], [120, 185, 195]


def cam(z0, z1, at=(.5, .45), pan=(0, 0), par=30, shake=0, **k):
    return dict(zoom=[z0, z1], at=list(at), pan=list(pan), par=par, shake=shake, **k)


def sail(poly, a, b, amp, hz=.45):
    return dict(poly=poly, **{"from": a, "to": b}, amp=amp, hz=hz, waves=.8)


S = {
 "e01a": dict(camera=cam(1.02, 1.12, (.45, .5), shake=5), cloth=[sail([(100, 0), (430, 110), (440, 180), (370, 300), (60, 265), (85, 100)], (250, 40), (270, 290), 10)],
              water=[dict(poly=[(100, 298), (500, 285), (500, 365), (110, 340)], flow=[16, 2], glint=.3)],
              sway=[dict(poly=[(215, 415), (340, 415), (340, 525), (215, 525)], pivot=(205, 450), deg=2, hz=.45)],
              lift=[dict(poly=[(60, 385), (125, 385), (125, 475), (60, 475)], by=[2, -5], hz=.5, phase=1), dict(poly=[(370, 390), (470, 390), (470, 505), (370, 505)], by=[-2, -5], hz=.4, phase=2)]),
 "e01b": dict(camera=cam(1.02, 1.15, (.45, .52)), flames=[[405, 58, 34, 62, 110]], water=[dict(poly=[(95, 415), (365, 415), (370, 545), (105, 545)], flow=[5, 3], glint=.4, period=3)],
              sway=[dict(poly=[(355, 0), (480, 0), (480, 170), (355, 170)], pivot=(420, 0), deg=1.2, hz=.35)]),
 "e01c": dict(camera=cam(1.07, 1.11, pan=(-60, 0), par=45), clouds=[dict(poly=[(0, 0), (500, 0), (500, 130), (250, 215), (0, 210)], v=[7, 0])],
              water=[dict(poly=[(0, 238), (55, 238), (60, 330), (100, 360), (300, 420), (500, 520), (500, 560), (0, 560)], flow=[10, 2], glint=.35)]),
 "e01d": dict(camera=cam(1.15, 1.04, pan=(0, -70), par=40), clouds=[dict(poly=[(0, 0), (500, 0), (500, 110), (0, 160)], v=[12, 0])],
              water=[dict(poly=[(0, 495), (500, 470), (500, 890), (0, 890)], flow=[16, 5], glint=.4), dict(poly=[(170, 255), (420, 290), (400, 330), (60, 400), (40, 330)], flow=[9, 2], glint=.3)],
              rays=[dict(poly=[(40, 60), (200, 60), (150, 190), (0, 190)], gain=.25)]),
 "e01e": dict(camera=cam(1.02, 1.15, (.38, .6)), rays=[dict(poly=[(195, 75), (300, 110), (250, 330), (100, 310)], gain=.2)],
              motes=[dict(poly=[(180, 75), (310, 110), (300, 520), (70, 480)], n=90)], lift=[dict(poly=[(280, 255), (500, 290), (500, 400), (290, 410)], by=[2, -5], hz=.4)]),
 "e01f": dict(camera=cam(1.02, 1.17, (.5, .42), par=55, shake=3), clouds=[dict(poly=[(60, 0), (500, 0), (500, 250), (60, 250)], v=[8, 0])],
              water=[dict(poly=[(0, 440), (500, 440), (500, 890), (0, 890)], flow=[0, 26], glint=.4)], lift=[dict(poly=[(130, 50), (410, 50), (370, 478), (135, 478)], by=[0, -8], hz=.33)]),
 "e01g": dict(camera=cam(1.05, 1.14, (.48, .45), shake=7), water=[dict(poly=[(0, 600), (500, 600), (500, 890), (0, 890)], flow=[22, 4], glint=.4), dict(poly=[(0, 225), (500, 225), (500, 340), (0, 340)], flow=[14, 2], glint=.3)],
              sway=[dict(poly=[(285, 283), (325, 283), (325, 350), (270, 410), (250, 370)], pivot=(262, 372), deg=3, hz=.7)],
              crowd=[dict(poly=[(0, 310), (175, 310), (175, 470), (0, 470)], amp=3, cell=70, hz=.8), dict(poly=[(330, 330), (500, 330), (500, 470), (330, 470)], amp=3, cell=70, hz=.8)]),
 "e01h": dict(camera=cam(1.03, 1.12, (.5, .35), shake=4), water=[dict(poly=[(40, 188), (345, 188), (500, 385), (500, 545), (20, 530)], flow=[16, 3], glint=.4)],
              sway=[dict(poly=[(305, 128), (385, 128), (410, 290), (330, 330), (298, 255)], pivot=(350, 300), deg=2.6, hz=.75)]),
 "e01m": dict(camera=cam(1.0, 1.16, (.42, .62), shake=4), lift=[dict(poly=[(170, 545), (395, 545), (395, 740), (300, 900), (130, 900), (165, 680)], by=[2, -7], hz=.55)],
              cloth=[dict(poly=[(360, 580), (600, 560), (600, 895), (330, 895)], **{"from": (450, 560), "to": (470, 900)}, amp=5, hz=.5)]),
 "e01n": dict(camera=cam(1.02, 1.14, (.62, .32), par=40, shake=4), cloth=[sail([(0, 0), (315, 0), (240, 190), (140, 370), (0, 470)], (60, 40), (170, 330), 8)],
              sway=[dict(poly=[(375, 115), (470, 125), (465, 235), (408, 235)], pivot=(437, 235), deg=3.2, hz=.95), dict(poly=[(455, 125), (530, 150), (528, 240), (475, 240)], pivot=(502, 240), deg=3, hz=1.1),
                    dict(poly=[(500, 85), (600, 85), (590, 225), (525, 225)], pivot=(560, 228), deg=3, hz=.85)],
              lift=[dict(poly=[(0, 510), (150, 530), (240, 620), (262, 770), (215, 890), (0, 895)], by=[0, -7], hz=.4)],
              water=[dict(poly=[(0, 895), (240, 880), (600, 950), (600, 1067), (0, 1067)], flow=[10, 14], glint=.45), dict(poly=[(262, 745), (368, 745), (368, 800), (262, 800)], flow=[8, 2], glint=.4)],
              dust=[dict(at=(300, 850), r=(60, 50), v=[14, -26], a=.35, rgb=[245, 240, 230])]),
 "e01i": dict(camera=cam(1.04, 1.30, (.68, .37), par=45, shake=4), water=[dict(poly=[(0, 362), (500, 362), (500, 660), (0, 660)], flow=[0, 20], glint=.45)],
              clouds=[dict(poly=[(240, 40), (500, 30), (500, 335), (250, 300)], v=[6, 0])], cloth=[sail([(45, 215), (70, 0), (500, 0), (470, 25)], (150, 180), (220, 0), 6)]),
 "e01j": dict(camera=cam(1.14, 1.03, (.5, .4), shake=3), water=[dict(poly=[(0, 290), (500, 275), (500, 890), (0, 890)], flow=[0, -22], glint=.45)], clouds=[dict(poly=[(0, 0), (500, 0), (500, 240), (0, 90)], v=[8, 0])],
              lift=[dict(poly=[(125, 120), (385, 120), (400, 400), (110, 400)], by=[0, -7], hz=.5), dict(poly=[(0, 200), (120, 200), (120, 330), (0, 330)], by=[0, -4], hz=.45, phase=1.5), dict(poly=[(370, 200), (500, 200), (500, 330), (370, 330)], by=[0, -4], hz=.5, phase=2.5)]),
 "e01l": dict(camera=cam(1.02, 1.15, (.5, .5)), water=[dict(poly=[(285, 215), (500, 200), (500, 500), (340, 500)], flow=[7, 2], glint=.4), dict(poly=[(235, 430), (335, 430), (335, 700), (235, 700)], flow=[0, 60], period=1.1)],
              rays=[dict(poly=[(380, 60), (500, 60), (500, 300), (330, 300)], gain=.12)]),
 "e02b": dict(camera=cam(1.02, 1.17, (.46, .42)), flames=[[32, 18, 36, 72, 130]], lift=[dict(poly=[(165, 440), (400, 440), (410, 690), (170, 700)], by=[0, -5], hz=.32), dict(poly=[(0, 730), (500, 760), (500, 890), (0, 890)], by=[0, 5], hz=.32)],
              cloth=[dict(poly=[(0, 130), (140, 180), (130, 600), (0, 740)], **{"from": (150, 400), "to": (0, 430)}, amp=9, hz=.5), dict(poly=[(430, 100), (500, 60), (500, 720), (410, 600)], **{"from": (420, 400), "to": (500, 430)}, amp=9, hz=.5)]),
 "e02c": dict(camera=cam(1.02, 1.13, (.5, .4)), flames=[[69, 322, 22, 42, 120]], motes=[dict(poly=[(220, 0), (440, 0), (440, 155), (220, 155)], n=45, v=[0, 0], rgb=[225, 235, 255], size=1.2)],
              lift=[dict(poly=[(150, 290), (350, 290), (370, 450), (130, 450)], by=[0, -3], hz=.28)]),
 "e02d": dict(camera=cam(1.02, 1.17, (.5, .36), par=50), flames=[[16, 172, 28, 34, 80], [103, 222, 24, 30, 80], [374, 222, 24, 30, 80], [452, 172, 26, 32, 80]],
              rays=[dict(poly=[(20, 40), (70, 50), (190, 430), (50, 430)], gain=.2)], motes=[dict(poly=[(20, 40), (90, 50), (200, 430), (40, 430)], n=50)],
              cloth=[dict(poly=[(185, 400), (318, 400), (312, 612), (185, 612)], **{"from": (250, 330), "to": (250, 612)}, amp=6, hz=.45)]),
 "e02e": dict(camera=cam(1.04, 1.24, (.5, .54), shake=5), flames=[[37, 26, 24, 54, 130]], rays=[dict(poly=[(208, 470), (228, 470), (228, 488), (208, 488)], gain=.9, hz=.5, soft=2), dict(poly=[(274, 470), (294, 470), (294, 488), (274, 488)], gain=.9, hz=.5, soft=2)],
              sway=[dict(poly=[(85, 0), (125, 0), (125, 170), (85, 170)], pivot=(105, 170), deg=.9, hz=.6), dict(poly=[(385, 0), (425, 0), (425, 170), (385, 170)], pivot=(405, 170), deg=.9, hz=.55)],
              dust=[dict(at=(110, 520), r=(70, 110), v=[6, 40], a=.35, rgb=DUST), dict(at=(390, 520), r=(70, 110), v=[-6, 40], a=.35, rgb=DUST)]),
 "e02g": dict(camera=cam(1.03, 1.13, (.5, .42)), flames=[[430, 0, 36, 72, 140], [290, 135, 16, 24, 50]], lift=[dict(poly=[(0, 60), (200, 100), (330, 360), (290, 490), (0, 690)], by=[9, -3], hz=.3)],
              cloth=[dict(poly=[(0, 0), (190, 40), (150, 650), (0, 700)], **{"from": (215, 350), "to": (0, 370)}, amp=9, hz=.5)]),
 "e02h": dict(camera=cam(1.02, 1.15, (.5, .32), gallop=2), flames=[[20, 100, 22, 42, 60], [475, 118, 20, 38, 60]], crowd=[dict(poly=[(0, 165), (170, 165), (170, 290), (0, 290)], amp=6, cell=45, hz=1.2), dict(poly=[(320, 165), (500, 165), (500, 290), (320, 290)], amp=6, cell=45, hz=1.2)],
              cloth=[dict(poly=[(165, 370), (330, 370), (325, 595), (165, 595)], **{"from": (245, 260), "to": (245, 595)}, amp=10, hz=.95)]),
 "e02i": dict(camera=cam(1.02, 1.14, (.5, .32)), flames=[[83, 12, 22, 72, 160], [152, 204, 15, 20, 50]], sway=[dict(poly=[(283, 183), (313, 183), (316, 265), (283, 265)], pivot=(300, 262), deg=4, hz=.6)],
              crowd=[dict(poly=[(0, 290), (500, 290), (500, 400), (0, 400)], amp=2, cell=90, hz=.35)]),
 "e02j": dict(camera=cam(1.03, 1.17, (.5, .4), pan=(0, -40)), flames=[[87, 18, 18, 52, 150]], water=[dict(poly=[(125, 255), (240, 232), (370, 255), (365, 325), (250, 352), (130, 325)], flow=[8, 4], glint=.6, period=2)]),
 "e02k": dict(camera=cam(1.02, 1.13, (.42, .42)), flames=[[50, 293, 26, 48, 70]], clouds=[dict(poly=[(0, 0), (600, 0), (600, 330), (120, 330), (0, 200)], v=[9, 0])], rays=[dict(poly=[(400, 280), (560, 280), (560, 400), (400, 400)], gain=.12)],
              cloth=[dict(poly=[(150, 400), (300, 400), (290, 565), (160, 565)], **{"from": (225, 300), "to": (225, 565)}, amp=9, hz=.9)], dust=[dict(at=(420, 480), r=(260, 60), v=[45, -2], a=.16, rgb=DUST)]),
 "e03b": dict(camera=cam(1.17, 1.04, (.5, .4), par=60), clouds=[dict(poly=[(0, 0), (500, 0), (500, 90), (0, 90)], v=[8, 0])], dust=[dict(at=(50, 250), r=(100, 45), v=[26, 0], a=.3, rgb=MIST)],
              cloth=[dict(poly=[(235, 270), (440, 355), (430, 420), (290, 505), (245, 440)], **{"from": (245, 320), "to": (430, 390)}, amp=18, hz=.8)]),
 "e03c": dict(camera=cam(1.05, 1.13, (.55, .4), pan=(60, 0), par=45), crowd=[dict(poly=[(0, 375), (155, 375), (155, 485), (0, 485)], amp=4, cell=35, hz=1.3), dict(poly=[(355, 375), (500, 375), (500, 475), (355, 475)], amp=4, cell=35, hz=1.3)],
              dust=[dict(at=(70, 390), r=(170, 60), v=[36, -4], a=.4, rgb=DUST), dict(at=(440, 380), r=(150, 60), v=[36, -4], a=.4, rgb=DUST)],
              cloth=[dict(poly=[(150, 330), (345, 330), (345, 540), (150, 540)], **{"from": (250, 230), "to": (250, 540)}, amp=9, hz=.6)], sway=[dict(poly=[(340, 160), (435, 160), (435, 215), (340, 215)], pivot=(330, 212), deg=1.4, hz=.35)]),
 "e03d": dict(camera=cam(1.04, 1.20, (.5, .42), par=50), sway=[dict(poly=[(165, 235), (305, 265), (300, 330), (185, 305)], pivot=(172, 262), deg=4, hz=.33), dict(poly=[(0, 480), (250, 470), (250, 690), (0, 690)], pivot=(125, 700), deg=1.3, hz=.4)],
              water=[dict(poly=[(270, 640), (500, 655), (500, 890), (0, 890), (0, 705)], flow=[12, 3], glint=.4)], dust=[dict(at=(320, 330), r=(260, 110), v=[16, 0], a=.3, rgb=TEAL)],
              rays=[dict(poly=[(x - 14, y - 7), (x + 14, y - 7), (x + 14, y + 7), (x - 14, y + 7)], gain=1.0, hz=h, soft=2) for x, y, h in ((85, 453, .5), (358, 456, .4), (215, 430, .6), (462, 430, .45))]),
 "e03e": dict(camera=cam(1.04, 1.14, (.5, .42), shake=8), dust=[dict(at=(170, 540), r=(190, 50), v=[-50, -8], a=.4, rgb=DUST)],
              sway=[dict(poly=[(35, 250), (122, 250), (122, 400), (40, 430)], pivot=(65, 410), deg=3.4, hz=.95), dict(poly=[(398, 265), (480, 265), (490, 420), (410, 430)], pivot=(445, 415), deg=-3.4, hz=.85), dict(poly=[(284, 298), (314, 298), (314, 345), (284, 345)], pivot=(294, 352), deg=6, hz=1.1)],
              cloth=[dict(poly=[(135, 380), (300, 380), (290, 520), (135, 520)], **{"from": (230, 310), "to": (210, 520)}, amp=10, hz=1)]),
 "e03f": dict(camera=cam(1.13, 1.03, (.5, .3)), rays=[dict(poly=[(230, 60), (440, 60), (500, 270), (160, 270)], gain=.12, to=.28)], clouds=[dict(poly=[(0, 0), (500, 0), (500, 75), (0, 60)], v=[7, 0])],
              crowd=[dict(poly=[(0, 235), (115, 235), (115, 330), (0, 330)], amp=4, cell=45, hz=.6), dict(poly=[(370, 235), (500, 235), (500, 330), (370, 330)], amp=4, cell=45, hz=.6)],
              sway=[dict(poly=[(125, 178), (172, 178), (178, 262), (138, 262)], pivot=(162, 270), deg=1.8, hz=.35), dict(poly=[(345, 178), (390, 178), (375, 262), (340, 262)], pivot=(352, 270), deg=-1.8, hz=.35)],
              cloth=[dict(poly=[(95, 420), (420, 420), (420, 670), (95, 670)], **{"from": (255, 300), "to": (255, 670)}, amp=8, hz=.4)]),
 "e03g": dict(camera=cam(1.03, 1.12, (.45, .35), par=50), clouds=[dict(poly=[(0, 0), (500, 0), (500, 110), (0, 100)], v=[10, 0])], dust=[dict(at=(20, 290), r=(75, 40), v=[24, 0], a=.3, rgb=MIST)],
              cloth=[dict(poly=[(235, 260), (490, 330), (480, 440), (300, 450), (245, 340)], **{"from": (255, 300), "to": (480, 360)}, amp=20, hz=.85)]),
 "e03o": dict(camera=cam(1.02, 1.17, (.42, .28), par=45, shake=4), clouds=[dict(poly=[(0, 0), (600, 0), (600, 205), (0, 200)], v=[12, 0])],
              sway=[dict(poly=[(382, 245), (560, 245), (560, 350), (440, 440), (382, 400)], pivot=(385, 375), deg=2.4, hz=.45)],
              cloth=[dict(poly=[(380, 560), (600, 610), (600, 840), (390, 900), (360, 700)], **{"from": (370, 640), "to": (600, 740)}, amp=20, hz=.9)]),
 "e03h": dict(camera=cam(1.02, 1.15, (.5, .3), par=50), dust=[dict(at=(180, 140), r=(330, 50), v=[26, 0], a=.4, rgb=MIST), dict(at=(330, 230), r=(300, 40), v=[18, 0], a=.25, rgb=MIST)],
              cloth=[dict(poly=[(0, 430), (500, 430), (500, 550), (0, 550)], **{"from": (250, 380), "to": (250, 550)}, amp=5, hz=.45)]),
 "e03i": dict(camera=cam(1.06, 1.14, (.55, .5), pan=(50, 10), par=35), sway=[dict(poly=[(0, 110), (400, 160), (400, 330), (0, 350)], pivot=(200, 345), deg=1.0, hz=.4)],
              cloth=[dict(poly=p, **{"from": a, "to": b}, amp=k, hz=1.0, waves=w, soft=3) for p, a, b, k, w in (
                  ([(180, 380), (260, 400), (330, 430), (380, 480), (490, 510), (495, 552), (330, 520), (290, 450)], (180, 385), (490, 530), 7, 2.4),
                  ([(40, 385), (100, 395), (140, 440), (185, 475), (180, 498), (100, 480), (45, 440)], (45, 385), (182, 487), 7, 2),
                  ([(140, 325), (240, 355), (345, 395), (340, 418), (250, 400), (150, 360)], (140, 335), (342, 408), 5, 2.4),
                  ([(315, 372), (375, 395), (430, 405), (492, 428), (490, 447), (420, 440), (360, 415)], (315, 376), (490, 437), 5, 2),
                  ([(100, 408), (160, 415), (218, 432), (215, 450), (150, 445)], (100, 412), (216, 441), 5, 2))]),
 "e03k": dict(camera=cam(1.03, 1.14, (.5, .3), par=45), cloth=[dict(poly=[(100, 400), (335, 400), (330, 632), (95, 632)], **{"from": (220, 260), "to": (220, 632)}, amp=8, hz=.5)],
              movers=[dict(poly=[(272, 243), (392, 240), (392, 286), (272, 286)], toward=(400, 215), k=.8, bob=3, hz=1.6, roll=.4, grow=5)]),
 "e03l": dict(camera=cam(1.16, 1.04, (.5, .4), pan=(0, 60)), sway=[dict(poly=[(0, 0), (405, 0), (345, 130), (280, 220), (60, 270), (0, 230)], pivot=(0, 270), deg=1.1, hz=.35)], rays=[dict(poly=[(340, 20), (470, 20), (470, 150), (340, 150)], gain=.12)],
              dust=[dict(at=(330, 380), r=(260, 60), v=[40, -3], a=.25, rgb=DUST)]),
 "e03m": dict(camera=cam(1.02, 1.14, (.5, .42)), clouds=[dict(poly=[(0, 0), (500, 0), (500, 85), (120, 130), (0, 110)], v=[9, 0])], dust=[dict(at=(300, 480), r=(260, 50), v=[24, -6], a=.25, rgb=DUST)],
              crowd=[dict(poly=p, amp=4, cell=60, hz=.9) for p in ([(232, 280), (335, 280), (335, 360), (232, 360)], [(105, 360), (155, 360), (155, 405), (105, 405)], [(388, 368), (438, 368), (438, 422), (388, 422)], [(38, 325), (92, 325), (92, 365), (38, 365)], [(450, 330), (480, 330), (480, 365), (450, 365)])]),
 "e03n": dict(camera=cam(1.20, 1.03, (.5, .4), par=35), clouds=[dict(poly=[(0, 0), (500, 0), (500, 180), (0, 170)], v=[12, 0])], rays=[dict(poly=[(370, 100), (500, 100), (500, 230), (370, 230)], gain=.1, to=.12)]),
}


def spans(work):
    blocks = {b["id"]: b for b in json.loads((HERE / "blocks.json").read_text(encoding="utf-8"))}
    out = {}
    for r in json.loads((HERE / "reels.json").read_text(encoding="utf-8")):
        for i, s, e in m.timeline(r, blocks, work)[0]["spans"]:
            out.setdefault(i, []).append(round(e - s, 2))
    return out


def main(work):
    hy, img = work / "hy", work / "images"
    hy.mkdir(exist_ok=True), (work / "clips").mkdir(exist_ok=True)
    for k, (src, (x0, y0, x1)) in CROPS.items():
        for tail in (".jpg", "_depth.png"):
            im = Image.open(img / (src + tail))
            w, h = im.size
            im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y0 * h + (x1 - x0) * w * 16 / 9))).resize((1188, 2112), Image.LANCZOS).save(img / (k + tail), quality=95)
    dur, out = spans(work), {}
    for k, s in S.items():
        w, h = Image.open(img / (k + ".jpg")).size
        for tail in (".jpg", "_depth.png"):
            im = Image.open(img / (k + tail))
            cw, ch = min(im.width, im.height * 9 / 16), min(im.height, im.width * 16 / 9)
            x, y = (im.width - cw) / 2, (im.height - ch) / 2
            im.crop((round(x), round(y), round(x + cw), round(y + ch))).resize((1188, 2112), Image.LANCZOS).save(hy / (k + tail), quality=96)
        u = w / B.get(k, 500)
        cw, ch = min(w, h * 9 / 16), min(h, w * 16 / 9)
        fx, fy = (lambda x: (x * u - (w - cw) / 2) / cw), (lambda y: (y * u - (h - ch) / 2) / ch)
        pt = lambda p: [round(fx(p[0]), 4), round(fy(p[1]), 4)]  # noqa: E731
        wd, ht = u / cw, u / ch
        o = dict(seconds=round(sum(dur[k]) + .24, 2), camera=s["camera"])
        for kind, items in s.items():
            if kind == "camera":
                continue
            if kind == "flames":
                o[kind] = [[*pt(f[:2]), f[2] * wd, f[3] * ht, f[4] * wd] for f in items]
                continue
            o[kind] = []
            for c in items:
                c = dict(c)
                for f in ("poly",):
                    if f in c:
                        c[f] = [pt(p) for p in c[f]]
                for f in ("from", "to", "pivot", "at", "toward"):
                    if isinstance(c.get(f), tuple):
                        c[f] = pt(c[f])
                if "r" in c:
                    c["r"] = [c["r"][0] * wd, c["r"][1] * ht]
                o[kind].append(c)
        out[k] = o
    (work / "hybrid.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    starts = {}
    for k, d in dur.items():
        if k in out and len(d) > 1:
            starts[k] = [round(sum(d[:i]) + .04 * i, 2) for i in range(len(d))]
    print(len(out), "لقطة،", round(sum(o["seconds"] for o in out.values())), "ثانية", starts)
    return starts


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
