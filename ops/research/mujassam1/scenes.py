# -*- coding: utf-8 -*-
"""لقطات الريلين مجسمات متحركة. كل لقطة دالة تبني مشهدها وتعيد update(t, u).

    python3 ops/research/mujassam1/scenes.py WORK g01a [g01b …] [--preview 3] [--size 540x960] [--samples 20] [--fps 25] [--threads 0]
يكتب WORK/frames/<لقطة>/0000.png… (يُكمل من حيث توقف)، وWORK/frames/<لقطة>/points.json لمواضع الشروح على الشاشة.
لا نبي ولا صحابي يظهر ولا يُجسَّد: g02 كله بلا إنسان. والناس في g01 قطع بلا وجوه، ولا أحد قرب النار.
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from kit3d import *  # noqa: E402,F403
import kit3d as K  # noqa: E402

SEC = json.loads((HERE / "seconds.json").read_text())
POINTS: dict = {}
SHOTS = {}


def shot(f):
    SHOTS[f.__name__] = f
    return f


# ═════════ مواد مشتركة ═════════
def iron(): return mat("iron", (.21, .20, .20), (.09, .08, .08), .42, .85, 5, .5)
def plate(): return mat("plate", (.26, .235, .22), (.13, .10, .085), .48, .8, 2.5, .4, rand=.35)
def wood(): return mat("wood", (.34, .20, .10), (.16, .085, .04), .8, 0, 3, .5, (1, 7, 7), rand=.25)
def sand(): return mat("sand", (.46, .30, .165), (.25, .155, .085), 1, 0, 1.1, .9, detail=15)
def stone(): return mat("stone", (.62, .50, .36), (.36, .28, .20), .95, 0, 2.2, .5)


# ═════════ الكبش ═════════
def build_ram(eyes=True, men=False):
    """آلة الحصار: هيكل على عجل ملبّس بصفائح الحديد، وفي جوفه جذع معلّق رأسه حديد."""
    R = empty("ram")
    r = random.Random(4)
    d = dict(root=R, wheels=[], plates=[])
    # هيكل وأرضية
    fr = [((0, s * 1.75, .95), (9.4, .28, .3)) for s in (-1, 1)] + [((x, 0, .95), (.26, 3.6, .24)) for x in np.linspace(-4.4, 4.4, 6)]
    fr += [((x, s * 1.75, 2.15), (.2, .2, 2.3)) for x in np.linspace(-4.4, 4.4, 6) for s in (-1, 1)]
    fr += [((0, s * 1.75, 3.3), (9.4, .24, .24)) for s in (-1, 1)] + [((0, 0, 4.95), (9.6, .3, .3))]
    fr += [((x, s * .9, 4.13), (.18, 2.45, .18), (s * -.74, 0, 0)) for x in np.linspace(-4.4, 4.4, 6) for s in (-1, 1)]
    obj(boxes(fr, .04), wood(), parent=R)
    # عجلات
    wm = boxes([((0, 0, 0), (1.3, .12, .16), (0, a, 0)) for a in (0, math.pi / 3, 2 * math.pi / 3)], .02, "spokes")
    rim, hub = torus(.68, .13, 28, 8, "rim"), lathe([(.2, -.2), (.2, .2)], 12, "hub")
    for x in np.linspace(-3.5, 3.5, 4):
        for s in (-1, 1):
            w = empty("w", R, (x, s * 2.08, .8))
            obj(wm, wood(), parent=w); obj(rim, iron(), (0, 0, 0), (math.pi / 2, 0, 0), (1, 1, 1.4), w); obj(hub, iron(), (0, 0, 0), (math.pi / 2, 0, 0), 1, w)
            d["wheels"].append(w)
    # صفائح: الجانبان والسقف
    def pl(w, h):
        riv = [((sx * (w / 2 - .09), 0, sz * (h / 2 - .09)), (.07, .12, .07)) for sx in (-1, 0, 1) for sz in (-1, 1)]
        return boxes([((0, 0, 0), (w - .03, .07, h - .03))] + riv, .018, "pl%.1f" % h)
    sm, rm = pl(.96, .84), pl(.96, .92)
    for i in range(10):
        x = -4.32 + i * .96
        for s in (-1, 1):
            for k in range(3):
                p = (x, s * 1.95, 1.25 + k * .84)
                d["plates"].append((obj(sm, plate(), p, (r.uniform(-.03, .03), r.uniform(-.03, .03), 0), parent=R), Vector(p), "side", s, i, k))
                y = 2.02 - k * .72
                p = (x, s * (y - .24), 3.47 + k * .68)
                d["plates"].append((obj(rm, plate(), p, (s * .815, r.uniform(-.03, .03), 0), parent=R), Vector(p), "roof", s, i, k))
    # واجهة أمامية فيها كوّتان مضيئتان
    fp = [((4.75, y, z), (.1, .9, .5)) for y in (-1.45, 1.45) for z in (1.3, 1.85, 2.4, 2.95)]
    fp += [((4.75, y, 3.45), (.1, .82, .5)) for y in (-1.3, -.45, .45, 1.3)] + [((4.75, y, 4.35), (.1, .8, .42)) for y in (-.42, .42)] + [((4.75, 0, 4.75), (.1, .7, .3))]
    fp += [((4.75, y, 3.92), (.1, .34, .42)) for y in (-1.18, 0, 1.18)]
    d["front"] = obj(boxes(fp, .03), plate(), parent=R)
    if eyes:
        d["eyes"] = [obj(boxes([((0, 0, 0), (.05, .5, .26), (s * -.28, 0, 0))], .02, "eye"), glow("eye", (1, .17, .015), 3.2), (4.72, s * .58, 3.92), parent=R) for s in (-1, 1)]
    # الجذع والرأس
    B = d["beam"] = empty("beam", R, (0, 0, 2.05))
    obj(lathe([(.36, -4.4), (.40, 0), (.38, 5.0)], 18, "log", .03, 2), wood(), (0, 0, 0), (0, math.pi / 2, 0), parent=B)
    for x in (-3.4, -1.2, 1.2, 3.4):
        obj(torus(.42, .07, 20, 8, "band"), iron(), (x, 0, 0), (0, math.pi / 2, 0), parent=B)
    d["head"] = obj(HEAD(), iron(), (4.9, 0, 0), (0, math.pi / 2, 0), parent=B)
    for x in (-2.6, 2.6):
        for s in (-1, 1):
            c = chain(9, .07, R); set_chain(c, (x, s * .75, 4.0), (x, s * .3, 2.2))
    if men:
        for i, x in enumerate(np.linspace(-3.7, 3.4, 6)):
            for s in (-1, 1):
                d.setdefault("men", []).append(man((x, s * 1.0, 1.05), 0, (.30, .23, .15), (.50, .51, .54), 1.62, .22, R, i))
    return d


def HEAD():
    return K._M("ramhead", lambda: lathe([(.44, -.5), (.46, 0), (.60, .05), (.60, .22), (.47, .27), (.47, .5), (.66, .55), (.80, .8), (.92, 1.15), (.94, 1.5), (.84, 1.85), (.62, 2.1), (.32, 2.24), (.05, 2.28)], 32, "ramhead"))


def roll(d, x, swing=0.0):
    d["root"].location.x = x
    for w in d["wheels"]:
        w.rotation_euler.y = x / .8
    d["beam"].location.x = swing
    d["beam"].location.z = 2.05 + .06 * swing * swing


def dusk(power=1.0, sun=4.0, sunrot=(math.radians(74), 0, math.radians(115)), dens=.011):
    sky((.035, .055, .14), (.62, .25, .10), power=power * .55)
    fog((.36, .165, .085), dens)
    light("SUN", (0, 0, 50), sun * 1.25, (1, .56, .26), .02, sunrot)
    pebbles(((-26, 7), (-14, 14)), avoid=lambda x, y: abs(y) < 2.7)


def dust(n, spawn, start=0, **k):
    return Swarm(n, "smoke", spawn, color=(.62, .46, .30), **{**dict(life=2.0, size=.8, rise=.5, spread=.5, start=start), **k})


def city(center=(0, 0, 0), n=70, seed=3, spread=(16, 24), zone=None):
    r = random.Random(seed)
    it, dm = [], []
    for _ in range(n):
        x, y = center[0] + r.uniform(0, spread[0]), center[1] + r.uniform(-1, 1) * spread[1]
        if zone and not zone(x, y):
            continue
        w, dd, h = r.uniform(1.8, 3.6), r.uniform(1.8, 3.6), r.uniform(1.6, 4.4)
        it.append(((x, y, center[2] + h / 2), (w, dd, h)))
        it.append(((x, y, center[2] + h + .1), (w + .12, dd + .12, .22)))
        for k in range(r.randint(1, 3)):
            it.append(((x - w / 2, y + r.uniform(-.3, .3) * dd, center[2] + h * r.uniform(.4, .8)), (.08, .3, .45)))
        if r.random() < .14:
            dm.append((x, y, center[2] + h, w * .36))
    obj(boxes(it, .04, "city"), mat("plaster", (.70, .57, .42), (.50, .39, .28), .95, 0, 1.2, .25))
    for x, y, z, q in dm:
        obj(K._M("dome", lambda: ball(1, 20, "dome")), mat("plaster"), (x, y, z), scale=q)


def crowd(n, area, facing, seed=1, robes=((.55, .45, .32), (.42, .33, .24), (.62, .55, .44), (.30, .30, .28)), z=0, lean=0.0):
    r = random.Random(seed)
    return [man((r.uniform(*area[0]), r.uniform(*area[1]), z), facing + r.uniform(-.2, .2), r.choice(robes), r.choice(((.8, .74, .62), (.62, .55, .45), (.75, .72, .68))), r.uniform(1.62, 1.85), lean, None, r.random() * 6) for _ in range(n)]


def torch(loc, power=60, h=2.0, seed=0, parent=None):
    if h:
        obj(lathe([(.05, 0), (.06, h)], 8, "pole%.1f" % h), wood(), loc, parent=parent)
    top = Vector(loc) + Vector((0, 0, h))
    f = Swarm(9, "flame", lambda r: (r.uniform(-.05, .05), r.uniform(-.05, .05), 0), .5, .38, .7, .08, seed)
    l = light("POINT", top + Vector((0, 0, .5)), power, (1, .5, .18), .15)
    def up(t):
        f.update(t, 1, top); l.data.energy = power * (1 + .22 * wob(t, seed, 9))
    return up


@shot
def g01a(D):
    dusk(sun=6, sunrot=(math.radians(72), 0, math.radians(-38)), dens=.02)      # الشمس من الجانب: الوجه حديد داكن تلمع حوافه وعيناه
    ground(sand())
    d = build_ram()
    bpy.data.materials['eye'].node_tree.nodes['E'].inputs[1].default_value = 1.25
    r = random.Random(8)
    obj(boxes([((r.uniform(-20, 14), r.choice((-1, 1)) * r.uniform(2.8, 12), .05), (r.uniform(.15, .6),) * 3, (r.random(), r.random(), r.random())) for _ in range(90)], .05), stone())
    du = [dust(7, lambda q, x=x, s=s: (x + q.uniform(-.3, .3), s * 2.2, .15), seed=i, size=.75, wind=(-1, 0, 0)) for i, (x, s) in enumerate((x, s) for x in (3.5, 1.2, -1.2) for s in (-1, 1))]
    eye = light("POINT", (0, 0, 0), 90, (1, .35, .08), .3)
    light("AREA", (11, 6, 5), 150, (.55, .66, 1), 3, target=(2, 0, 2))
    def up(t, u):
        x = -9.5 + 7.2 * (u ** 1.15)
        roll(d, x, .35 * math.sin(t * 2.2) + .7 * smooth(u, .8, 1))
        for i, q in enumerate(du):
            q.update(t, 1, (x, 0, 0))
        eye.location = (x + 5.6, 0, 3.9); eye.data.energy = 90 * (1 + .3 * wob(t, 1, 6))
        look((8.6 - .5 * u, -1.5 + .8 * u, .75), (x + 4.5, 0, 2.75 - .1 * u), 27, .02, shake=.018 + .025 * u, t=t)
    return up


@shot
def g01b(D):
    sky((.02, .03, .07), (.12, .08, .08), power=.6); fog((.075, .05, .05), .014)
    light("SUN", (0, 0, 20), 1.1, (.55, .66, 1), .03, (math.radians(50), 0, math.radians(-50)))
    pebbles(((-14, 14), (-14, 8)), avoid=lambda x, y: abs(y) < 2.7)
    ground(sand())
    d = build_ram(men=True)
    ins = [light("POINT", (x, 0, 3.6), 150, (1, .55, .22), .25) for x in (-3, 0, 3)]
    light("AREA", (3, -14, 7), 220, (.6, .7, 1), 6, target=(0, 0, 2))
    tr = [obj(torus(1.2, .03, 40, 6, "scan"), glow("scan", (1, .42, .08), 3), rot=(0, math.pi / 2, 0), scale=(2.3, 1.9, 1))]
    def up(t, u):
        x = t * .55
        roll(d, x, .55 * math.sin(t * 2.4))
        front = lerp(5.2, -5.2, smooth(u, .10, .55))
        for o, p, kind, s, i, k in d["plates"]:
            if s < 0:
                a = clamp((p.x - front) / 1.2)
                o.location = p + Vector((0, -1.8 * a * a, 3.5 * a * a)); o.scale = (max(.001, 1 - a),) * 3; o.hide_render = a >= 1
        tr[0].location = (x + front, 0, 2.7); tr[0].hide_render = not .10 < u < .56
        for j, m in enumerate(d["men"]):
            m.rotation_euler.y = .20 + .14 * math.sin(t * 2.4 + j * .1); m.location.z = 1.07 + .04 * abs(math.sin(t * 4.8 + j))
        for i, l in enumerate(ins):
            l.location.x = x - 3 + 3 * i; l.data.energy = 420 * smooth(u, .05, .4) * (1 + .12 * wob(t, i, 8))
        a = lerp(-.55, -.18, smooth(u))
        rr = lerp(23.5, 17.5, smooth(u))
        look((x + rr * math.sin(-a) * 1.0, -rr * math.cos(a), lerp(5.2, 4.2, u)), (x + .3, 0, 2.3), 30, t=t)
    return up


@shot
def g01c(D):
    sky((.05, .055, .075), (.20, .15, .12), power=.8); fog((.12, .09, .07), .012)
    light("SUN", (0, 0, 20), 1.6, (1, .8, .6), .05, (math.radians(50), 0, math.radians(35)))
    light("AREA", (7, -9, 8), 900, (1, .78, .55), 4, target=(0, 0, 2)); light("AREA", (-8, 7, 5), 600, (.45, .6, 1), 4, target=(0, 0, 2))
    obj(lathe([(7.2, -.3), (7.2, .10)], 64, "disc"), mat("disc", (.13, .10, .08), (.105, .08, .062), .7, 0, 2, .1, rand=0))
    obj(torus(7.2, .045, 90, 6, "rimlight"), glow("rimg", (1, .42, .09), 2.2), (0, 0, .10))
    ground(mat("dark", (.05, .042, .038), (.03, .026, .024), .9))
    d = build_ram()
    r = random.Random(3)
    off = {id(o): (Vector((r.uniform(-4, 4), s * r.uniform(5, 9), r.uniform(3, 9))), r.uniform(-4, 4)) for o, p, kd, s, i, k in d["plates"]}
    rot0 = {id(o): o.rotation_euler.copy() for o, *_ in d["plates"]}
    order = {id(o): (i * .7 + k * 1.1 + (2 if kd == "roof" else 0)) / 11 for o, p, kd, s, i, k in d["plates"]}
    w0 = [w.location.copy() for w in d["wheels"]]
    POINTS["labels"] = {}
    def up(t, u):
        for o, p, *_ in d["plates"]:
            a = pop(u, .06 + .42 * order[id(o)], .06 + .42 * order[id(o)] + .16)
            v, w = off[id(o)]
            o.location = p + v * (1 - a); q = rot0[id(o)]; o.rotation_euler = (q.x + w * (1 - a), q.y + w * .7 * (1 - a), 0); o.hide_render = a < .02
        for i, w in enumerate(d["wheels"]):
            a = pop(u, .60 + .02 * i, .72 + .02 * i)
            w.location = w0[i] + Vector((0, (1 if w0[i].y > 0 else -1) * 3.2 * (1 - a), 0)); w.rotation_euler.y = -6 * (1 - a) + max(0, u - .8) * 9
        d["beam"].location.x = lerp(-1.2, .5, smooth(u, 0, .22)) + .25 * math.sin(t * 2)
        a = lerp(-1.15, -.30, smooth(u, 0, 1))
        rr = lerp(21, 16.5, smooth(u))
        look((rr * math.cos(a), rr * math.sin(a), lerp(8.5, 5.2, u)), (.4, 0, 2.3), 29)
        for n, p in dict(head=d["head"].matrix_world @ Vector((0, 0, 1.6)), plate=(1.6, -2.0, 3.5), wheel=(1.2, -2.3, .8)).items():
            POINTS["labels"].setdefault(n, []).append(screen(p))
    return up


def debris(at, start, n=26, seed=0, size=.26, sp=5):
    return Swarm(n, "chunk", lambda r: (at[0], at[1] + r.uniform(-1, 1), at[2] + r.uniform(-.8, .8)), 2.2, size, 0, 0, seed, gravity=9.8, start=start, once=True,
                 vel=lambda r: (-r.uniform(1, sp), r.uniform(-2.6, 2.6), r.uniform(.5, sp)))


@shot
def g01d(D):
    dusk(sun=5, sunrot=(math.radians(68), 0, math.radians(-32)), dens=.012)
    ground(sand())
    d = build_ram()
    wx = 8.6
    _, items = stone_wall(26, 8.8, 1.7, seed=5)
    wall = bpy.data.objects["wall"]; wall.location.x = wx
    # رقعة النطح: أحجار مستقلة تندفع إلى الداخل مع كل ضربة
    bpy.data.objects.remove(wall)
    hit = [it for it in items if abs(it[0][1]) < 2.0 and .8 < it[0][2] < 4.4 and it[1][0] > 1.2 and it[1][1] < 2]
    rest = [it for it in items if it not in hit]
    obj(boxes(rest, .05, "wall"), stone(), (wx, 0, 0))
    ob = [(obj(boxes([((0, 0, 0), it[1])], .05, "b"), stone(), (wx, it[0][1], it[0][2])), Vector((wx, it[0][1], it[0][2])), random.Random(i).uniform(.5, 1.3)) for i, it in enumerate(hit)]
    x0 = .35
    T = [D * k for k in (.30, .56, .84)]
    reach = wx - .85 - (4.9 + 2.28) - x0
    deb = [debris((wx - .9, 0, 2.4), a, 22 + 8 * i, i, .22 + .05 * i, 4 + i) for i, a in enumerate(T)]
    du = [dust(16, lambda q: (wx - 1.1, q.uniform(-1.3, 1.3), 2.2 + q.uniform(-1, 1)), a, once=True, size=1.3, seed=30 + i, life=1.8, spread=1.6, wind=(-1.2, 0, .4)) for i, a in enumerate(T)]
    light("AREA", (2, -9, 6), 500, (1, .8, .6), 5, target=(7, 0, 2.5))
    def swing(t):
        for a, b in zip([-.55 * T[0], *T], T):
            if t <= b:
                k = clamp((t - a) / (b - a))
                return reach - 1.9 * math.sin(math.pi * k) ** .8 if k < .5 else reach - 1.9 * (1 - ((k - .5) * 2) ** 2.6)
        return reach - 1.5 * smooth((t - T[-1]) / 1.0)
    def up(t, u):
        roll(d, x0, swing(t))
        n = sum(t >= a for a in T)
        since = min([t - a for a in T if t >= a], default=9)
        for o, p, q in ob:
            c = max(0, 1 - math.hypot(p.y, p.z - 2.3) / 2.4)
            push = sum(.30 * smooth((t - a) / .09) for a in T) * c * q
            o.location = p + Vector((push, 0, -.12 * push * q)); o.rotation_euler = (push * .5 * (q - .9), push * .35 * (q - .8), push * .4 * (q - 1))
        for x in deb + du:
            x.update(t)
        look((lerp(3.6, 4.7, u), lerp(-9.6, -7.6, u), lerp(1.9, 2.3, u)), (6.75, 0, 2.6), 27, .015, shake=.02 + .22 * math.exp(-since * 7), t=t)
    return up


def acre(night=False, plaza=(2.3, 12)):
    """شبه جزيرة مسوّرة، بحرها حولها ومعسكر الحصار أمامها. السور على x=0 والمدينة في +x."""
    def h(x, y):
        c = 1.0 if x < 6 else max(0, 1 - max(0, math.hypot((x - 6) / 30, y / 24) - .82) * 7)
        return -2.6 * (1 - c) if x >= 6 else -2.6 * clamp((abs(y) - 60) / 14)
    ground(sand(), 420, 190, .10, height=h)
    obj(boxes([((0, 0, -1.2), (900, 900, .1))], 0), mat("sea", (.02, .13, .19), (.012, .07, .12), .12, 0, .35, .5))
    stone_wall(43, 6.6, 1.8, seed=2, gate=(0, 4.2, 4.8))
    for y in (-21, -7, 7, 21):
        tower((0, y, 0), 2.3, 8.4, int(y + 50))
    n = 30
    for i in range(n):
        a = lerp(-1.45, 1.45, (i + .5) / n)
        x, y = 5 + 27 * math.cos(a), 21 * math.sin(a)
        o, _ = stone_wall(3.6, 4.6, 1.2, seed=i, name="sw")
        o.location, o.rotation_euler = (x, y, -.4), (0, 0, math.atan2(math.sin(a) * 27, math.cos(a) * 21) + math.pi)
    city((4, 0, 0), 150, 9, (25, 17), lambda x, y: math.hypot((x - 5) / 24, y / 18) < 1 and not (abs(y) < plaza[0] and x < plaza[1]))


def camp(n=60, seed=5, area=((-46, -20), (-34, 34)), fires=8):
    r = random.Random(seed)
    tent = lathe([(1.5, 0), (1.35, .9), (.12, 2.6), (.03, 2.9)], 10, "tent", .03, 1, shade=False)
    for i in range(n):
        obj(tent, mat("tent%d" % (i % 3), ((.62, .53, .42), (.42, .32, .26), (.52, .40, .30))[i % 3], None, .95, 0, 4, .2),
            (r.uniform(*area[0]), r.uniform(*area[1]), 0), (0, 0, r.random() * 6), r.uniform(.8, 1.35))
    return [torch((r.uniform(*area[0]), r.uniform(*area[1]), .1), 160, 0, i) for i in range(fires)]


@shot
def g01e(D):
    dusk(sun=4, sunrot=(math.radians(66), 0, math.radians(-55)), dens=.0022)
    acre()
    f = camp(110, area=((-52, -19), (-46, 46)), fires=10)
    d = build_ram(); d["root"].location.x = -15
    def up(t, u):
        roll(d, -15 + t * .5)
        for x in f:
            x(t)
        a = lerp(3.65, 3.25, smooth(u))
        rr = lerp(86, 62, smooth(u))
        look((2 + rr * math.cos(a), rr * math.sin(a), lerp(50, 30, smooth(u))), (0, 0, 1), 34)
    return up


@shot
def g01f(D):
    dusk(sun=4.5, sunrot=(math.radians(64), 0, math.radians(-40)), dens=.010)
    ground(sand())
    stone_wall(46, 8.8, 1.8, seed=2)
    for y in (-12, 12):
        tower((0, y, 0), 2.6, 10.5, int(y + 30))
    city((4, 0, 0), 50, 4, (22, 22))
    d = build_ram()
    dash = [obj(boxes([((0, 0, 0), (.62, .34, .05))], .02, "dash"), glow("dash", (1, .20, .03), 3), (-1.6 - i * 1.05, 0, .12)) for i in range(16)]
    ring = obj(torus(1.7, .10, 40, 6, "target"), glow("dash", (1, .20, .03), 3), (-1.0, 0, 2.4), (0, math.pi / 2, 0))
    du = [dust(8, lambda q, s=s: (-3.5 + q.uniform(-1, 4), s * 2.2, .15), seed=i, wind=(-1, 0, 0)) for i, s in enumerate((-1, 1, -1, 1))]
    def up(t, u):
        x = lerp(-24.5, -8.75, smooth(u, -.12, 1.0))
        roll(d, x, .2 * math.sin(t * 2.2))
        for i, o in enumerate(dash):
            o.hide_render = o.location.x < x + 7.4
            o.scale.z = 1 + wob(t, i, 3)
        k = 1 + .12 * math.sin(t * 7); ring.scale = (k, k, 1)
        for q in du:
            q.update(t, 1, (x, 0, 0))
        look((lerp(-37, -21.5, smooth(u)), lerp(-9, -8.5, u), lerp(14, 11, u)), (lerp(-9, -5, u), 0, 2.2), 32, shake=.02, t=t)
    return up


@shot
def g01g(D):
    dusk(sun=5, sunrot=(math.radians(76), 0, math.radians(-88)), dens=.012)
    ground(sand())
    stone_wall(40, 8.8, 2.4, seed=2, skip=((-1.3, 1.3),))
    d = build_ram()
    men = [man((.75, y, 8.85), math.pi + e, robe, wrap, h, 0, None, i) for i, (y, e, robe, wrap, h) in enumerate(
        ((-1.20, -.12, (.40, .26, .16), (.80, .74, .62), 1.8), (1.22, .12, (.24, .29, .27), (.82, .78, .70), 1.84), (3.0, .06, (.5, .4, .3), (.7, .66, .6), 1.75), (-3.0, -.04, (.45, .38, .3), (.75, .7, .6), 1.82)))]
    light("AREA", (7, -3, 13), 180, (.5, .62, 1), 4, target=(1, 0, 9.5))
    f = camp(50, area=((-62, -34), (-26, 26)), fires=6)
    du = [dust(8, lambda q, s=s: (q.uniform(-4, 4), s * 2.2, .15), seed=i, size=1) for i, s in enumerate((-1, 1))]
    def up(t, u):
        x = lerp(-17.0, -10.0, u)
        roll(d, x, .25 * math.sin(t * 2.2))
        for q in du:
            q.update(t, 1, (x, 0, 0))
        for q in f:
            q(t)
        for i, m in enumerate(men):
            m.rotation_euler.y = .02 * wob(t, i, .8)
        look((lerp(5.6, 4.2, smooth(u)), .15, lerp(12.9, 12.5, u)), (-6.2, 0, 5.2), 27, t=t)
    return up


@shot
def g01h(D):
    sky((.03, .045, .10), (.16, .13, .17), power=.9, stars=.8); fog((.10, .08, .10), .012)
    light("SUN", (0, 0, 20), .9, (.55, .68, 1), .03, (math.radians(48), 0, math.radians(-60)))
    ground(sand())
    stone_wall(34, 9.35, 2.0, seed=7, gate=(0, 5.0, 6.2))
    for y in (-6.2, 6.2):
        tower((-.4, y, 0), 2.4, 11, int(y + 20))
    hinges = []
    for s in (-1, 1):
        g = empty("hinge", None, (.2, s * 2.55, 0)); hinges.append(g)
        pk = [((0, -s * (.2 + i * .36), 3.0 - .0 * i), (.22, .34, 6.0)) for i in range(7)]
        obj(boxes(pk, .03), wood(), parent=g)
        obj(boxes([((-.14, -s * 1.27, z), (.08, 2.5, .3)) for z in (.8, 2.6, 4.4)] + [((-.2, -s * (.3 + i * .48), z), (.1, .12, .12)) for i in range(5) for z in (.8, 2.6, 4.4)], .02), iron(), parent=g)
    city((14, 0, 0), 30, 6, (16, 18), lambda x, y: abs(y) > 3)
    inner = light("AREA", (13, 0, 5), 0, (1, .55, .2), 6, target=(-6, 0, 1)); inner2 = light("POINT", (5, 0, 4), 0, (1, .5, .18), 1)
    rays = [shaft((4, y, z), (-13, y * 3.2, z * .4), .3, 1.7, (1, .55, .2), 2.2, .16, "ray") for y, z in ((-1.5, 4.4), (0, 5), (1.5, 4.0))]
    tor = [torch((-1.6, y, 3.6), 260, 1.6, i) for i, y in enumerate((-3.5, 3.5))]
    men = [man((7 + .9 * (i // 5), -1.8 + .9 * (i % 5), 0), math.pi, (.10, .07, .05), (.16, .12, .09), 1.8, .05, None, i) for i in range(10)]
    fl = [torch((7.4 + i * .5, -1.6 + i * 1.6, 1.2), 120, 1.3, 10 + i) for i in range(3)]
    du = dust(26, lambda q: (-1.2, q.uniform(-2.6, 2.6), .1), .28 * D, once=False, size=.45, seed=2, wind=(-2, 0, 0))
    sparks = Swarm(26, "spark", lambda r: (4, r.uniform(-2, 2), r.uniform(1, 4)), 1.8, .035, 0, 0, 5, vel=lambda r: (-r.uniform(2, 5), r.uniform(-.6, .6), r.uniform(-.2, 1.2)))
    def up(t, u):
        a = pop(u, .30, .74)
        for g, s in zip(hinges, (-1, 1)):
            g.rotation_euler.z = s * 1.75 * a * -1
        k = smooth(u, .30, .66)
        inner.data.energy, inner2.data.energy = 4200 * k, 700 * k
        for i, r in enumerate(rays):
            r.scale = (max(.01, k),) * 3; r.hide_render = k < .02
        for q in tor + fl:
            q(t)
        for i, m in enumerate(men):
            m.location.x = 7 + .9 * (i // 5) - 3.6 * smooth(u, .55, 1.1); m.location.z = .07 * abs(math.sin(t * 7 + i))
        du.update(t, k); sparks.update(t, k)
        look((lerp(-19, -13.2, smooth(u)), lerp(-1.2, 0, u), lerp(1.7, 2.1, u)), (0, 0, 4.0), 29, shake=.05 * smooth(u, .28, .4) * (1 - smooth(u, .6, .9)), t=t)
    return up


def burning(d, power=1.0, n=170, seed=0):
    """نار على سقف الآلة وجوانبها (الآلة خالية)، ودخان وشرر وضوء راقص."""
    def src(r):
        s = r.choice((-1, 1)); k = r.random()
        return (r.uniform(-4.4, 4.7), s * lerp(2.0, .1, k), lerp(3.2, 4.9, k)) if r.random() < .72 else (r.uniform(-4.4, 4.7), s * 2.1, r.uniform(1, 3.2))
    fl = Swarm(n, "flame", src, .95, 1.15, 1.9, .3, seed)
    sm = Swarm(34, "smoke", lambda r: (r.uniform(-4, 4), r.uniform(-1.5, 1.5), 6.2), 3.4, 1.5, 3.4, .7, seed + 1, color=(.075, .06, .055), wind=(-.9, 0, 0))
    sp = Swarm(70, "spark", lambda r: (r.uniform(-4, 4.5), r.uniform(-1.8, 1.8), r.uniform(3, 5)), 1.9, .045, 4.2, 1.2, seed + 2)
    ls = [light("POINT", (0, 0, 0), 1, (1, .42, .10), 1.0) for _ in range(3)]
    def up(t, k=1.0, at=(0, 0, 0)):
        fl.update(t, k, at); sm.update(t, min(1, k * 1.2), at); sp.update(t, k, at)
        for i, l in enumerate(ls):
            l.location = Vector(at) + Vector((-3 + 3 * i, -2.8 + 2.8 * (i % 2) * 2, 5.0)); l.data.energy = 1100 * power * k * (1 + .28 * wob(t, i, 8))
    return up


@shot
def g01i(D):
    sky((.03, .035, .07), (.20, .10, .07), power=.8, stars=.5); fog((.20, .09, .05), .010)
    light("SUN", (0, 0, 20), .5, (.55, .65, 1), .03, (math.radians(48), 0, math.radians(-60)))
    ground(sand())
    stone_wall(44, 8.8, 2.0, seed=7)
    bpy.data.objects["wall"].location.x = 9.6
    d = build_ram()
    fire = burning(d, 1.15, 210)
    pots = []
    clay = mat("clay", (.55, .27, .14), (.35, .16, .08), .8)
    for i in range(7):
        r = random.Random(i + 3)
        o = obj(K._M("pot", lambda: lathe([(.1, -.3), (.27, -.12), (.3, .08), (.16, .28), (.13, .4)], 14, "pot")), clay, scale=1.15)
        pots.append((o, Vector((9.0, r.uniform(-5, 5), 10)), Vector((r.uniform(-3.5, 4), r.uniform(-1.2, 1.2), 4.6)), .12 * i + r.uniform(0, .15), Swarm(5, "flame", lambda q: (0, 0, .3), .35, .4, .5, .1, 60 + i)))
    def up(t, u):
        for o, a, b, s, f in pots:
            k = clamp((t - s) / .75)
            p = a.lerp(b, k) + Vector((0, 0, 7 * k * (1 - k)))
            o.location = p; o.rotation_euler = (t * 7, t * 5, 0); o.hide_render = k >= 1 or k <= 0
            f.update(t, 0 if o.hide_render else 1, p)
        fire(t, smooth(t, .55, 2.0))
        c = smooth(u, .30, 1)
        look((lerp(9.5, 5.5, c) - 1, lerp(-15.5, -20.5, c), lerp(1.5, 2.2, c)), (.6, 0, lerp(3.4, 8.2, c)), 27, .0, shake=.03, t=t)
    return up


@shot
def g01j(D):
    sky((.03, .035, .07), (.22, .10, .06), power=.8); fog((.22, .10, .05), .014)
    light("SUN", (0, 0, 20), .6, (.55, .65, 1), .03, (math.radians(48), 0, math.radians(-60)))
    ground(sand())
    d = build_ram()
    fire = burning(d, .8, 90, 5)
    light("AREA", (9, -6, 6), 700, (1, .7, .45), 3, target=(4.7, -1, 3.2))
    hk = tube([(0, 0, 1.5), (0, 0, .55), (.10, 0, .2), (.42, 0, -.02), (.78, 0, .12), (.92, 0, .48), (.86, 0, .78)], [.12, .12, .13, .14, .12, .08, .02], 10, "hook")
    H = []
    for i, (y, z) in enumerate(((-1.55, 3.25), (0.05, 4.65), (1.55, 3.25))):
        g = empty("hk"); obj(hk, iron(), parent=g, rot=(0, 0, math.pi))
        obj(torus(.2, .07, 18, 8, "eyelet"), iron(), (0, 0, 1.65), (math.pi / 2, 0, 0), parent=g)
        H.append((g, Vector((5.45, y, z - .25)), .10 + .17 * i, chain(26, .13)))
    sp = [Swarm(20, "spark", lambda r, p=p: tuple(p), .7, .04, 2, 2.2, 70 + i, start=(a + .22) * D, once=True, gravity=6) for i, (_, p, a, _) in enumerate(H)]
    def up(t, u):
        fire(t, 1)
        last = 9
        for (g, p, a, c), s in zip(H, sp):
            k = clamp((u - a) / .22)
            hit = k >= 1
            g.location = p + Vector((2.2 * (1 - k), 0, 6.5 * (1 - k * k)))
            g.rotation_euler = (0, .9 * (1 - k) + (.10 * math.exp(-(u - a - .22) * 14) * math.sin(t * 40) if hit else 0), 0)
            set_chain(c, g.location + Vector((0, 0, 1.75)), (15, p.y * 1.6, 13), .5 * (1 - smooth(u, .7, .9)))
            s.update(t)
            if hit:
                last = min(last, (u - a - .22) * D)
        look((lerp(12.8, 11.2, u), lerp(-5.8, -3.8, u), lerp(2.6, 3.0, u)), (4.9, 0, 3.35), 33, shake=.015 + .10 * math.exp(-last * 8), t=t)
    return up


@shot
def g01k(D):
    sky((.03, .035, .07), (.20, .10, .08), power=.8, stars=.5); fog((.16, .08, .05), .010)
    light("SUN", (0, 0, 20), .8, (.55, .65, 1), .03, (math.radians(50), 0, math.radians(120)))
    ground(sand())
    w, _ = stone_wall(40, 9.9, 2.0, seed=7, gate=(0, 6.4, 7.8)); w.rotation_euler.z = math.pi
    for y in (-7.4, 7.4):
        tower((0, y, 0), 2.4, 11.5, int(y + 20))
    d = build_ram()
    fire = burning(d, 1.25, 150, 9)
    cs = [(chain(46, .13), s) for s in (-1, 1)]
    men = [man((0, 0, 0), 0, r, wr, 1.8, .34, None, i) for i, (r, wr) in enumerate([((.55, .45, .32), (.8, .74, .62)), ((.40, .33, .24), (.62, .55, .45)), ((.62, .55, .44), (.80, .77, .7)), ((.32, .32, .28), (.75, .7, .6))] * 3)]
    tor = [torch((3.5, y, 0), 200, 2.4, i) for i, y in enumerate((-5.5, 5.5))]
    light("AREA", (22, 0, 9), 500, (.6, .7, 1), 7, target=(6, 0, 2))
    def up(t, u):
        x = lerp(-11.5, 1.5, u ** .9)
        roll(d, x, 0)
        fire(t, 1, (x, 0, 0))
        fx = x + 13.5
        for c, s in cs:
            set_chain(c, (x + 4.9, s * 1.3, 2.0), (fx + 4.8, s * 1.15, 1.05), .22)
        for i, m in enumerate(men):
            s = -1 if i % 2 else 1
            m.location = (fx - .6 + (i // 2) * 1.0, s * 1.55, .05 * abs(math.sin(t * 5 + i))); m.rotation_euler.y = .34 + .07 * math.sin(t * 5 + i * .8)
        for q in tor:
            q(t)
        look((fx + lerp(9.5, 7.5, u), lerp(-3.5, -2.2, u), lerp(4.8, 3.7, u)), (x + 5.5, 0, 3.4), 27, .015, shake=.03, t=t)
    return up


@shot
def g01l(D):
    S = sky((.06, .09, .20), (.6, .30, .14), power=.8); fog((.35, .22, .15), .008)
    sun = light("SUN", (0, 0, 20), 3, (1, .7, .45), .03, (math.radians(60), 0, 0))
    ground(mat("yard", (.42, .34, .26), (.28, .22, .16), .95, 0, 1.6, .5))
    stone_wall(40, 8.8, 2.0, seed=7); bpy.data.objects["wall"].location.x = -9
    hot = mat("hot", (.20, .19, .19), (.09, .08, .08), .5, .8, 5, .5, emit=(1, .13, .015), power=2)
    G = empty("g", None, (0, 0, 1.0)); G.rotation_euler = (0, -.12, .5)
    obj(HEAD(), hot, (-1.3, 0, 0), (0, math.pi / 2, 0), 1.0, G)
    obj(lathe([(.36, -4), (.38, 0)], 18, "stub", .04), mat("char", (.06, .05, .045), (.02, .02, .02), .95, 0, 6, .8), (-1.4, 0, 0), (0, math.pi / 2, 0), 1, G)
    r = random.Random(2)
    obj(boxes([((r.uniform(-3.5, 2), r.uniform(-2.4, 2.4), .12 + r.random() * .25), (.96, .07, .9), (r.random() * 3, r.random() * .5, r.random() * 6)) for _ in range(22)], .02), plate())
    hl = light("POINT", (.4, 0, 2.2), 300, (1, .25, .05), .6)
    wa = Swarm(120, "drop", lambda q: (.2 + q.uniform(-.25, .25), q.uniform(-.25, .25), 5.6), .62, .075, 0, 0, 3, vel=lambda q: (q.uniform(-.5, .5), q.uniform(-.5, .5), -q.uniform(3.5, 5)), gravity=8)
    spl = Swarm(60, "drop", lambda q: (.2 + q.uniform(-.5, .5), q.uniform(-.5, .5), 2.0), .55, .04, 0, 0, 13, vel=lambda q: (q.uniform(-2.4, 2.4), q.uniform(-2.4, 2.4), q.uniform(1, 3)), gravity=9)
    st = Swarm(40, "smoke", lambda q: (.2 + q.uniform(-1, 1), q.uniform(-.8, .8), 1.8), 1.9, 1.0, 2.3, .8, 5, color=(.72, .68, .66))
    P = hot.node_tree.nodes["P"]
    def up(t, u):
        pour = 1 - smooth(u, .42, .52)
        wa.update(t, pour); spl.update(t, pour); st.update(t, 1 - .85 * smooth(u, .4, .95))
        k = 1 - .93 * smooth(u, .05, .95) ** .7
        P.inputs["Emission Strength"].default_value = 2.2 * k; hl.data.energy = 420 * k
        # أيام تتعاقب: ثلاث دورات شمس
        day = smooth(u, .45, 1.0) * 3.0
        a = day * TAU
        el = math.cos(a)
        sun.rotation_euler = (math.radians(62) * math.cos(a * .5) , 0, a * .5 + .8)
        sun.data.energy = 3.4 * max(0, el) + .25
        sun.data.color = (1, .72, .48) if el > 0 else (.5, .6, 1)
        S["bg"].inputs[1].default_value = .18 + .75 * max(0, el)
        look((lerp(6.8, 5.8, u), lerp(-6.4, -5.2, u), lerp(2.4, 2.9, u)), (.1, 0, 1.75), 31, t=t)
    return up


@shot
def g01m(D):
    sky((.02, .02, .03), (.05, .035, .03), power=.5); fog((.05, .03, .02), .01)
    ground(sand(), amp=.01)
    # خيمة: ألواح قماش مائلة
    cl = mat("cloth", (.42, .10, .07), (.24, .05, .04), .95, 0, 8, .3)
    n = 40
    v, f = [], []
    for k, (rr, z) in enumerate(((6.2, 0), (6.0, 3.0), (3.0, 5.4), (.3, 7.2))):
        for i in range(n):
            a = TAU * i / n; q = rr * (1 + .035 * math.sin(i * 2.5) * (k < 3))
            v.append((q * math.cos(a), q * math.sin(a), z))
    for k in range(3):
        for i in range(n):
            j = (i + 1) % n; f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    obj(mesh_from(v, f, "tentin", True), cl)
    obj(boxes([((0, 0, .03), (5.4, 3.7, .05))], .02), mat("rug", (.45, .09, .06), (.20, .04, .05), .95, 0, 14, .3))
    obj(boxes([((0, s * 1.7, .06), (5.3, .12, .03)) for s in (-1, 1)] + [((s * 2.5, 0, .06), (.12, 3.4, .03)) for s in (-1, 1)], .01), mat("gold", (.80, .55, .20), (.55, .34, .10), .35, .9, 6, .2))
    G = empty("g", None, (0, 0, 1.12))
    obj(HEAD(), iron(), (-1.0, 0, 0), (0, math.pi / 2, 0), 1.0, G)
    obj(boxes([((x, 0, .2), (.35, 2.2, .35)) for x in (-1.1, .8)], .04), wood())
    lamps = []
    for i, (x, y) in enumerate(((-3.0, 2.4), (3.0, 2.6), (-2.8, -2.6))):
        obj(lathe([(.35, 0), (.08, .12), (.06, 1.5), (.30, 1.62), (.32, 1.72)], 18, "stand"), mat("gold"), (x, y, 0))
        lamps.append(torch((x, y, 1.62), 130, 0, i))
    key = light("SPOT", (1.3, -2.0, 4.9), 900, (1, .80, .55), .3, target=(0, 0, 1), spot=62)
    light("AREA", (2.4, -3.6, 3.2), 130, (1, .74, .5), 1.6, target=(0, 0, 1.2))
    sh = shaft((1.2, -1.8, 6.6), (0, 0, .2), .25, 2.0, (1, .75, .45), .6, .045)
    mo = Swarm(60, "spark", lambda r: (r.uniform(-2.5, 2.5), r.uniform(-2.5, 1.5), r.uniform(.5, 4)), 5, .012, .12, .15, 4)
    def up(t, u):
        for l in lamps:
            l(t)
        mo.update(t)
        a = lerp(-1.25, -.30, smooth(u, -.1, 1.1))
        rr = lerp(5.7, 5.0, u)
        look((rr * math.cos(a), rr * math.sin(a), lerp(2.5, 1.9, u)), (.1, 0, 1.25), 29, focus=(.6, -.5, 1.2), fstop=1.6, t=t)
    return up


@shot
def g01n(D):
    sky((.05, .055, .075), (.20, .14, .10), power=.8); fog((.12, .09, .07), .012)
    light("AREA", (6, -9, 9), 1100, (1, .8, .56), 4, target=(0, 0, 3)); light("AREA", (-8, 6, 6), 700, (.45, .6, 1), 4, target=(0, 0, 3))
    ground(mat("dark", (.05, .042, .038), (.03, .026, .024), .9))
    obj(lathe([(5.4, -.3), (5.4, .10)], 64, "disc"), mat("disc", (.13, .10, .08), (.105, .08, .062), .7, 0, 2, .3))
    obj(torus(5.4, .045, 90, 6, "rimlight"), glow("rimg", (1, .42, .09), 2.2), (0, 0, .10))
    brass = mat("gold", (.80, .55, .20), (.55, .34, .10), .35, .9, 6, .2)
    obj(lathe([(1.2, 0), (1.1, .25), (.3, .5), (.2, 1.2), (.17, 6.6), (.32, 6.8), (.05, 7.1)], 24, "post"), brass)
    A = empty("arm", None, (0, 0, 6.5))
    obj(tube([(-3.2, 0, -.1), (-1.6, 0, .12), (0, 0, .2), (1.6, 0, .12), (3.2, 0, -.1)], [.09, .14, .2, .14, .09], 12, "arm"), brass, parent=A)
    pans = []
    for s in (-1, 1):
        g = empty("pan"); obj(lathe([(.05, 0), (.9, .05), (1.45, .3), (1.5, .36), (1.4, .33), (.05, .1)], 36, "pan"), brass, parent=g)
        pans.append((g, s, [chain(20, .055) for _ in range(3)]))
    r = random.Random(1)
    pil = [obj(HEAD(), iron(), (0, 0, 0), (0, math.pi / 2, .5), .62, pans[0][0])]
    pl = [obj(boxes([((0, 0, 0), (.8, .07, .7))], .02, "pp"), plate(), parent=pans[0][0]) for _ in range(9)]
    plp = [(Vector((r.uniform(-.65, .65), r.uniform(-.6, .6), .35 + i * .10)), (r.uniform(1.2, 1.9), r.uniform(-.3, .3), r.random() * 6)) for i in range(9)]
    sack = lathe([(.05, 0), (.34, .05), (.42, .3), (.36, .55), (.13, .68), (.17, .8)], 14, "sack", .06, 2)
    sk = [obj(sack, mat("sack", (.60, .46, .28), (.42, .31, .18), .95, 0, 9, .4), parent=pans[1][0]) for _ in range(10)]
    skp = [Vector((.78 * math.cos(i * 1.05) if i < 6 else .42 * math.cos(i * 1.6), .78 * math.sin(i * 1.05) if i < 6 else .42 * math.sin(i * 1.6), .30 if i < 6 else .92)) for i in range(10)]
    def up(t, u):
        # الحديد يهبط أولاً، ثم تتراكم الأكياس حتى تتساوى الكفتان
        fill = sum(smooth(u, .20 + .045 * i, .27 + .045 * i) for i in range(10)) / 10
        tilt = -.24 * smooth(u, .02, .16) * (1 - smooth(fill)) + .012 * math.sin(t * 2.1)
        A.rotation_euler.y = tilt
        for g, s, cs in pans:
            e = Vector((s * 3.2 * math.cos(tilt), 0, 6.4 - s * 3.2 * math.sin(tilt)))
            g.location = e + Vector((0, 0, -3.9))
            for i, c in enumerate(cs):
                b = TAU * i / 3 + .5
                set_chain(c, e, g.location + Vector((1.45 * math.cos(b), 1.45 * math.sin(b), .36)))
        a = smooth(u, 0, .12); pil[0].location = (-.55, 0, 1.15 + 6 * (1 - a))
        for i, (o, (p, q)) in enumerate(zip(pl, plp)):
            k = smooth(u, .01 * i, .10 + .01 * i); o.location = p + Vector((0, 0, 7 * (1 - k))); o.rotation_euler = q
        for i, (o, p) in enumerate(zip(sk, skp)):
            k = smooth(u, .20 + .045 * i, .27 + .045 * i); o.location = p + Vector((0, 0, 7 * (1 - k))); o.hide_render = k < .02
        a = lerp(-1.95, -1.35, smooth(u))
        look((15.5 * math.cos(a), 15.5 * math.sin(a), 4.6), (0, 0, 3.5), 29)
    return up


@shot
def g01o(D):
    sky((.08, .18, .42), (.85, .42, .18), power=.7); fog((.50, .30, .17), .0055)
    light("SUN", (0, 0, 50), 5.5, (1, .74, .46), .02, (math.radians(70), 0, math.radians(-62)))
    acre(plaza=(7.5, 19))
    light("AREA", (15, -7, 7), 420, (1, .78, .52), 3, target=(8, 0, 1.5))
    # منصة الغنيمة في الساحة خلف السور
    obj(boxes([((8.2, 0, .3), (4.4, 3.6, .6)), ((8.2, 0, .8), (3.6, 2.8, .5))], .06), stone())
    G = empty("g", None, (8.2, 0, 1.75)); G.rotation_euler = (0, -.10, 0)
    obj(HEAD(), iron(), (-1.0, 0, 0), (0, math.pi / 2, 0), 1.0, G)
    obj(lathe([(.36, -1.5), (.38, 0)], 18, "stub", .04), mat("char", (.06, .05, .045), (.02, .02, .02), .95, 0, 6, .8), (-1.1, 0, 0), (0, math.pi / 2, 0), 1, G)
    r = random.Random(6)
    obj(boxes([((8.2 + r.uniform(-2.4, 2.4), r.choice((-1, 1)) * r.uniform(1.9, 2.8), .3), (.96, .07, .9), (r.uniform(-.5, .5), r.uniform(-.4, .4), r.random() * 6)) for _ in range(16)], .02), plate())
    bd = [(obj(mesh_from([(-.5, .25, .18), (0, 0, 0), (0, .22, 0), (.5, .25, .18), (0, -.25, 0)], [(0, 1, 2), (3, 2, 1), (1, 4, 2)], "bird"), glow("bird", (.95, .93, .9), .9)), random.Random(i)) for i in range(14)]
    bp = [(q.uniform(-4, 4), q.uniform(-6, 6), q.uniform(6, 12), q.uniform(0, 6)) for _, q in bd]
    def up(t, u):
        for (o, _), (x, y, z, p) in zip(bd, bp):
            o.location = (x + 14 - t * 3.0, y + t * 1.1, z + t * .8); o.rotation_euler = (0, 0, 2.8); o.scale = (.9, .9, .4 + 1.3 * math.sin(t * 13 + p))
        c = smooth(u, .18, 1.05)
        look((lerp(14.6, 25, c), lerp(-4.4, -11, c), lerp(3.0, 17, c)), (lerp(8, 2, c), 0, lerp(1.8, 1.0, c)), lerp(29, 32, c), t=t)
    return up


# ═════════ الجذع ═════════
def palm(material=True): return mat("palm", (.40, .27, .16), (.19, .115, .065), .92, 0, 4, .7, (1, 1, .35), rand=.30)


def trunk_mesh(h=3.6, r=.27, seed=0, name=None, rows=24):
    """جذع نخل يابس: قلب أسطواني تكسوه قواعد السعف المقطوعة صفوفاً."""
    q = random.Random(seed)
    it = []
    for k in range(rows):
        z = (k + .5) * h / rows
        rr = r * (1.10 - .16 * z / h)
        m = 9
        for i in range(m):
            a = TAU * (i + .5 * (k % 2)) / m + q.uniform(-.08, .08)
            it.append(((rr * math.cos(a), rr * math.sin(a), z), (.11, rr * .66, h / rows * 1.25), (0, .34 + q.uniform(-.08, .08), a)))
    m = boxes(it, .018, name or "trunk%d" % seed)
    return m


def big_trunk(loc=(0, 0, 0), h=3.7, r=.30, seed=1, cracks=False):
    """الجذع البطل: شبكة مفصّلة، وشقوق مضيئة تتحكم بها قيمة واحدة."""
    G = empty("hero", None, loc)
    core = lathe([(r * 1.02, 0), (r * .95, h * .5), (r * .86, h), (r * .5, h + .03)], 32, "core", .02, 1)
    cm = mat("core", (.22, .13, .07), (.10, .055, .03), .95, 0, 6, .8)
    obj(core, cm, parent=G)
    o = obj(trunk_mesh(h, r, seed, "herotrunk", 26), palm(), parent=G)
    d = dict(root=G, body=o)
    if cracks:
        cr = []
        q = random.Random(3)
        gm = glow("crack", (1, .34, .06), 2)
        for j in range(6):
            a = -1.57 + (j - 2.5) * .42 + q.uniform(-.1, .1)
            z0, z1 = q.uniform(.5, 1.2), q.uniform(2.2, 3.3)
            n = 13
            pts = []
            for i in range(n):
                z = lerp(z0, z1, i / (n - 1)); aa = a + q.uniform(-.10, .10)
                R = r * (1.10 - .16 * z / h) + .075
                pts.append((R * math.cos(aa), R * math.sin(aa), z))
            c = obj(tube(pts, [.004 + .020 * math.sin(math.pi * i / (n - 1)) for i in range(n)], 5, "crack%d" % j), gm, parent=G)
            c["z0"] = z0; cr.append(c)
        d["cracks"] = cr
    return d


def set_cracks(d, k):
    """k من 0 إلى 1: الشقوق تنمو من أسفل إلى أعلى وتتوهج."""
    m = bpy.data.materials["crack"].node_tree.nodes["E"]
    m.inputs[1].default_value = .4 + 2.0 * k
    for i, c in enumerate(d["cracks"]):
        a = clamp(k * 1.5 - i * .08)
        c.hide_render = a < .02
        c.scale = (1, 1, max(.01, a)); c.location.z = c["z0"] * (1 - a)


def mosque(nx=4, ny=5, gap=3.3, roof=True, hero=None, seed=1, wall=True, h=3.6, shafts=0, open_roof=()):
    """مسجد بسيط: أرض رمل، وصفوف من جذوع النخل، وسقف جريد، وجدار لبن. hero موضع يُترك للجذع البطل."""
    d = dict(trunks=[], roof=[], beams=[])
    ground(mat("floor", (.50, .37, .24), (.38, .27, .17), 1, 0, 2.5, .5), amp=.03)
    ms = [trunk_mesh(h, .25, s, rows=20) for s in range(3)]
    q = random.Random(seed)
    for i in range(nx):
        for j in range(ny):
            p = ((i - (nx - 1) / 2) * gap, j * gap, 0)
            if hero and (i, j) == hero:
                continue
            g = empty("t", None, p)
            obj(ms[(i + j) % 3], palm(), rot=(0, 0, q.random() * 6), parent=g)
            obj(K._M("tcore", lambda: lathe([(.26, 0), (.21, h)], 16, "tcore")), mat("core", (.22, .13, .07), (.10, .055, .03), .95, 0, 6, .8), parent=g)
            d["trunks"].append((g, i, j))
    W, L = (nx - 1) * gap + 4.4, (ny - 1) * gap + 4.0
    if roof:
        for j in range(ny):
            d["beams"].append(obj(tube([(-W / 2, 0, 0), (0, 0, .03), (W / 2, 0, 0)], .13, 10, "bm%d" % j), wood(), (0, j * gap, h + .12)))
        n = int(L / .34)
        leaf = mat("frond", (.42, .33, .17), (.24, .18, .085), .95, 0, 5, .5, (6, 1, 1), rand=.35)
        for k in range(n):
            y = -2 + k * .34
            if any(a <= y <= b for a, b in open_roof):
                continue
            it = [((x, q.uniform(-.05, .05), q.uniform(-.03, .05)), (q.uniform(1.6, 2.4), q.uniform(.30, .39), .035), (q.uniform(-.1, .1), q.uniform(-.02, .02), q.uniform(-.06, .06))) for x in np.arange(-W / 2 - .3, W / 2 + .4, 1.15)]
            d["roof"].append((obj(boxes(it, .006, "fr"), leaf, (0, y, h + .30)), k / n))
    if wall:
        br = []
        for s, ln, ax in ((-1, L, "y"), (1, L, "y"), (0, W, "x")):
            for k in range(11):
                m = int(ln / .62)
                for i in range(m + 1):
                    c = (i + (.5 if k % 2 else 0)) * .62
                    z = (k + .5) * .33
                    br.append(((s * W / 2, -2 + c, z), (.4, .60, .31)) if ax == "y" else ((-W / 2 + c, L - 2, z), (.60, .4, .31)))
        obj(boxes(br, .035, "mud"), mat("mud", (.52, .38, .25), (.36, .25, .16), 1, 0, 4, .6))
    d.update(W=W, L=L, h=h)
    return d


def inside(sun=5.0, warm=(1, .72, .42), rot=(38, 0, 25), amb=.45, dens=.03):
    sky((.35, .45, .62), (.75, .62, .48), power=amb)
    fog((.12, .075, .042), dens * .8)
    light("AREA", (.8, 1.2, 3.3), 95, (1, .78, .52), 3.5, target=(-.6, 7, 1.0))
    return light("SUN", (0, 0, 20), sun, warm, .01, tuple(math.radians(a) for a in rot))


def motes(area, n=70, seed=2, size=.011, rise=.06):
    return Swarm(n, "spark", lambda r: tuple(r.uniform(*a) for a in area), 6, size, rise, .08, seed)


def ripple(center, n=6, color=(1, .72, .35), rmax=6, power=1.6, z=.05):
    """حلقات صوت على الأرض تتسع وتخبو. تعيد update(t, k)."""
    ma = glow("ripple", color, power, by_object=True)
    rs = [obj(K._M("ripring", lambda: torus(1, .014, 90, 6, "ripring")), ma, center) for _ in range(n)]
    def up(t, k=1.0, speed=.55):
        for i, o in enumerate(rs):
            a = (t * speed + i / n) % 1
            R = .4 + rmax * a
            o.scale = (R, R, 2.2 * (1 - a) + .3); o.location = (center[0], center[1], z + .05 * a)
            o.color = (*color, k * (1 - a) ** 1.4 * min(1, a * 8)); o.hide_render = k < .01
    return up


@shot
def g02a(D):
    inside(3.2, amb=.16, rot=(30, 0, 40), dens=.045)
    mosque(4, 5, hero=(1, 1))
    H = (-1.65, 3.3, 0)
    d = big_trunk(H, cracks=True)
    light("SPOT", (H[0] + .9, H[1] - 2.3, 3.4), 520, (1, .75, .45), .15, target=(H[0], H[1], 1.6), spot=34)
    shaft((H[0] + .4, H[1] - 1.0, 4.4), (H[0], H[1], 0), .22, .95, (1, .75, .42), 1.1, .16)
    rp = ripple((H[0], H[1], 0), 6, rmax=6)
    du = Swarm(30, "smoke", lambda r: (H[0] + r.uniform(-.5, .5), H[1] + r.uniform(-.5, .5), 3.6), 1.8, .16, -.9, .25, 3, color=(.62, .46, .30))
    mo = motes(((-4, 2), (0, 6), (.2, 3.4)), 80)
    L = light("POINT", (H[0], H[1] - .9, 1.5), 0, (1, .45, .12), .3)
    def up(t, u):
        k = smooth(t, .05, .5)
        puls = .55 + .45 * abs(math.sin(t * 2.6))
        set_cracks(d, .75 * k * puls); L.data.energy = 60 * k * puls
        d["root"].location = Vector(H) + Vector((wob(t, 1, 14), wob(t, 2, 13), 0)) * .018 * k
        d["root"].rotation_euler = (wob(t, 3, 12) * .010 * k, wob(t, 4, 11) * .010 * k, 0)
        rp(t, k); du.update(t, k); mo.update(t)
        look((lerp(.9, .35, smooth(u)), lerp(-2.9, .2, smooth(u)), lerp(1.25, 1.5, u)), (H[0], H[1], lerp(1.75, 1.95, u)), 26, .0, shake=.012 * k, t=t)
    return up


@shot
def g02b(D):
    inside(3.0, amb=.14, rot=(30, 0, 40), dens=.05)
    mosque(4, 5, hero=(1, 1))
    H = (-1.65, 3.3, 0)
    d = big_trunk(H, cracks=True)
    light("SPOT", (H[0] + 1.6, H[1] - 1.8, 3.4), 420, (1, .74, .45), .12, target=(H[0], H[1], 1.9), spot=40)
    light("AREA", (H[0] - 2, H[1] - .6, 2.4), 45, (.45, .6, 1), 1, target=(H[0], H[1], 2))
    tears = Swarm(16, "drop", lambda r: (H[0] + .36 * math.cos(-1.57 + r.uniform(-.9, .9)), H[1] - .37 + r.uniform(0, .05), r.uniform(1.9, 2.8)), 2.6, .014, 0, 0, 3, vel=lambda r: (0, 0, -.22), gravity=.12)
    mo = motes(((-3, 0), (1.4, 4), (1, 3)), 60, size=.006)
    def up(t, u):
        set_cracks(d, .35 + .3 * math.sin(t * 2.4) ** 2)
        tears.update(t); mo.update(t)
        a = lerp(-1.95, -1.2, smooth(u))
        look((H[0] + 1.65 * math.cos(a), H[1] + 1.65 * math.sin(a), lerp(1.6, 2.35, smooth(u))), (H[0], H[1], lerp(1.75, 2.25, u)), 34, focus=(H[0] + .2 * math.cos(a), H[1] + .33 * math.sin(a), 2), fstop=1.1, t=t)
    return up


@shot
def g02c(D):
    inside(5.0, amb=.7, rot=(48, 0, 35), dens=.010)
    m = mosque(4, 5)
    du = [dust(5, lambda q, p=g.location.copy(): (p.x + q.uniform(-.3, .3), p.y + q.uniform(-.3, .3), .1), (.04 + .045 * (i + j)) * D + .25, once=True, size=.55, seed=i * 9 + j, life=1.2) for g, i, j in m["trunks"]]
    b0 = [b.location.copy() for b in m["beams"]]
    def up(t, u):
        for g, i, j in m["trunks"]:
            a = pop(u, .04 + .045 * (i + j), .16 + .045 * (i + j))
            g.location.z = -4.0 * (1 - a); g.hide_render = False
        for k, (b, p) in enumerate(zip(m["beams"], b0)):
            a = pop(u, .42 + .03 * k, .54 + .03 * k); b.location.z = p.z + 5 * (1 - a); b.hide_render = a < .02
        for o, k in m["roof"]:
            a = smooth(u, .54 + .30 * k, .66 + .30 * k); o.location.z = m["h"] + .30 + 4.5 * (1 - a); o.hide_render = a < .02; o.rotation_euler.x = 1.2 * (1 - a)
        for q in du:
            q.update(t)
        a = lerp(-1.95, -1.42, smooth(u))
        rr = lerp(17.5, 14.5, smooth(u))
        look((rr * math.cos(a), 6 + rr * math.sin(a), lerp(11.5, 6.2, smooth(u))), (0, 6, 1.4), 29)
    return up


def minbar(loc=(0, 0, 0), rot=0.0):
    """المنبر الأول: ثلاث درجات من خشب، خالية دائماً."""
    G = empty("minbar", None, loc); G.rotation_euler.z = rot
    wd = mat("newwood", (.56, .34, .17), (.36, .20, .09), .6, 0, 3, .4, (1, 9, 9), rand=.2)
    P = []
    for k in range(3):
        z, y = .34 * (k + 1), .42 * k
        P.append((obj(boxes([((0, 0, 0), (1.15, .46, .07))], .015, "st"), wd, (0, y, z), parent=G), k * 2))
        P.append((obj(boxes([((0, 0, 0), (1.05, .05, .30))], .012, "rs"), wd, (0, y - .19, z - .19), parent=G), k * 2 + 1))
    for s in (-1, 1):
        for k in range(3):
            P.append((obj(boxes([((0, 0, 0), (.09, .09, .34 * (k + 1)))], .015, "lg%d" % k), wd, (s * .54, .42 * k, .17 * (k + 1)), parent=G), k * 2))
        P.append((obj(boxes([((0, .42, .52), (.05, 1.3, .10), (.68, 0, 0))], .012, "sd"), wd, (s * .56, 0, 0), parent=G), 6))
        P.append((obj(boxes([((0, 0, 0), (.09, .09, .85))], .015, "pt"), wd, (s * .54, 1.05, 1.40), parent=G), 7))
    P.append((obj(boxes([((0, 0, 0), (1.17, .07, .26))], .015, "bk"), wd, (0, 1.06, 1.66), parent=G), 8))
    return G, [(o, o.location.copy(), k) for o, k in P]


@shot
def g02d(D):
    inside(4.5, amb=.30, rot=(34, 0, 30), dens=.032)
    mosque(4, 5, hero=(1, 2))
    H = (-1.65, 6.6, 0)
    big_trunk(H)
    sp = light("SPOT", (H[0] + 1.5, H[1] - 2.4, 3.4), 750, (1, .80, .52), .2, target=(H[0] + .4, H[1] - .2, .8), spot=52)
    ss = [shaft((H[0] + .9 + .4 * i, H[1] - 1.2 - .2 * i, 4.0), (H[0] + .2 + .5 * i, H[1] - .5, 0), .14, .55, (1, .80, .50), 1.0, .17, "sh%d" % i) for i in range(3)]
    mo = motes(((-4, 2), (2, 8), (.2, 3.6)), 100)
    def up(t, u):
        mo.update(t)
        for i, s in enumerate(ss):
            s.scale.x = s.scale.y = 1 + .08 * wob(t, i, .7)
        look((lerp(.9, .1, smooth(u)), lerp(.2, 1.7, smooth(u)), 1.55), (H[0] + .35, H[1], 1.75), 27, t=t)
    return up


@shot
def g02e(D):
    inside(4.5, amb=.35, rot=(34, 0, 30), dens=.032)
    mosque(4, 5, hero=(1, 2))
    big_trunk((-1.65, 6.6, 0))
    G, P = minbar((.35, 6.3, 0), .12)
    light("SPOT", (1.8, 3.9, 3.4), 700, (1, .82, .56), .25, target=(.35, 6.4, .8), spot=52)
    shaft((1.2, 5.0, 4.0), (.4, 6.3, 0), .2, 1.0, (1, .8, .5), .9, .13)
    mo = motes(((-3, 3), (3, 8), (.2, 3.4)), 80)
    sh = Swarm(50, "spark", lambda r: (.35 + r.uniform(-.6, .6), 6.4 + r.uniform(-.2, 1), r.uniform(.3, 1.4)), 1.0, .012, .5, .7, 8, gravity=2)
    def up(t, u):
        for i, (o, p, k) in enumerate(P):
            a = pop(u, .05 + .068 * k, .05 + .068 * k + .13)
            s = 1 if i % 2 else -1
            o.location = p + Vector((s * 2.2, -.8, 2.8)) * (1 - a); o.rotation_euler = (2 * (1 - a), 1.5 * s * (1 - a), 0); o.hide_render = a < .02
        mo.update(t); sh.update(t, (1 if u < .75 else 0))
        a = lerp(-2.0, -1.45, smooth(u))
        look((.35 + 4.3 * math.cos(a), 6.5 + 4.3 * math.sin(a), lerp(2.3, 1.7, u)), (.2, 6.6, 1.15), 27, t=t)
    return up


@shot
def g02f(D):
    inside(2.5, amb=.22, rot=(34, 0, 30), dens=.034)
    mosque(4, 5, hero=(1, 2))
    H, M = Vector((-1.65, 5.8, 0)), Vector((1.0, 6.9, 0))
    big_trunk(H); minbar(M, -.05)
    # لا شعاع ينتقل من الجذع إلى المنبر: لا رمز يمثل النبي ﷺ، إنما يخفت ضوء الجذع ويبقى وحيداً
    s = light("SPOT", H + Vector((.9, -2.4, 3.3)), 900, (1, .80, .52), .2, target=H + Vector((0, 0, 1.6)), spot=44)
    light("SPOT", M + Vector((.5, -2.6, 3.3)), 700, (1, .82, .56), .2, target=M + Vector((0, .5, .8)), spot=46)
    mo = motes(((-4, 3), (2, 8), (.2, 3.6)), 90)
    def up(t, u):
        s.data.energy = lerp(900, 190, smooth(u, .30, .75)); s.data.color = [lerp(x, y, smooth(u, .30, .75)) for x, y in zip((1, .80, .52), (.5, .64, 1))]
        mo.update(t)
        c = smooth(u, .45, 1)
        look((lerp(.75, -.2, smooth(u)), lerp(.4, 1.6, smooth(u)), 1.75), (lerp(-.2, -1.1, c), 6.2, 1.6), 25, t=t)
    return up


@shot
def g02g(D):
    inside(2.2, amb=.12, rot=(34, 0, 30), dens=.045)
    mosque(4, 5, hero=(1, 2))
    H = Vector((-1.65, 6.6, 0))
    d = big_trunk(H, cracks=True)
    light("SPOT", (H.x + 1.2, H.y - 2.5, 3.4), 330, (.75, .82, 1), .2, target=H + Vector((0, 0, 1.6)), spot=50)
    L = light("POINT", H + Vector((0, -1.0, 1.7)), 0, (1, .42, .10), .3)
    ch = Swarm(46, "chunk", lambda r: (H.x + r.uniform(-.4, .4), H.y - .35 + r.uniform(-.2, .2), r.uniform(1.2, 3.4)), 1.7, .035, 0, 0, 4, palm(), gravity=5, vel=lambda r: (r.uniform(-1, 1), -r.uniform(.2, 1.4), r.uniform(-.2, 1)))
    du = Swarm(50, "smoke", lambda r: (H.x + r.uniform(-1.6, 1.6), H.y + r.uniform(-1.4, 1), 3.75), 1.7, .22, -1.1, .3, 5, color=(.62, .46, .30))
    rp = ripple(H, 8, rmax=6, power=2)
    def up(t, u):
        k = smooth(u, .13, .22)
        g = lerp(.35, 1.0, smooth(u, .2, .85)) * k
        d["root"].location = H + Vector((wob(t, 1, 22), wob(t, 2, 20), 0)) * .035 * g
        d["root"].rotation_euler = (wob(t, 3, 19) * .022 * g, wob(t, 4, 21) * .022 * g, 0)
        set_cracks(d, g); L.data.energy = 190 * g * (1 + .25 * wob(t, 5, 10))
        ch.update(t, g); du.update(t, g); rp(t, g, .9)
        look((lerp(-.6, -1.2, smooth(u)), lerp(1.9, 3.75, smooth(u)), lerp(1.2, 1.35, u)), H + Vector((0, 0, lerp(1.7, 2.05, u))), 25, .04 * smooth(u, .2, .9), shake=.05 * g, t=t)
    return up


@shot
def g02h(D):
    sky((.10, .13, .20), (.30, .24, .20), power=.5); fog((.13, .10, .08), .012)
    light("SUN", (0, 0, 20), 1.5, (.72, .8, 1), .02, (math.radians(40), 0, math.radians(30)))
    mosque(4, 5, hero=(1, 2), roof=False)
    H = Vector((-1.65, 6.6, 0))
    d = big_trunk(H, cracks=True); set_cracks(d, 1)
    L = light("POINT", H + Vector((0, -.8, 2.2)), 260, (1, .48, .14), .5); L2 = light("POINT", H + Vector((0, 0, 4.4)), 120, (1, .55, .2), .5)
    rp = ripple(H, 10, rmax=9, power=2.4)
    halo = [obj(torus(1, .012, 70, 6, "halo"), glow("ripple", (1, .72, .35), 2.4, by_object=True), H + Vector((0, 0, z))) for z in (1.2, 2.3, 3.4)]
    mo = motes(((-6, 5), (0, 13), (.2, 5)), 120, size=.02)
    def up(t, u):
        p = .7 + .3 * abs(math.sin(t * 2.6))
        L.data.energy, L2.data.energy = 260 * p, 120 * p
        d["root"].rotation_euler = (wob(t, 3, 12) * .012, wob(t, 4, 11) * .012, 0)
        rp(t, 1, .55); mo.update(t)
        for i, o in enumerate(halo):
            a = (t * .8 + i * .33) % 1; R = .4 + 2.4 * a; o.scale = (R, R, 1); o.color = (1, .7, .32, .8 * (1 - a) ** 1.5)
        a = lerp(-1.33, -.92, smooth(u))
        rr = lerp(9.5, 13.5, smooth(u))
        look((H.x + rr * math.cos(a), H.y + rr * math.sin(a), lerp(8.5, 13.5, smooth(u))), (H.x + .6, H.y + .3, .8), 30, t=t)
    return up


@shot
def g02i(D):
    s0 = inside(2.0, amb=.14, rot=(34, 0, 30), dens=.036)
    mosque(4, 5, hero=(1, 2))
    H, M = Vector((-1.65, 5.8, 0)), Vector((1.0, 6.9, 0))
    d = big_trunk(H, cracks=True); minbar(M, -.05)
    sp = light("SPOT", (H.x + .8, H.y - 2.4, 3.4), 0, (1, .84, .58), .3, target=H + Vector((0, 0, 1.4)), spot=34)
    fill = light("POINT", H + Vector((.6, -1.3, 1.8)), 0, (1, .80, .50), .6)
    sh = [shaft(H + Vector((.5, -.8, 4.2)), H, .3, 1.15, (1, .84, .55), 1.4, .20), shaft(H + Vector((.2, -.3, 4.2)), H, .15, .6, (1, .9, .7), 1.6, .16, "sh2")]
    gl = Swarm(130, "spark", lambda r: (H.x + r.uniform(-1.5, 1.5), H.y + r.uniform(-1.4, .6), r.uniform(.2, 2.6)), 3.2, .016, .25, .25, 6)
    du = Swarm(24, "smoke", lambda r: (H.x + r.uniform(-.8, .8), H.y + r.uniform(-.6, .6), 3.7), 1.8, .16, -.9, .25, 3, color=(.62, .46, .30))
    def up(t, u):
        k = smooth(u, .18, .72)
        g = 1 - k
        d["root"].rotation_euler = (wob(t, 3, 16) * .016 * g, wob(t, 4, 15) * .016 * g, 0)
        set_cracks(d, .85 * g + .12); sp.data.energy = 800 * k; fill.data.energy = 110 * k
        for s in sh:
            s.hide_render = k < .2; s.scale = (max(.01, k), max(.01, k), 1)
        gl.update(t, k); du.update(t, g)
        look((lerp(.9, -.4, smooth(u)), lerp(-.4, 1.9, smooth(u)), 1.65), (lerp(-.35, H.x + .1, smooth(u)), 5.9, 1.75), 26, shake=.02 * g, t=t)
    return up


@shot
def g02j(D):
    inside(2.0, amb=.16, rot=(34, 0, 30), dens=.036)
    mosque(4, 5, hero=(1, 2))
    H = Vector((-1.65, 6.6, 0))
    d = big_trunk(H, cracks=True)
    light("SPOT", H + Vector((.8, -2.4, 3.4)), 650, (1, .84, .58), .3, target=H + Vector((0, 0, 1.6)), spot=36)
    light("POINT", H + Vector((.7, -1.2, 1.8)), 60, (1, .8, .5), .6)
    sh = shaft(H + Vector((.5, -.8, 4.2)), H, .3, 1.15, (1, .84, .55), 1.2, .18)
    du = Swarm(46, "smoke", lambda r: (H.x + r.uniform(-1, 1), H.y + r.uniform(-1.2, .5), 3.6), 2.6, .18, -.7, .2, 3, color=(.75, .58, .38))
    mo = motes(((-4, 1), (3, 8), (.2, 3.4)), 110)
    rp = ripple(H, 5, rmax=3.5, power=3)
    def up(t, u):
        g = 1 - smooth(u, .05, .72)
        d["root"].rotation_euler = (math.sin(t * 7) * .008 * g, math.sin(t * 6.1) * .008 * g, 0)
        set_cracks(d, .7 * g); du.update(t, g); mo.update(t); rp(t, .7 * g, .4)
        a = lerp(-1.15, -1.75, smooth(u))
        look((H.x + 2.5 * math.cos(a), H.y + 2.5 * math.sin(a), lerp(2.2, 1.5, smooth(u))), H + Vector((0, 0, lerp(2.0, 1.75, u))), 28, focus=H + Vector((.0, -.3, 1.8)), fstop=1.8, t=t)
    return up


@shot
def g02k(D):
    inside(1.5, amb=.10, rot=(34, 0, 30), dens=.05)
    mosque(4, 5, hero=(1, 2))
    H = Vector((-1.65, 6.6, 0))
    d = big_trunk(H, cracks=True)
    light("SPOT", H + Vector((.8, -2.3, 3.4)), 420, (1, .84, .6), .3, target=H + Vector((0, 0, 1.6)), spot=36)
    P = light("POINT", H + Vector((0, -.9, 1.8)), 60, (1, .75, .4), .4)
    gm = glow("orb", (1, .62, .22), 6)
    n = 230
    q = random.Random(9)
    orb = [(obj(K._M("orb", lambda: ball(1, 8, "orb")), gm), q.random(), q.uniform(1.4, 3.6), q.uniform(.3, 3.3), q.uniform(.6, 1.25), q.uniform(.010, .026)) for _ in range(n)]
    ring = [obj(torus(1, .006, 90, 5, "orbit%d" % i), glow("orbit", (1, .70, .32), 3, .5), H + Vector((0, 0, z)), (.12 * (i - 1), .1, 0), R) for i, (z, R) in enumerate(((1.2, 1.5), (1.9, 1.15), (2.6, .85)))]
    def up(t, u):
        for o, ph, R, z, sp, s in orb:
            a = (t * .26 * sp + ph) % 1
            r = .36 + (R - .36) * (1 - a) ** 1.3
            th = ph * 40 + 5.5 * a * sp + t * .4
            o.location = H + Vector((r * math.cos(th), r * math.sin(th), lerp(z, 1.8 + (z - 1.8) * .7, a) + .1 * wob(t, ph * 30)))
            o.scale = (s * min(1, a * 6) * (1 - .3 * a),) * 3
        for i, o in enumerate(ring):
            o.rotation_euler.z = t * (.5 + .2 * i); k = smooth(u, .08 * i, .3 + .08 * i); o.scale = (max(.01, k) * (1.5, 1.15, .85)[i],) * 3
        set_cracks(d, .55 * (1 - smooth(u, .25, .9)) + .10); P.data.energy = 60 + 160 * smooth(u, .2, 1)
        a = lerp(-2.05, -1.1, smooth(u))
        look((H.x + 2.75 * math.cos(a), H.y + 2.75 * math.sin(a), 1.7), H + Vector((0, 0, 1.75)), 28, t=t)
    return up


@shot
def g02l(D):
    S = sky((.10, .16, .30), (.9, .5, .25), power=.9, stars=.0)
    fog((.45, .30, .20), .010)
    sun = light("SUN", (0, 0, 20), 4, (1, .7, .42), .02)
    ground(mat("floor", (.50, .37, .24), (.38, .27, .17), 1, 0, 2.5, .5), amp=.10)
    H = Vector((0, 0, 0))
    big_trunk(H, h=3.7)
    disc = obj(ball(1, 28, "sunball"), glow("sunball", (1, .62, .25), 14)); moon = obj(ball(1, 28, "moonball"), glow("moonball", (.75, .85, 1), 5))
    r = random.Random(5)
    st = [obj(K._M("star", lambda: ball(1, 6, "star")), glow("star", (.9, .95, 1), 1, by_object=True), (r.uniform(-60, 60), 95, r.uniform(2, 88)), scale=r.uniform(.10, .30)) for _ in range(170)]
    cl = [(obj(ball(1, 16, "cloud", .32), puff_mat(), scale=1), r.uniform(-30, 30), r.uniform(10, 34), r.uniform(4, 9), r.random()) for _ in range(9)]
    light("AREA", (2.5, -4, 3), 60, (1, .82, .62), 2, target=(0, 0, 2))
    top, hor = S["ramp"].elements[1], S["ramp"].elements[0]
    def up(t, u):
        a = u * 3.0 * TAU + .55                                # ثلاثة أيام، ولا يتغير الجذع
        sx, sz = math.cos(a), math.sin(a)
        disc.location = (sx * 34, 80, sz * 46); disc.scale = (4.2,) * 3
        moon.location = (-sx * 34, 80, -sz * 46); moon.scale = (2.8,) * 3
        d = smooth(sz, -.22, .30); g = math.exp(-(sz / .28) ** 2)
        sun.rotation_euler = Vector((-sx, -.55, -max(.22, abs(sz)))).to_track_quat("-Z", "Y").to_euler() if sz > 0 else Vector((sx, -.55, -max(.3, -sz))).to_track_quat("-Z", "Y").to_euler()
        sun.data.energy = 4.6 * d + .5 * (1 - d); sun.data.color = (1, lerp(.80, .5, g), lerp(.62, .22, g)) if d > .4 else (.5, .62, 1)
        top.color = (*(lerp(x, y, d) for x, y in zip((.012, .02, .06), (.16, .33, .62))), 1)
        hor.color = (*(lerp(lerp(x, y, d), z, g * .8) for x, y, z in zip((.04, .05, .11), (.66, .62, .55), (1.0, .42, .14))), 1)
        for o in st:
            o.color = (.9, .95, 1, 1); o.hide_render = d > .35
        for o, x, z, s, p in cl:
            o.location = (((x + t * 9 + 45) % 90) - 45, 70, z); o.scale = (s * 1.6, s, s); c = lerp(.10, .85, d); o.color = (c, c * lerp(1, .8, g), c * lerp(1.1, .65, g), .55)
        look((lerp(.5, -.3, u), lerp(-5.4, -4.7, u), 1.0), (0, 0, 2.15), 27, t=t)
    return up


@shot
def g02m(D):
    sky((.02, .03, .06), (.05, .05, .07), power=.35); fog((.05, .035, .025), .03)
    ground(mat("floor", (.50, .37, .24), (.38, .27, .17), 1, 0, 2.5, .5), amp=.01)
    br = [(((i + (.5 if k % 2 else 0)) * .62 - 6, 3.0, (k + .5) * .33), (.60, .4, .31)) for k in range(14) for i in range(20) if not (3.9 < (i + (.5 if k % 2 else 0)) * .62 < 5.0 and 5 <= k <= 9)]
    br += [((-2.9, 3.0 - (i + (.5 if k % 2 else 0)) * .62, (k + .5) * .33), (.4, .60, .31)) for k in range(14) for i in range(10)]
    obj(boxes(br, .035, "mud"), mat("mud", (.52, .38, .25), (.36, .25, .16), 1, 0, 4, .6))
    light("AREA", (-2.6, 7, 6.2), 900, (.45, .62, 1), 1.2, target=(-.2, 1.0, 0))
    shaft((-1.9, 3.6, 2.9), (-.4, .6, 0), .35, .9, (.45, .62, 1), .6, .13, "moonray")
    obj(boxes([((0, 0, .025), (2.2, 1.4, .04))] + [((-1.05 + .15 * i, 0, .05), (.05, 1.38, .015)) for i in range(15)], .006), mat("mat", (.62, .48, .26), (.42, .31, .16), .95, 0, 9, .5), (0, .8, 0), (0, 0, .12))
    # كرسي مصحف خشبي مطوي خالٍ، وعصا مسندة
    wd = mat("newwood", (.56, .34, .17), (.36, .20, .09), .6, 0, 3, .4, (1, 9, 9), rand=.2)
    obj(boxes([((0, 0, .32), (.62, .04, .72), (.62, 0, 0)), ((0, 0, .32), (.62, .04, .72), (-.62, 0, 0))], .012), wd, (.05, 1.15, .02), (0, 0, .12))
    obj(tube([(1.15, 2.7, 2.1), (1.05, 2.45, 1.1), (.98, 2.2, 0)], .028, 8), wood())
    clay = mat("clay", (.55, .27, .14), (.35, .16, .08), .8)
    lp = (.95, .62, .05)
    obj(lathe([(.14, 0), (.24, .05), (.27, .12), (.20, .18), (.08, .20)], 22, "lamp"), clay, lp)
    obj(tube([(0, 0, .10), (.26, -.04, .12), (.36, -.05, .17)], [.09, .06, .045], 10, "spout"), clay, lp)
    fl = Swarm(7, "flame", lambda r: (0, 0, 0), .45, .16, .22, .03, 3)
    L = light("POINT", (lp[0] + .36, lp[1] - .05, .45), 42, (1, .52, .20), .06)
    sm = Swarm(12, "smoke", lambda r: (0, 0, .25), 2.4, .06, .5, .05, 7, color=(.25, .20, .18))
    mo = motes(((-2, 2), (-1, 2.6), (.1, 2.6)), 70, size=.007)
    def up(t, u):
        p = Vector((lp[0] + .37, lp[1] - .05, .21))
        fl.update(t, 1, p); sm.update(t, 1, p); mo.update(t); L.data.energy = 42 * (1 + .22 * wob(t, 2, 7))
        look((lerp(1.9, 1.2, smooth(u)), lerp(-3.4, -2.7, smooth(u)), lerp(1.5, 1.15, u)), (.1, 1.0, lerp(.9, .75, u)), 28, focus=(lp[0], lp[1], .2), fstop=2.2, t=t)
    return up


@shot
def g02n(D):
    S = sky((.16, .26, .48), (1.0, .60, .32), power=.8); fog((.62, .40, .25), .0045)
    sun = light("SUN", (0, 0, 20), 4.5, (1, .72, .42), .015, (math.radians(66), 0, math.radians(-38)))
    m = mosque(4, 5, hero=(1, 2), open_roof=((3.4, 9.4),))
    H = Vector((-1.65, 6.6, 0))
    big_trunk(H); minbar((1.0, 7.4, 0), -.05)
    light("SPOT", H + Vector((1, -2, 7)), 900, (1, .82, .55), .3, target=H + Vector((0, 0, 1.5)), spot=36)
    # نخل حيّ وبيوت لبن حول المسجد
    r = random.Random(12)
    it = []
    for _ in range(60):
        a = r.random() * TAU; R = r.uniform(17, 46); x, y = R * math.cos(a), 6 + R * math.sin(a)
        w, d2, h = r.uniform(3, 5.5), r.uniform(3, 5.5), r.uniform(2, 3.4); it += [((x, y, h / 2), (w, d2, h)), ((x, y, h + .08), (w + .2, d2 + .2, .16))]
    obj(boxes(it, .06, "houses"), mat("mud", (.52, .38, .25), (.36, .25, .16), 1, 0, 4, .6))
    lf = []
    for i in range(17):
        a = TAU * i / 17; up_ = .9 if i % 2 else .45; pr = None
        for k in range(6):
            s = (k + .5) / 6; lf.append(((2.3 * s * math.cos(a), 2.3 * s * math.sin(a), up_ * math.sin(s * 2.7) - .55 * s * s), (.42, .34 * (1 - s) + .06, .02), (0, .9 * s - .3, a)))
    crown = boxes(lf, .004, "crown"); lg = mat("green", (.16, .24, .07), (.07, .12, .035), .8, 0, 5, .3)
    pt = trunk_mesh(6.2, .22, 7, rows=26)
    for i in range(46):
        a = r.random() * TAU; R = r.uniform(12.5, 44); x, y = R * math.cos(a), 6 + R * math.sin(a); g = empty("pt", None, (x, y, 0)); s = r.uniform(.8, 1.35); g.scale = (s,) * 3; g.rotation_euler = (r.uniform(-.07, .07), r.uniform(-.07, .07), r.random() * 6)
        obj(pt, palm(), parent=g); obj(crown, lg, (0, 0, 6.2), parent=g)
    mo = Swarm(90, "spark", lambda q: (H.x + q.uniform(-1, 1), H.y + q.uniform(-1, 1), q.uniform(.5, 3.5)), 4, .02, 1.3, .4, 3)
    def up(t, u):
        c = smooth(u, .12, 1)
        mo.update(t)
        a = lerp(-1.35, -1.0, c)
        rr = lerp(2.8, 25, c)
        look((lerp(H.x, 0, c) + rr * math.cos(a), lerp(H.y, 6, c) + rr * math.sin(a), lerp(1.7, 19, c)), (lerp(H.x, 0, c), lerp(H.y, 6.5, c), lerp(1.8, 1.0, c)), lerp(27, 30, c), t=t)
    return up


def main():
    p = argparse.ArgumentParser()
    p.add_argument("work"); p.add_argument("shots", nargs="+"); p.add_argument("--preview", type=int, default=0)
    p.add_argument("--size", default="540x960"); p.add_argument("--samples", type=int, default=20); p.add_argument("--fps", type=float, default=25); p.add_argument("--threads", type=int, default=0)
    a = p.parse_args()
    w, h = map(int, a.size.split("x"))
    for s in a.shots:
        D = SEC[s]
        POINTS.clear()
        reset(w, h, a.samples, a.threads)
        up = SHOTS[s](D)
        out = Path(a.work) / ("preview" if a.preview else "frames") / s
        out.mkdir(parents=True, exist_ok=True)
        n = round(D * a.fps)
        fr = [round((n - 1) * (k + .5) / a.preview) for k in range(a.preview)] if a.preview else None
        render(up, D, str(out), a.fps, fr)
        if POINTS and not a.preview:
            (out / "points.json").write_text(json.dumps(POINTS))
        print("✅", s, n, flush=True)


if __name__ == "__main__":
    main()
