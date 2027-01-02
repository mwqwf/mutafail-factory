# -*- coding: utf-8 -*-
"""لقطات l03: المنصور بن أبي عامر والمضيق المسدود. القائد من الخلف دائماً، والبيوت هي البطل."""
import sys
from pathlib import Path
from kit import *  # noqa: F403
from izz import UP  # noqa: E402

GRS = lambda: mat("vale", (.30, .36, .13), (.46, .38, .20), 1, 0, .25, .7)  # noqa: E731
RKB = lambda: mat("rockb", (.40, .32, .26), (.22, .17, .14), .95, 0, .14, .9)  # noqa: E731
AND = [(.84, .80, .70), (.16, .38, .20), (.66, .14, .09)]


def bowl(R0=34, H=38, seed=3, Y=(-95, 95), gap=6, rim=14, cut=None):
    """واد مستدير تحيط به جبال، ومخرجه مضيق ضيق في جهة +y."""
    def f(x, y):
        q = np.hypot(x, y); n = fbm(x, y, seed, 5, .05, True); k = np.clip((q - R0 - 5 * (fbm(x, y, 8, 3, .05) - .5)) / rim, 0, 1); g = np.where(y > 0, np.clip((np.abs(x + 3 * np.sin(y * .05)) - gap / 2) / 9, 0, 1), 1); c = 1 if cut is None else np.clip((y - cut) / 8, 0, 1); return c * k ** .6 * g ** .5 * (H + 26 * (n - .5)) + .5 * (fbm(x, y, 2, 3, .1) - .5)
    terrain(f, (-95, 95), Y, (190, 190), None, True, "bowl").data.materials.clear(); o = bpy.context.scene.objects[-1]
    m = mat("slope", (.38, .35, .17), (.36, .27, .18), 1, 0, .10, .9); [x.data.materials.append(m) for x in bpy.data.objects if x.type == "MESH" and not x.data.materials and len(x.data.vertices) > 20000]; return f


def rise_house(loc, w=5, d=4, h=3.1, a=0.0, seed=0, roofc=(.55, .24, .13), rows=7):
    """بيت يرتفع صفاً صفاً: up(k) من 0 إلى 1. آخره السقف ثم الباب المضاء."""
    g = empty("house", None, loc); g.rotation_euler.z = a; r = random.Random(seed); wl = mat("hw", (.78, .68, .52), (.58, .48, .35), 1, 0, 1, .6, rand=.2); R_ = []; bh = h / rows
    for i in range(rows):
        B = []; z = bh * (i + .5)
        for s in (-1, 1):
            n = int(w / .75); o = .37 * (i % 2)
            for j in range(n + 1):
                x = -w / 2 + .1 + j * .75 + o
                if x < w / 2 + .1 and not (s < 0 and abs(x) < .72 and z < 2.05): B.append(((x, s * d / 2, z), (.70, .42, bh * .93), (0, 0, r.uniform(-.03, .03))))
            n = int(d / .75)
            for j in range(n + 1):
                y = -d / 2 + .1 + j * .75 + o
                if y < d / 2: B.append(((s * w / 2, y, z), (.42, .70, bh * .93), (0, 0, r.uniform(-.03, .03))))
        R_.append(obj(boxes(B, .05, "hrow"), wl, parent=g))
    rf = obj(mesh_from([(-w / 2 - .5, -d / 2 - .5, h), (w / 2 + .5, -d / 2 - .5, h), (w / 2 + .5, d / 2 + .5, h), (-w / 2 - .5, d / 2 + .5, h), (-w / 2 - .5, 0, h + d * .42), (w / 2 + .5, 0, h + d * .42)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], "roof"), mat("rf", roofc, tuple(v * .6 for v in roofc), .9, 0, 4, .8, (1, 6, 1)), parent=g)
    db = obj(boxes([((0, -d / 2 - .02, 1.0), (1.3, .1, 2.0))], 0), glow("hdoor", (1, .55, .18), 2.6), parent=g)
    def up(k):
        for i, o in enumerate(R_): q = clamp(k * (rows + 3) - i); o.location.z = 2.6 * (1 - q) ** 2; o.hide_render = q <= 0
        q = clamp(k * (rows + 3) - rows - .3); rf.hide_render = q <= 0; rf.location.z = 4 * (1 - q) ** 2; db.hide_render = k < .99
    return g, up


def smoke(x, y, z, seed=0, c=(.66, .62, .58)): return Swarm(8, "smoke", lambda r: (x, y, z), 4, .42, .9, .22, seed, color=c, wind=(.25, .1, 0))


def ring_fires(f, n=30, rad=47, seed=1, k=1.0):
    """مشاعل العدو على الحافة: كرات لهب صغيرة متوهجة."""
    r = random.Random(seed); m = glow("rimf", (1, .34, .05), 4.5); L = []
    for i in range(n): a = TAU * i / n + r.uniform(-.08, .08); q = rad + r.uniform(-3, 3); x, y = q * math.cos(a), q * math.sin(a); L.append((obj(K._M("rfl", lambda: ball(.34, 10, "rfl")), m, (x, y, at(f, x, y) + 1.9), scale=k), i))
    def up(t, q=1.0): [setattr(o, "scale", ((k * max(.001, clamp(q * len(L) - i)) * (1 + .2 * wob(t, i, 6)),) * 2 + (k * 1.7 * max(.001, clamp(q * len(L) - i)),))) for o, i in L]
    return up


@shot
def l03a(D):
    mood("dusk", dens=.0028, rot=(56, 0, 40), sun=5); f = bowl(24, 30, 3, (-70, 95), 6, 9); g, ho = rise_house((0, 8, 0), 6.4, 4.8, 3.6, R(-14), 2); ff = ring_fires(f, 34, 33, 2, 1.5); [tent((x, y, 0), AND[i % 2], 1.7, 2.2, i) for i, (x, y) in enumerate(((-9, 14), (-12, 8), (10, 15), (13, 9), (-7, 19), (8, 20)))]; W = [person("civil", (x, y, 0), a, i) for i, (x, y, a) in enumerate(((-4.3, 4.4, .6), (4.2, 4.2, 2.4), (-2.9, 3.6, 1.0), (5.0, 7, 3.0)))]; light("AREA", (-4, -2, 6), 1300, (1, .76, .48), 2, target=(0, 7, 2)); du = dust(14, lambda r: (r.uniform(-3, 3), 5 + r.uniform(-.6, .6), .2), life=1.5, size=.5, rise=.5, c=(.8, .66, .48)); gl = light("POINT", (.5, 4.2, 1.4), 0, (1, .55, .2), .4)
    def up(t, u):
        k = smooth(u, 0, .74) * .84 + .16 * smooth(u, .70, .84); k = .34 + .66 * k; ho(k); ff(t, .4 + .6 * smooth(u, 0, .5)); du.update(t, 1 - .7 * smooth(u, .8, 1)); gl.data.energy = 160 if k > .985 else 0; [setattr(w, "rotation_euler", (0, .12 * math.sin(t * 6 + i), w.rotation_euler.z)) for i, w in enumerate(W)]
        cam(u, (-2.2, -1.6, 1.3), (1.4, -5.6, 3.4), (0, 8, 2.3), (0, 10, 3.6), (23, 22), (-.05, .03), .012, t)
    return up


@shot
def l03b(D):
    mood("dawn", dens=.003, rot=(62, 0, -64)); f = lambda x, y: np.clip((np.abs(x) - 12 + 8 * np.clip((y - 20) / 20, 0, 1)) / 12, 0, 1) ** .6 * (30 + 22 * (fbm(x, y, 3, 5, .05, True) - .5)) + .2 * fbm(x, y, 4, 3, .3)  # noqa: E731
    terrain(f, (-60, 60), (-16, 90), (150, 150), mat("slope", (.36, .34, .18), (.34, .26, .20), 1, 0, .10, .9), True); r = random.Random(4); rb = mat("rb2", (.42, .34, .28), (.26, .20, .16), .95, 0, 1, .8); [obj(boxes([((0, 0, 0), (r.uniform(2, 3.8),) * 3)], .5), rb, (r.uniform(-5, 5), 36 + r.uniform(-3, 3), .8 + 2.2 * (i // 7)), (r.random() * 3, r.random() * 3, r.random() * 3)) for i in range(20)]
    so = earthm(); rows = [obj(boxes([((x, 8, 0), (.62, 25, .42))], .18, "fur"), so) for x in np.arange(-7, 7.1, 1.0)]; gm = mat("sprout", (.28, .56, .10), (.18, .40, .07), .8, 0, 3, .2); S = []
    def spr(): v, fc = [], []; return [(v.extend([(0, 0, 0), (.05 * c - .03 * s, .05 * s + .03 * c, .22), (.24 * c, .24 * s, .42), (.05 * c + .03 * s, .05 * s - .03 * c, .22)]), fc.append(tuple(range(len(v) - 4, len(v))))) for a in np.arange(0, 6.2, .9) for c, s in ((math.cos(a), math.sin(a)),)] and mesh_from(v, fc, "spr")
    for x in np.arange(-7, 7.1, 1.0):
        for y in np.arange(-3.4, 20, .62): S.append((obj(K._M("spr", spr), gm, (x + r.uniform(-.06, .06), y, .20), (0, 0, r.random() * 6), .001), y, r.random()))
    ox, ga = beast("mule", (2.0, 9, .2), UP, (.30, .20, .13)); p = person("civil", (2.0, 7.2, .2), UP, 2); pl = obj(boxes([((0, 0, .9), (.07, .07, 1.0), (.5, 0, 0)), ((0, .7, .35), (.08, 1.5, .08), (.2, 0, 0))], .02), wood()); light("AREA", (-4, -3, 5), 360, (1, .84, .6), 2, target=(0, 4, .5)); du = dust(8, lambda r: (0, 0, .1), life=1.2, size=.35, c=(.55, .42, .3))
    def up(t, u):
        for o, y, a in S: k = pop(u, .08 + .022 * (y + 3.4) + .08 * a, .24 + .022 * (y + 3.4) + .08 * a); o.scale = (max(.001, k * (1.1 + .4 * a)),) * 3
        y = 9 + .95 * t; ox.location.y = y; ga(t, .9); p.location.y = y - 2.0; pl.location = (2.0, y - 1.35, .2); du.update(t, 1, (2, y - .8, .3)); cam(u, (-1.2, -4.2, .62), (.6, -6.0, 3.6), (-.3, 4, .7), (0, 18, 1.6), (22, 25), (.05, -.03), .008, t)
    return up


@shot
def l03c(D):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mujassam2")); import wings
    mood("dawn", dens=.0019, rot=(64, 0, -66)); wings.cordoba(False, 520, 2, 300); g, ga = beast("horse", (0, 0, 0), UP, (.84, .81, .76), ("emir", 3), 3); hp = obj(ball(1, 12, "hk", .4), rock(), (9, -82, 27.2), scale=(7, 9, 6.4)); hp.data.polygons.foreach_set("use_smooth", [False] * len(hp.data.polygons)); cl = clouds(8, ((-90, 110), (200, 300), (60, 95)), (9, 17), 5, (1, .86, .74)); bi = bird_flock(10, 4, .7); bn = [banner((x, -79.5, 29.1), c, 5.2, 2, 1.2, i) for i, (x, c) in enumerate(((6.3, AND[1]), (12.0, AND[0])))]; g.location = (9, -82, 29.62); sunball((120, 320, 60), 10)
    def up(t, u):
        ga(t, .12, .06); [b(t) for b in bn]; cl(t, 2); bi(t, lambda i, t: ((-10 + 4 * t + 2.2 * (i % 5), -40 + 3 * (i % 4) + 4 * t, 38 + .7 * i), (.7, 1, 0))); cam(u, (7.2, -86.0, 30.5), (11.5, -93, 34.0), (8.7, -70, 31.0), (4, -40, 25), (25, 24), (-.05, .03), .008, t)
    return up


@shot
def l03d(D):
    mood("noon", dens=.0022, rot=(24, 0, 20), sun=7); f = gorge(10, 3, (-60, 120), 26, m=mat("rockw", (.56, .38, .24), (.34, .21, .14), .95, 0, .14, .9)); r = random.Random(2); ps = [(r.uniform(-1.9, 1.9), 3 - 1.55 * k) for k in range(60)]; L, mv = crowd("soldier", ps, UP, 3, 9); H = [(beast("horse", (0, 0, 0), UP, [(.28, .15, .08), (.12, .08, .06), (.70, .64, .56)][i % 3], ("emir" if i == 0 else "soldier", i), i), (-1 if i % 2 else 1) * 1.1 * (i > 0), 20 - 4.2 * i) for i in range(5)]; bn = [banner((0, 0, 0), AND[i], 4.4, 1.7, 1, i, facing=-UP) for i in range(3)]; sp_ = [spear(None, (0, 0, 0), (0, 0, 0), 2.7) for _ in range(24)]; du = dust(22, lambda r: (r.uniform(-2.5, 2.5), r.uniform(-30, 20), .1), life=2.4, size=.9, rise=.5); bi = bird_flock(6, 3, .7, (.1, .08, .08)); light("AREA", (0, 40, 30), 9000, (1, .86, .62), 10, target=(0, 10, 0))
    def up(t, u):
        v = 1.5 * t
        for o, p in zip(L, ps): o.location = (p[0], p[1] + v, at(f, p[0], p[1] + v) + .05 * abs(math.sin(t * 6 + p[1])))
        for (q, ga), x, y in H: q.location = (x, y + v, at(f, x, y + v)); ga(t, 1.0)
        for i, s in enumerate(sp_): x, y = ps[i * 2]; s.location = (x + .36, y + v, at(f, x, y + v))
        for b, (x, y) in zip(bn, ((-1.6, 17), (1.7, 11), (0, 4))): b(t, (x, y + v, .3))
        du.update(t, 1, (0, v, 0)); bi(t, lambda i, t: ((6 * math.sin(t * .6 + i), 26 + 5 * math.cos(t * .6 + i), 24 + i), (math.cos(t * .6 + i), -math.sin(t * .6 + i), 0))); cam(u, (2.0, -15, 17), (-.9, -7.5 + 4, 3.4), (0, 4, 1), (0, 20, 4.2), (24, 23), (.10, -.04), .008, t)
    return up


@shot
def l03e(D):
    mood("dusk", dens=.0055, rot=(64, 0, 24), sun=3.6); f = gorge(8, 3, (-60, 90), 34); r = random.Random(7); rb = mat("rb2", (.42, .34, .28), (.26, .20, .16), .95, 0, 1, .8); B = []; M_ = [K._M("bl%d" % i, lambda i=i: boxes([((0, 0, 0), (2.2 + .3 * i, 2.0, 1.9 + .2 * i), (.3 * i, .2, .5 * i))], .55, "bl%d" % i)) for i in range(4)]
    for i in range(30): ly = i // 8; x = -4 + 1.15 * (i % 8) + r.uniform(-.3, .3); B.append((obj(M_[i % 4], rb), x * (1 + .12 * ly), 14 + r.uniform(-1.3, 1.3) + .4 * ly, .8 + 1.6 * ly, .05 + .018 * i + .05 * r.random(), r.choice((-1, 1)), r))
    lg = [(obj(tube([(-5, 0, 0), (5, 0, 0)], .30, 9, "log"), wood()), 12.2 + .3 * i, 1.0 + 1.25 * i, .50 + .06 * i) for i in range(4)]; G = []; fm = glow("rimf", (1, .34, .05), 4.5)
    for i in range(12): s = -1 if i % 2 else 1; x = -4.6 + .84 * i; y = 16.4; z = 6.6 + .25 * (i % 3); G.append((person("frank", (x, y, z), -UP, i), obj(K._M("rfl", lambda: ball(.34, 10, "rfl")), fm, (x + .38, y - .2, z + 2.2), scale=.8), light("POINT", (x - s * 1.2, y, z + 2.3), 260, (1, .5, .18), .3) if i % 3 == 0 else None, i))
    p = person("emir", (-.9, 2.4, at(f, 0, 2)), UP, 3); [person("soldier", (x, y, at(f, x, y)), UP, i) for i, (x, y) in enumerate(((1.1, 2.0), (2.1, .9), (-2.3, 1.0), (.2, .3)))]; du = Swarm(26, "smoke", lambda q: (q.uniform(-4, 4), 13 + q.uniform(-2, 1), .6), 2.4, 1.3, .8, .32, 3, color=(.55, .42, .32), start=D * .16, vel=lambda q: (q.uniform(-.8, .8), q.uniform(-1.6, .2), q.uniform(.2, .8))); light("AREA", (0, -3, 6), 500, (1, .76, .5), 2, target=(0, 10, 2))
    def up(t, u):
        sh = 0
        for o, x, y, z, a, s, _ in B:
            e = (u - a) / .11; k = clamp(e); o.hide_render = e <= 0; o.location = (x + s * 7 * (1 - k), y, z + 24 * (1 - k * k)); o.rotation_euler = ((1 - k) * 5 + x, (1 - k) * 4 * s, x * 2); sh += math.exp(-(u - a - .11) * D * 7) if u > a + .11 else 0
        for o, y, z, a in lg: k = clamp((u - a) / .08); o.hide_render = k <= 0; o.location = (0, y, z + 10 * (1 - k * k)); o.rotation_euler = (0, .12 * (1 if z > 2 else -1), .1); sh += .8 * math.exp(-(u - a - .08) * D * 7) if u > a + .08 else 0
        for m, b, l, i in G: k = pop(u, .58 + .03 * i, .66 + .03 * i); b.scale = (max(.001, .75 * k * (1 + .15 * wob(t, i, 6))),) * 2 + (max(.001, 1.2 * k),); m.hide_render = k <= 0; [setattr(c, "hide_render", k <= 0) for c in m.children_recursive]; (setattr(l.data, "energy", 260 * k) if l else 0)
        du.update(t, smooth(u, .10, .2) * (1 - .8 * smooth(u, .5, .8))); cam(u, (-.4, -3.4, 2.6), (.9, -6.2, 4.6), (0, 14, 4.5), (0, 16, 7.2), 22, (.03, -.03), .006 + .05 * min(1.4, sh), t)
    return up


@shot
def l03f(D):
    mood("night", dens=.0009, sun=2.0, rot=(34, 0, 40)); f = bowl(22, 32, 3, (-95, 95), 4, 10); ff = ring_fires(f, 40, 25, 3, 1.7); [light("POINT", (24 * math.cos(a), 24 * math.sin(a), at(f, 24 * math.cos(a), 24 * math.sin(a)) + 3), 900, (1, .45, .14), .5) for a in np.arange(0, 6.2, .78)]; r = random.Random(5); P = []
    while len(P) < 26:
        x, y = r.uniform(-14, 14), r.uniform(-14, 14)
        if math.hypot(x, y) < 15 and all(math.hypot(x - a, y - b) > 4.2 for a, b in P): P.append((x, y)); tent((x, y, 0), AND[len(P) % 3], 1.5, 2.0, len(P), len(P) % 2 == 0)
    [light("POINT", (x, y, 2.5), 520, (1, .58, .24), .5) for x, y in ((-5, -4), (6, 3), (0, 9))]; mo = bird_flock(3, 3, .5, (.1, .1, .1))
    def up(t, u): ff(t, 1); cam(u, (2.5, -12, 6.5), (-3, -21, 62), (0, 0, 1), (0, 1, 2), (24, 17), (-.10, .05), t=t, e=(0, 1))
    return up


@shot
def l03g(D):
    mood("dawn", dens=.004, rot=(60, 0, 52)); f = bowl(26, 32, 3, (-40, 95), 5, 9); light("AREA", (-3, -4, 5), 420, (1, .84, .6), 2, target=(0, 2, 1)); p = person("emir", (-.95, 2.1, 0), R(60), 3); [tent((x, y, 0), AND[i % 3], 2.0, 2.6, i) for i, (x, y) in enumerate(((-8, 12), (-3, 15), (8, 13), (12, 8), (-12, 7), (4, 18)))]; W = [person("civil", (x, y, 0), a, i) for i, (x, y, a) in enumerate(((2.3, 3.2, math.pi), (1.7, 4.4, -2.4)))]; po = obj(boxes([((0, 0, 1.55), (.30, .30, 3.3))], .05, "beam"), wood()); bm = obj(boxes([((0, 0, 0), (3.4, .26, .26))], .05, "beam2"), wood()); p2 = obj(boxes([((0, 0, 1.55), (.30, .30, 3.3))], .05, "beam3"), wood()); st = []
    for i in range(22): st.append((obj(boxes([((0, 0, 0), (.62, .42, .36))], .06, "stb"), stone()), -.1 + .66 * (i % 6) + .3 * ((i // 6) % 2), 3.3, .18 + .36 * (i // 6), .44 + .024 * i))
    T = .22; du = dust(26, lambda r: (.25, 3.3, .05), start=D * T, life=1.2, size=.34, rise=.6, spread=1.5, once=True, c=(.7, .56, .38)); bi = bird_flock(8, 3, .5); gr = grass(((-8, 8), (-3, 9)), 420, (.1, .28), 3)
    def up(t, u):
        k = clamp(u / T); po.location = (.02, 3.3, -.2 + 3.4 * (1 - k * k)); q = clamp((u - .30) / .10); p2.location = (3.2, 3.3, -.2 + 5 * (1 - q * q)); p2.hide_render = q <= 0; q = clamp((u - .84) / .10); bm.location = (1.6, 3.3, 3.1 + 4 * (1 - q * q)); bm.hide_render = q <= 0
        for o, x, y, z, a in st: q = clamp((u - a) / .06); o.location = (x + .2, y, z + 2.2 * (1 - q * q)); o.hide_render = q <= 0
        du.update(t); bi(t, lambda i, t: ((-9 + 3 * t + 1.6 * (i % 4), 30, 15 + i * .7), (1, .2, 0))); sh = math.exp(-max(0, u - T) * D * 6) * (u > T); cam(u, (-.9, -2.3, .75), (.6, -4.4, 2.2), (.2, 3, 1.7), (.9, 5, 2.1), 23, (.05, -.03), .005 + .05 * sh, t)
    return up


@shot
def l03h(D):
    s = mood("dawn", dens=.0032, rot=(60, 0, -60)); f = bowl(30, 32, 3, (-50, 95), 5, 10); H = []
    for i, (x, y, a) in enumerate(((-6, 4, .1), (5, 7, -.15), (-10, 14, .2), (0, 15, 0), (10, 16, -.1), (-4, 23, .1), (7, 25, 0), (14, 6, -.3), (-15, 7, .3), (-13, 22, .1))): g, up_ = rise_house((x, y, 0), 5.6, 4.4, 3.0, a, i, rows=5); H.append((up_, i, smoke(x + 1.2, y, 4.8, i)))
    so = earthm(); [obj(boxes([((-4.5 + 1.0 * i, -5, 0), (.6, 9, .34))], .15), so) for i in range(10)]; gm = mat("wheat", (.74, .58, .18), (.50, .50, .14), .9, 0, 3, .2); r = random.Random(3); W = [(obj(K._M("whe", lambda: mesh_from([v for j in range(9) for v in ((-.25 + .06 * j, .05 * (j % 3) - .05, 0), (-.20 + .06 * j, .05 * (j % 3) - .05, 0), (-.24 + .07 * j, .07 * (j % 3) - .07, .95))], [(3 * j, 3 * j + 1, 3 * j + 2) for j in range(9)], "whe")), gm, (-4.5 + 1.0 * i + r.uniform(-.1, .1), y, .1), (0, 0, r.random() * 6)), r.random()) for i in range(10) for y in np.arange(-9.2, -.6, .38)]
    lg = [(obj(K._M("lgs", lambda: tube([(-.9, 0, 0), (.9, 0, 0)], .15, 8, "lgs")), wood(), (6.5 + .31 * ((i % 7) - 3 + .5 * ((i // 7) % 2)), -5, .18 + .27 * (i // 7)), (0, 0, UP)), i) for i in range(28)]; sh = light("SUN", (0, 0, 50), 1.2, (1, .9, .8), .02, (R(30), 0, 0)); light("AREA", (0, -14, 8), 1200, (1, .86, .64), 4, target=(0, 0, 1))
    def up(t, u):
        s.rotation_euler = (R(58), 0, R(-80 + 300 * u)); s.data.energy = 4.2
        for h, i, sm in H: k = smooth(u, .01 + .030 * i, .24 + .030 * i); h(k); sm.update(t, 1 if k > .99 else 0)
        for o, a in W: k = smooth(u, .36 + .12 * a, .60 + .12 * a); o.scale = (max(.001, k),) * 2 + (max(.001, k * (.8 + .5 * a)),); o.rotation_euler.x = .10 * math.sin(t * 3 + o.location.x + a)
        for o, i in lg: q = clamp((u - .70 - .008 * i) / .05); o.hide_render = q <= 0; o.location.z = .18 + .27 * (i // 7) + 2.5 * (1 - q * q)
        cam(u, (-6, -13, 4.0), (7, -18, 10.5), (0, 6, 2.5), (0, 6, 1.5), (22, 24), (-.05, .03), t=t)
    return up


@shot
def l03i(D):
    mood("night", dens=.0035, sun=2.2); f = bowl(25, 32, 3, (-95, 60), 5, 8, cut=-26); pos = town(((-16, 16), (-16, 18)), 34, 4, size=(3.4, 5), h=(2.6, 3.4), roof=mat("rf", (.55, .24, .13), (.33, .14, .08), .9, 0, 4, .8), wall=mat("hw", (.78, .68, .52), (.58, .48, .35), 1, 0, 1, .6), lit=.8); [light("POINT", (x, y, 4), 900, (1, .58, .24), .5) for x, y in ((-8, -6), (7, 2), (-3, 11), (8, -10))]; sm = [smoke(x, y, 4.2, i, (.5, .5, .58)) for i, (x, y, w, d) in enumerate(pos[:7])]
    Y = -41; Z = 25; rk = obj(ball(1, 14, "ledge", .5), rock(), (0, Y, Z - 2.6), scale=(9, 5, 5.4)); rk.data.polygons.foreach_set("use_smooth", [False] * len(rk.data.polygons)); G = [person("frank", (x, Y + y, Z + .05), UP + a, i) for i, (x, y, a) in enumerate(((-1.5, .6, -.15), (.1, .9, 0), (1.5, .5, .2)))]; tr = torches([(-2.6, Y + .4, Z - .1), (2.7, Y + .2, Z - .1)], 2.3, 130, .32); light("AREA", (-3, Y - 5, Z + 4), 200, (.55, .68, 1), 1.5, target=(0, Y, Z + 1))
    def up(t, u):
        tr(t); [x.update(t + 4) for x in sm]; G[1].rotation_euler.z = UP + .5 * math.sin(smooth(u, .55, .95) * math.pi); G[0].rotation_euler.z = UP - .15 - .4 * smooth(u, .5, .7); cam(u, (1.0, Y - 5.0, Z + 1.5), (-.75, Y - 3.0, Z + 3.5), (0, Y + 6, Z - .8), (0, Y + 12, Z - 6.6), (24, 22), (.05, -.03), .006, t)
    return up


@shot
def l03j(D):
    mood("dawn", dens=.0038, rot=(62, 0, 58)); f = lambda x, y: np.clip((y - 8) / 50, 0, 1) ** 1.1 * 26 + 3 * (fbm(x, y, 4, 4, .07) - .5) * np.clip((y - 4) / 10, 0, 1) + np.clip((np.abs(x) - 20) / 14, 0, 1) * 22 * fbm(x, y, 3, 4, .05, True)  # noqa: E731
    terrain(f, (-60, 60), (-20, 110), (160, 160), mat("slope", (.36, .35, .18), (.38, .30, .22), 1, 0, .10, .9), True); px = lambda y: 5 * math.sin(y * .12)  # noqa: E731
    g, ga = beast("horse", (0, 0, 0), -UP, (.30, .17, .09), ("frank", 2), 2); w = banner((0, 0, 0), (.96, .94, .90), 3.4, 1.7, 1.1, 4); E = [(beast("horse", (0, 0, 0), -UP, (.15, .10, .07), ("frank", 4 + i), i), i) for i in range(2)]; A_ = [person("soldier", (x, -2.0 + .3 * (i % 2), 0), UP, i) for i, x in enumerate((-2.5, 2.4))]; em = person("emir", (0, -1.4, 0), UP, 3); [spear(None, (x + .4, -2, 0), (0, 0, 0), 2.7) for x in (-2.5, 2.4)]; du = dust(9, lambda r: (0, .8, .1), life=1.1, size=.5, rise=.5, c=(.8, .66, .48)); light("AREA", (-3, -6, 5), 420, (1, .84, .6), 2, target=(0, 2, 1.5)); gd = glow("gld", (1, .70, .2), 1.2); ch = coin_pile(80, .5, .35, 2, None, (-1.25, -.2, 0), 1.4)
    def up(t, u):
        y = lerp(30, 7.5, smooth(u, 0, .9)); x = px(y) * .7; a = math.atan2(-1, -(px(y + .5) - px(y - .5)) * .7); g.location = (x, y, at(f, x, y)); g.rotation_euler.z = a; ga(t, 1.0 if u < .88 else .1); w(t, (x + .45, y, at(f, x, y) + .9)); du.update(t, 1 - smooth(u, .8, .9), (x, y, at(f, x, y)))
        for (q, gb), i in E: yy = y + 4.5 + 3 * i; xx = px(yy) * .7 + (1 if i else -1); q.location = (xx, yy, at(f, xx, yy)); gb(t, 1)
        cam(u, (1.5, -6.6, 2.2), (-.7, -5.4, 1.9), (0, 12, 5.5), (0, 8, 2.2), (28, 25), (.03, -.02), .006, t)
    return up


@shot
def l03k(D):
    mood("dusk", dens=.005, rot=(68, 0, -58), sun=4); f = bowl(26, 30, 3, (-40, 95), 5, 9); g, h0 = rise_house((1.4, 6.4, 0), 6.4, 5, 3.6, 0, 3); h0(1); E = person("emir", (.55, 2.0, 0), UP, 3); sm = smoke(3.3, 6.4, 5.6, 2, (.72, .62, .54)); light("POINT", (1.4, 3.3, 1.5), 140, (1, .55, .2), .4); light("AREA", (-4, -3, 5), 380, (1, .76, .48), 2, target=(0, 4, 1.5)); [rise_house((x, y, 0), 5.4, 4.2, 3, a, i)[1](1) for i, (x, y, a) in enumerate(((-7, 13, .2), (9.5, 14, -.2), (1, 18, 0)))]; gr = grass(((-7, 8), (-3, 4)), 520, (.15, .4), 3); m = person("frank", (-2.1, 1.2, 0), R(40), 2); st = obj(boxes([((1.4, 3.35, .1), (2.4, .9, .2))], .05), stone()); cr = [obj(boxes([((x, 2.6 + .1 * i, .35), (.7, .6, .7))], .04), wood()) for i, x in enumerate((3.4, 4.2))]; sh = spear(None, (4.2, 3.6, 0), (-.16, 0, 0), 2.7)
    def up(t, u): sm.update(t); E.rotation_euler.z = UP + .06 * math.sin(t); cam(u, (-1.9, -2.3, 1.5), (-.2, -1.2, 1.7), (1.0, 4, 1.8), (1.1, 5, 1.95), (21, 24), (-.03, .02), .005, t)
    return up


@shot
def l03l(D):
    mood("noon", dens=.0042, rot=(44, 0, 40)); f = bowl(28, 30, 3, (-50, 95), 5, 9); light("AREA", (-4, -5, 6), 650, (1, .86, .62), 2, target=(0, 2, .5)); CH = []
    def chest(x, y, a):
        g = empty("chst", None, (x, y, 0)); g.rotation_euler.z = a; obj(boxes([((0, 0, .32), (1.1, .72, .64)), ((0, .36, .95), (1.1, .10, .70), (-.35, 0, 0))], .04), wood(), parent=g); obj(boxes([((s * .42, 0, .33), (.09, .76, .68)) for s in (-1, 1)], .01), brass(), parent=g); coin_pile(70, .42, .30, int(x * 7) % 9, g, (0, 0, .58), 1.1); return g
    for i, (x, y, a) in enumerate(((-.9, 2.4, .15), (.75, 2.2, -.2), (-.1, 3.5, 0), (-2.1, 3.6, .3), (1.9, 3.5, -.3))): CH.append((chest(x, y, a), .03 + .055 * i))
    sk = [(obj(lathe([(.02, 0), (.32, .04), (.38, .28), (.30, .52), (.12, .64), (.17, .74), (.02, .72)], 14, "sack", .03, 2), cloth((.66, .52, .34), "sackc"), (x, y, 0)), .30 + .03 * i) for i, (x, y) in enumerate(((-1.7, 1.9), (1.7, 1.9), (-2.5, 2.5), (2.5, 2.6)))]; B = [(beast("mule" if i % 3 else "camel", (0, 0, 0), UP if 0 else 0, load="packs", i=i), 6.4 + 2.4 * (i // 5), i) for i in range(10)]; em = person("emir", (0, -.4, 0), UP, 3); fr = [person("frank", (x, 4.9, 0), -UP + a, i) for i, (x, a) in enumerate(((-1.2, .1), (1.0, -.1)))]; du = dust(14, lambda r: (r.uniform(-6, 6), r.uniform(5, 9), .1), life=2, size=.6, rise=.4, c=(.8, .68, .48))
    def up(t, u):
        for o, a in CH + sk: q = clamp((u - a) / .08); o.location.z = 3 * (1 - q * q); o.hide_render = q <= 0; [setattr(c, "hide_render", q <= 0) for c in o.children_recursive]
        for (q, ga), y, i in B: x = -15 + 2.9 * (i % 5) + 14.0 * smooth(u, .45, .95) + .6 * (i // 5) - 2; q.location = (x, y, 0); ga(t, 1.1 * (u < .93))
        du.update(t, smooth(u, .4, .6)); cam(u, (1.2, -3.0, 2.0), (-.9, -5.2, 3.6), (0, 3, .8), (0, 5, 1.1), (22, 24), (.04, -.03), .006, t)
    return up


@shot
def l03m(D):
    mood("night", dens=.0035, sun=2.0); f = bowl(25, 34, 3, (-60, 95), 7, 8); pos = town(((-14, 14), (-12, 17)), 26, 4, size=(3.4, 5), h=(2.6, 3.4), roof=mat("rf", (.55, .24, .13), (.33, .14, .08), .9, 0, 4, .8), wall=mat("hw", (.78, .68, .52), (.58, .48, .35), 1, 0, 1, .6), lit=.8, avoid=lambda x, y: abs(x) < 3); [light("POINT", (x, y, 4), 700, (1, .58, .24), .5) for x, y in ((-7, -3), (7, 4), (-4, 12))]; r = random.Random(7); rb = mat("rb2", (.42, .34, .28), (.26, .20, .16), .95, 0, 1, .8); [obj(boxes([((0, 0, 0), (r.uniform(2.4, 4),) * 3)], .6), rb, (r.uniform(-6, 6), 31 + r.uniform(-1.5, 1.5), 1.2 + 2.3 * (i // 6)), (r.random() * 3, r.random() * 3, 0)) for i in range(26)]
    kg = glow("keyh", (1, .62, .16), 5, by_object=False); kh = empty("kh", None, (0, 28.0, 6.6)); obj(ball(1, 24, "kb"), kg, parent=kh, scale=(1.15, .25, 1.15)); obj(mesh_from([(-.42, 0, -.5), (.42, 0, -.5), (.95, 0, -3.4), (-.95, 0, -3.4)], [(0, 1, 2, 3)], "kt"), kg, parent=kh); kl = light("POINT", (0, 25.5, 6), 0, (1, .6, .2), .6); W = [person("frank", (x, 27.0, .1), UP, i) for i, x in enumerate((-2.4, -1.2, 1.3, 2.5))]; rp = [obj(tube([(x, 27.2, 1.2), (x * 1.3, 29, 4)], .03, 6, "rp%d" % i), mat("rope", (.60, .46, .28), (.40, .30, .18), 1)) for i, x in enumerate((-2.4, 2.5))]
    def up(t, u): k = pop(u, .30, .42); kh.scale = (max(.001, k * (1.15 + .05 * math.sin(t * 4))),) * 3; kl.data.energy = 2600 * k; [setattr(w, "rotation_euler", (-.18 * abs(math.sin(t * 2.6 + i * .2)) * smooth(u, .55, .7), 0, UP)) for i, w in enumerate(W)]; cam(u, (-1, -15, 4.0), (0, 11.5, 6.4), (0, 5, 3), (0, 29, 5.6), (24, 24), (-.05, 0), t=t)
    return up


@shot
def l03n(D):
    mood("dawn", dens=.0055, rot=(70, 0, 168), sun=6); f = gorge(8.5, 3, (-60, 110), 34); r = random.Random(7); rb = mat("rb2", (.42, .34, .28), (.26, .20, .16), .95, 0, 1, .8); B = []
    for i in range(26): ly = i // 8; B.append((obj(boxes([((0, 0, 0), (r.uniform(1.8, 3.0),) * 3)], .5), rb), -4 + 1.15 * (i % 8), 15 + r.uniform(-1, 1), .9 + 1.7 * ly, .04 + .05 * (3 - ly) + .012 * (i % 8), 1 if i % 8 > 3 else -1))
    sunball((0, 105, 15), 8, (1, .78, .44), 9); ls = light("AREA", (0, 40, 9), 9000, (1, .80, .5), 6, target=(0, 0, 1)); ps = [(r.uniform(-2.0, 2.0), 1 - 1.3 * k) for k in range(54)]; L, mv = crowd("soldier", ps, UP, 3, 9); H = [(beast("horse", (0, 0, 0), UP, [(.84, .81, .76), (.28, .15, .08), (.12, .08, .06)][i % 3], ("emir" if i == 0 else "soldier", i + 3), i), (0, -1.3, 1.3)[i], (7, 4.4, 4.2)[i]) for i in range(3)]; bn = [banner((0, 0, 0), AND[i], 4.6, 1.8, 1.1, i, facing=-UP) for i in range(3)]; ml = [(beast("mule", (0, 0, 0), UP, load="packs", i=i), (1.0, -1.2)[i % 2], -3 - 4.5 * i) for i in range(4)]; sh = [shaft((x, 40, 16), (x * .4, 6, .5), .6, 2.6, (1, .8, .46), .8, .09) for x in (-3, 0, 3)]; du = Swarm(22, "smoke", lambda q: (q.uniform(-4, 4), 15, 1), 2.4, 1.4, .8, .26, 3, color=(.80, .62, .42), start=.1, vel=lambda q: (q.uniform(-1, 1), q.uniform(-.8, .2), q.uniform(.1, .7)))
    def up(t, u):
        v = 4.2 * max(0, u - .28) * D
        for o, x, y, z, a, s in B: k = smooth(u, a, a + .20); o.location = (x + s * 7.0 * k, y + 1.2 * k, lerp(z, .8 + .35 * z, k)); o.rotation_euler = (x, k * 5 * s + x, k * 2)
        for o, p in zip(L, ps): o.location = (p[0], p[1] + v, at(f, p[0], p[1] + v) + .06 * abs(math.sin(t * 7 + p[1])) * (v > 0))
        for (q, ga), x, y in H + ml: q.location = (x, y + v, at(f, x, y + v)); ga(t, 1.3 if v else .05)
        for b, (x, y) in zip(bn, ((-2.0, 3.4), (2.0, 3.0), (0, -2))): b(t, (x, y + v, .3))
        du.update(t, 1 - smooth(u, .5, .8)); cam(u, (-1.6, -6.0, 2.0), (.8, -3.0 + .0, 4.4), (0, 14, 3.6), (0, 24, 4.5), (23, 23), (.04, -.03), .012 + .03 * (u < .34), t)
    return up


@shot
def l03o(D):
    mood("night", dens=.010, sun=.6); ground(mat("pave", (.36, .33, .33), (.22, .20, .22), .6, 0, .8, .6), 80, 90, .03); m = RKB(); hf = lambda x, y: np.clip((np.abs(x) - 3.6) / 2.2, 0, 1) ** .5 * (26 + 14 * (fbm(x, y, 3, 5, .12, True) - .5))  # noqa: E731
    terrain(hf, (-26, 26), (12.6, 40), (120, 70), m); arch_wall(12, 15, 5.6, 9.6, 1.6, 12, .95, .55, 5, stone()); g, op = arch_door(5.6, 9.4); g.location = (0, 11.7, 0); gl = light("AREA", (0, 19, 5), 0, (1, .80, .48), 5, target=(0, 0, 1)); sk = obj(boxes([((0, 24, 7), (16, .2, 16))], 0), glow("mrn", (1, .74, .40), 3.2)); p = person("civil", (0, 3.6, 0), UP, 2); light("AREA", (-4, -3, 7), 260, (.50, .64, 1), 2, target=(0, 6, 2)); sh = [shaft((x, 18, 9), (x * .5, 2, .2), .7, 2.4, (1, .78, .45), .8, .10) for x in (-1.6, 0, 1.6)]; mo = motes(((-3, 3), (0, 11), (.3, 6)), 120, .016); dp = dust(16, lambda r: (r.uniform(-2.5, 2.5), 10.8, .1), start=D * .34, life=2.4, size=.8, rise=.3, c=(.85, .62, .4)); [person("frank", (s * 3.3, 10.4, 0), UP + s * .9, i) for i, s in enumerate((-1, 1))]
    def up(t, u):
        k = smooth(u, .36, .86); op(1.75 * k); gl.data.energy = 5200 * k + 60; sk.hide_render = k < .01; [setattr(s, "hide_render", k < .25) for s in sh]; mo.update(t); dp.update(t, k); p.location.y = 3.6 + 1.0 * smooth(u, .66, 1); cam(u, (-1.1, -2.4, 1.3), (.3, -4.6, 2.9), (0, 9, 4.2), (0, 11, 4.0), (22, 23), (.03, 0), .004, t)
    return up


if __name__ == "__main__":
    FPS.update(l03e=25)
    lcli()
