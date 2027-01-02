# -*- coding: utf-8 -*-
"""لقطات l02: صلاح الدين وفاكهة خصمه. لا يظهر أي من الملكين: خيام وتيجان وسلال ورسل من الخلف."""
from kit import *  # noqa: F403
from izz import gatewall, UP  # noqa: E402

YEL, RED = (.92, .68, .12), (.56, .06, .05)
SND = lambda: mat("coast", (.78, .62, .42), (.62, .47, .30), 1, 0, .7, .6)  # noqa: E731


def camp(x0, y0, c, n=16, seed=2, w=26, d=26, lit=False, clear=0):
    r = random.Random(seed); P = []
    for _ in range(n * 9):
        if len(P) >= n: break
        x, y = x0 + r.uniform(-w / 2, w / 2), y0 + r.uniform(-d / 2, d / 2)
        if any(math.hypot(x - a, y - b) < 6 for a, b in P) or abs(x - x0) < clear: continue
        P.append((x, y)); q = r.uniform(1.9, 2.7); tent((x, y, 0), c if len(P) % 3 else tuple(min(1, v * .8 + .16) for v in c), q, q * 1.25, len(P), lit and len(P) % 3 == 0)
    return [banner((x + 2.6, y - 1, 0), c, 5.2, 1.7, 1.0, i) for i, (x, y) in enumerate(P[:5])]


def arrows(area, n=26, seed=5):
    r = random.Random(seed)
    for _ in range(n):
        g = empty("arw", None, (r.uniform(*area[0]), r.uniform(*area[1]), -.05)); g.rotation_euler = (r.uniform(-.6, .6), r.uniform(.15, .7), r.random() * 6); obj(K._M("ars", lambda: tube([(0, 0, 0), (0, 0, .85)], .012, 6, "ars")), wood(), parent=g); [obj(K._M("arf", lambda: mesh_from([(0, 0, .62), (.06, 0, .68), (.06, 0, .86), (0, 0, .82)], [(0, 1, 2, 3)], "arf")), cloth((.85, .80, .72), "arf"), rot=(0, 0, a), parent=g) for a in (0, 2.1, 4.2)]


@shot
def l02a(D):
    mood("dusk", dens=.006, rot=(62, 0, -50), sun=5); ground(SND(), 300, 140, .14); bn = camp(-15, 16, YEL, 9, 2, 16, 34) + camp(16, 18, RED, 9, 3, 16, 34); arrows(((-5, 5), (-2, 24)), 46); [shield(None, (x, y, .12), (.3, .5, x), .38, c) for x, y, c in ((-2.4, 3, RED), (2.7, 7, (.7, .5, .1)), (-3, 11, (.3, .3, .3)))]; g, ga = beast("mule", (0, 0, 0), UP); bk = basket(None, (0, 0, 0), .95, 3); m = person("civil", (1, 0, 0), UP, 2); light("AREA", (-3, -2, 4), 190, (1, .82, .58), 1.5, target=(0, 4, 1)); mist = Swarm(18, "smoke", lambda r: (r.uniform(-.3, .3), r.uniform(-.3, .3), .5), 1.5, .12, .22, .05, 4, color=(.86, .94, 1)); du = dust(9, lambda r: (r.uniform(-.5, .5), 0, .05), life=1.4, size=.35, c=(.9, .65, .42))
    obj(boxes([((0, 0, 0), (.9, .9, .06))], .02, "pl"), cloth(RED, "plc"), (0, 0, 1.30), parent=g)
    def up(t, u):
        y = .5 + 1.5 * t; g.location = (0, y, 0); ga(t, .95); bk.location = (0, y - .1, 1.20 + .02 * math.sin(t * 12)); bk.rotation_euler = (.03 * math.sin(t * 6), .04 * math.sin(t * 6 + 1), .4 + .1 * u); m.location = (.95, y + .9, .03 * abs(math.sin(t * 5))); [b(t) for b in bn]; mist.update(t, 1, (0, y - .1, 1.25)); du.update(t, 1, (0, y, 0))
        cam(u, (.5, y - 1.45, 2.25), (-1.7, y - 4.3, 2.55), (0, y, 1.72), (.15, y + 3, 1.5), (25, 24), (.06, -.02), .01, t)
    return up


@shot
def l02b(D):
    mood("noon", dens=.006, rot=(40, 0, 24)); ground(mat("pave", (.60, .47, .33), (.46, .34, .23), .95, 0, .8, .5), 60, 90, .02); arch_wall(14, 9, 2.6, 4.2, 1.2, 2.6, .9, .5, 5); g, op = arch_door(2.6, 4.1); g.location = (0, 2.45, 0); obj(boxes([((0, .6, .08), (5.2, 3.4, .16)), ((0, .9, .22), (4.2, 2.6, .16))], .02, "stp"), stone()); light("AREA", (-3, -3, 4), 150, (1, .86, .66), 1.5, target=(0, .5, .5)); B = []; XY = [(0, .25), (-1.02, .62), (1.02, .60), (-.52, 1.25), (.55, 1.28)]; T = [D * a for a in (.06, .22, .38, .52, .64)]
    for i, (x, y) in enumerate(XY): B.append((basket(None, (x, y, .3), .86, i), x, y, T[i]))
    ms = [Swarm(12, "smoke", lambda r, x=x, y=y: (x + r.uniform(-.4, .4), y + r.uniform(-.3, .3), .75), 1.9, .15, .12, .10, i, color=(.88, .95, 1)) for i, (x, y) in enumerate(XY)]; du = [dust(12, lambda r, x=x, y=y: (x + r.uniform(-.4, .4), y - .3, .32), start=a, life=.9, size=.22, rise=.2, spread=.9, once=True) for (x, y), a in zip(XY, T)]
    def up(t, u):
        for (b, x, y, a), m, d in zip(B, ms, du):
            e = (t - a + .26) / .26; k = clamp(e); b.location.z = .30 + 2.6 * (1 - k * k) + (.07 * math.exp(-(t - a) * 9) * abs(math.sin((t - a) * 22)) if t > a else 0); b.scale = tuple(.86 * v for v in ((1, 1, 1) if t < a else (1 + .07 * math.exp(-(t - a) * 9), 1 + .07 * math.exp(-(t - a) * 9), 1 - .12 * math.exp(-(t - a) * 9)))); [setattr(o, "hide_render", e <= 0) for o in b.children_recursive]; m.update(t, 1 if t > a else 0); d.update(t)
        q = max([math.exp(-(t - a) * 10) for a in T if t >= a], default=0); cam(u, (.8, -2.0, 1.35), (-.7, -3.0, 1.9), (0, .5, .55), (0, 1.2, .85), 25, (-.04, .03), .004 + .03 * q, t)
    return up


@shot
def l02c(D):
    mood("dusk", dens=.0045, rot=(60, 0, 20)); ground(SND(), 300, 140, .18); bn = camp(-2, 24, YEL, 15, 2, 34, 26, True, 3.5); big = tent((0, 17, 0), YEL, 5.2, 6.6, 0, True); b0 = banner((-6.4, 15, 0), YEL, 9, 3.0, 1.8, 9); gd = [person("soldier", (x, 11.2, 0), UP, i) for i, x in enumerate((-2.2, 2.2))]; cr = empty("fort", None, (0, 0, 0))
    o, _ = stone_wall(44, 9, 2, 1.5, .75, 5, True, (0, 4.6, 6)); o.rotation_euler = (0, 0, UP); o.location = (0, -26, 0); [tower((x, -26, 0), 3.2, 13, i) for i, x in enumerate((-9, 9, 21, -21))]; fr = [banner((x, -26, 12.5), RED, 5, 3, 1.8, 20 + i) for i, x in enumerate((-9, 9))]; tr = torches([(-5, -22.5, 0), (5, -22.5, 0)], 3, 500, .6); c = crown(None, (0, -14, 2.1), k=3.6); pd = obj(lathe([(.8, 0), (.75, .2), (.5, .35), (.48, 1.8), (.75, 2.0), (.75, 2.1)], 28, "pd2"), stone(), (0, -14, 0)); light("AREA", (2, -9, 5), 420, (1, .72, .4), 1, target=(0, -15, 2.3)); light("AREA", (-3, 8, 6), 600, (1, .8, .5), 2, target=(0, 17, 2)); arrows(((-7, 7), (-11, 9)), 30)
    def up(t, u):
        [b(t) for b in bn + [b0] + fr]; tr(t); c.rotation_euler.z = t * .5; k = smooth(u, .40, .60); a = lerp(0, math.pi, k); m = lerp(0, 1, smooth(u, 0, .4)); e = smooth(u, .6, 1); p = (lerp(-1.2, 1.0, m), lerp(-1.5, 1.5, m) + lerp(0, -8.0, e) * 1, lerp(2.0, 2.4, m) + .1 * e); d = Vector((math.sin(a), math.cos(a), lerp(.14, .05, k))); look(p, Vector(p) + d * 10, lerp(23, 25, k), .25 * math.sin(k * math.pi), shake=.01, t=t)
    return up


@shot
def l02d(D):
    mood("dawn", dens=.0016, rot=(58, 0, 46)); hf = lambda x, y: np.clip((x - 6 - 7 * np.sin(y * .03)) / 30, -1, 1) * 3.2 + 16 * np.clip((x - 70) / 70, 0, 1) * fbm(x, y, 4, 4, .03, True) + .8 * fbm(x, y, 8, 3, .06)  # noqa: E731
    terrain(hf, (-30, 210), (-90, 260), (170, 190), mat("coastal", (.74, .60, .40), (.44, .42, .22), 1, 0, .05, .4, detail=8), True); s = sea(-90, 260, (-230, 26), (120, 150), 1.0, .55, water((.04, .26, .34))); z = lambda x, y: at(hf, x, y)  # noqa: E731
    town(((22, 52), (30, 62)), 60, 4, hf, size=(3.5, 6), h=(3, 6), lit=.05)
    for x0, y0, L, ry in ((20, 46, 36, 0), (54, 46, 36, 0), (37, 28, 34, UP), (37, 64, 34, UP)): o, _ = stone_wall(L, 7, 1.8, 1.8, .9, int(x0), True); o.rotation_euler = (0, 0, ry); o.location = (x0, y0, 2.0)
    [tower((x, y, 2), 2.6, 9.5, i) for i, (x, y) in enumerate(((20, 28), (54, 28), (20, 64), (54, 64)))]; r = random.Random(3); bn = []
    for i in range(34): x, y = r.uniform(34, 66), r.uniform(-22, 16); tent((x, y, z(x, y)), YEL, 1.9, 2.4, i)
    for i in range(4): x, y = 38 + 8 * i, -8 + 5 * (i % 2); bn.append(banner((x, y, z(x, y)), YEL, 6, 2.6, 1.6, i))
    bt = [boat((-12 - 13 * (i % 3), 10 + 19 * i, .6), 1.7, (.88, .80, .68) if i % 2 else (.70, .16, .12), i, R(70)) for i in range(6)]; sm = [Swarm(13, "smoke", lambda q, x=x, y=y: (x, y, 6), 6, 2.0, 2.4, .5, i, color=(.30, .27, .27), wind=(.5, .2, 0)) for i, (x, y) in enumerate(((30, 44), (45, 56)))]; bi = bird_flock(9, 3, .8, (.96, .95, .92))
    def up(t, u):
        s(t); [b(t) for b in bn]; [m.update(t + 5) for m in sm]
        for i, b in enumerate(bt): b.location.z = .75 + .25 * math.sin(t * 1.4 + i); b.rotation_euler.x = .07 * math.sin(t * 1.2 + i * 2)
        bi(t, lambda i, t: ((-6 + 3 * (i % 4) + 3 * t, -18 + 3.2 * i + 5 * t, 19 + (i % 3)), (.4, 1, 0))); cam(u, (-20, -46, 27), (4, -26, 17), (24, 22, 0), (37, 42, 3), 25, (.07, -.02), t=t)
    return up


@shot
def l02e(D):
    mood("room", dens=.02); room(7.5, 7, 5, (2.3, 3.0, .9, 1.7)); wn = light("AREA", (3.4, 5.2, 4.6), 500, (.50, .66, 1), .8, target=(.4, .5, .6)); rd = cloth(RED, "redv"); ln = cloth((.86, .80, .70), "linen")
    b = empty("bed", None, (-.1, 1.2, 0)); obj(boxes([((0, 0, .35), (2.3, 3.0, .3))] + [((x, y, 1.6), (.13, .13, 3.2)) for x in (-1.1, 1.1) for y in (-1.45, 1.45)] + [((0, 1.45, 1.1), (2.3, .1, 1.4)), ((0, 0, 3.2), (2.5, 3.2, .12))], .03, "bedf"), wood(), parent=b); obj(boxes([((0, .05, .64), (2.1, 2.8, .30))], .13, "matt"), ln, parent=b); obj(boxes([((0, 1.05, .86), (1.3, .5, .24))], .10, "pilw"), ln, parent=b); obj(boxes([((.05, -.55, .80), (2.14, 1.7, .10))], .05, "blnk"), rd, parent=b); cv = []
    for s in (-1, 1):
        for y0 in (-1.45,):
            v = []; f = []; n = 18
            for i in range(n + 1):
                for z in (3.14, 1.9, .9, .12): q = i / n; w = lerp(.95, .30, 1 if z < 2.4 else .55); v.append((s * (1.1 - w * q), y0 + .07 * math.sin(q * 26), z))
            for i in range(n): f += [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for j in range(3)]
            obj(mesh_from(v, f, "curt%d" % s, True), rd, parent=b)
    table(.9, .7, .85, (-1.95, -.55, 0)); c = crown(None, (-1.98, -.5, .86), (0, .0, .3), 1.05); obj(lathe([(.16, 0), (.15, .03), (.03, .05), (.025, .22), (.07, .24), (.035, .25), (.035, .42)], 18, "cdl"), brass(), (1.75, -1.35, .85)); table(.6, .6, .85, (1.75, -1.35, 0)); fl = candle(); P = (1.75, -1.35, 1.29); L = light("POINT", (1.72, -1.55, 1.5), 85, (1, .52, .20), .07); lw = light("AREA", (-2.6, -2.4, 3.2), 45, (1, .74, .5), .8, target=(-1.9, -.5, 1)); sm = Swarm(14, "smoke", lambda r: (0, 0, .04), 1.8, .055, .55, .04, 6, color=(.6, .6, .62)); mo = motes(((-2.5, 2.5), (-2, 2), (.5, 3.5)))
    cup = obj(lathe([(.05, 0), (.075, .02), (.085, .10), (.095, .14)], 18, "cup"), brass(), (-1.70, -.72, .85)); T = .60
    def up(t, u):
        k = 1 - smooth(u, T, T + .07); g = smooth(u, .3, T); fl(t, P, .5 * g * math.sin(t * 7), max(.001, k * (1 - .4 * g * abs(math.sin(t * 11)))), .17 * max(.01, k)); L.data.energy = 85 * k * (1 + .15 * wob(t, 2, 7) - .35 * g * abs(math.sin(t * 11))); wn.data.energy = 500 + 500 * (1 - k); sm.update(t, 1 - k, P); mo.update(t); cam(u, (-1.9, -2.5, 1.20), (-.6, -3.35, 1.75), (-1.7, .4, 1.0), (-.35, .6, 1.05), 21, (-.03, .03), .004, t)
    return up


@shot
def l02f(D):
    sky((.012, .03, .05), (.02, .07, .09), power=.6); fog((.01, .03, .04), 0); light("AREA", (-2.5, -2.5, 3.5), 210, (1, .84, .60), 1, target=(0, 0, 0)); light("AREA", (2.4, 2.2, 1.5), 330, (.40, .75, 1), 1.2, target=(0, 0, 0)); light("AREA", (-2, 2.5, -1), 190, (1, .5, .25), 1, target=(0, 0, 0)); r = random.Random(4); I = []
    KD = ("pear", "peach", "ice"); T = [D * a for a in (.04, .36, .64)]
    for i in range(36):
        kd = KD[i % 3]; a = i * 2.4; q = .25 + .9 * math.sqrt(i / 36); o = fruit(kd, None, rot=(0, 0, i * .1), k=1.9 if i > 2 else 4.2) if kd != "ice" else icecube(None, k=.30 if i > 2 else .78); I.append((o, kd, i, a, q, r.uniform(-1.2, 1.2), r.uniform(.6, 1.6)))
    dr = [Swarm(40, "drop", lambda s: (0, 0, 0), 1.0, .020, 0, 0, 3 + i, gravity=3.5, start=x, once=True, vel=lambda s: (s.uniform(-2, 2), s.uniform(-1.6, .6), s.uniform(-.6, 2.4))) for i, x in enumerate(T)]; mist = Swarm(16, "smoke", lambda s: (s.uniform(-.6, .6), s.uniform(-.2, .5), -.3), 2, .28, .3, .2, 8, color=(.55, .75, .88))
    def up(t, u):
        for o, kd, i, a, q, z, w in I:
            n = KD.index(kd)
            if i < 3:       # البطل: كمثرى ثم خوخة ثم ثلج، كل واحدة مع كلمتها
                e = t - T[n]; k = pop(e, -.05, .28); out = smooth(t, T[n + 1] - .05, T[n + 1] + .25) if n < 2 else 0; o.location = (-2.2 * out + .03 * math.sin(t), -.2 - .5 * out, -.12 + .04 * math.sin(t * 2) + 1.2 * out - (.15 if kd == "pear" else 0)); o.scale = (max(.001, k * (1 - .7 * out) * (4.2 if kd != "ice" else .78)),) * 3; o.rotation_euler = (.25 + .2 * math.sin(t), t * .8, t * 1.3)
            else:
                b = a + t * .5; o.location = (1.35 * q * math.cos(b), .9 + 1.1 * q * math.sin(b), ((z + 2.6 + t * .35 * w) % 5.2) - 2.6); o.rotation_euler = (t * w, t * w * .7, i)
        [d.update(t) for d in dr]; mist.update(t, smooth(t, T[2], T[2] + .3)); cam(u, (.25, -3.4, .25), (-.2, -3.0, -.1), (0, 0, 0), (0, 0, 0), 27, (.06, -.05), t=t)
    return up


@shot
def l02g(D):
    mood("noon", dens=.007, rot=(24, 0, -20), sun=6); hf = lambda x, y: 1.2 * np.sin(x * .05 + 1) * np.cos(y * .04) + .5 * fbm(x, y, 3, 3, .1)  # noqa: E731
    terrain(hf, (-120, 120), (-30, 220), (150, 170), SND(), True); gatewall(0, 5, 6.5); g, ga = beast("horse", (0, 0, 0), UP, (.24, .13, .07), ("frank", 2), 1); camp(0, 92, YEL, 16, 5, 60, 24); bn = [banner((x, 74, 0), YEL, 9, 4, 2.4, i) for i, x in enumerate((-9, 8))]; sunball((-6, 200, 92), 8, (1, .90, .62), 9); du = dust(12, lambda r: (r.uniform(-.6, .6), -.9, .1), life=1.4, size=.8, rise=.7, c=(.95, .78, .55)); w = banner((0, 0, 0), (.95, .93, .88), 2.9, 1.1, .7, 4, facing=-UP); hz = Swarm(26, "smoke", lambda r: (r.uniform(-40, 40), r.uniform(45, 65), .5), 6, 5, .3, 1, 5, color=(1, .86, .62)); light("AREA", (2, -6, 4), 260, (1, .8, .6), 2, target=(0, 2, 1.5))
    def up(t, u):
        y = -3 + 5.2 * t; z = at(hf, 0, y); g.location = (0, y, z); ga(t, 1.6, .85); du.update(t, 1, (0, y, z)); [b(t) for b in bn]; w(t, (.42, y + .1, z + 1.0)); hz.update(t, .5); cam(u, (-.7, y - 4.0, 1.4), (1.5, y - 7.5, 3.6), (0, y + 4, 2.4), (0, y + 14, 2.6), 24, (.03, -.02), .03, t)
    return up


@shot
def l02h(D):
    mood("dusk", dens=.0055, rot=(66, 0, -72)); ground(SND(), 300, 140, .18); camp(-26, 34, YEL, 10, 2, 20, 50); o, _ = stone_wall(60, 9, 2, 1.6, .8, 5, True, (0, 4.6, 6)); o.rotation_euler = (0, 0, UP); o.location = (10, 62, 0); [tower((10 + x, 62, 0), 3.4, 13, i) for i, x in enumerate((-9, 9, 26, -26))]; fr = [banner((10 + x, 62, 12.6), RED, 5, 3, 1.8, i) for i, x in enumerate((-9, 9))]; C_ = []
    for i in range(7): g, ga = beast("mule" if i % 3 else "camel", (0, 0, 0), UP, load="baskets", i=i); m = person("civil", (0, 0, 0), UP, i); C_.append((g, ga, m, -8 + 5.0 * i))
    du = dust(22, lambda r: (r.uniform(-1, 1), r.uniform(-8, 28), .1), life=2.2, size=.7, rise=.4, c=(.95, .68, .44)); light("AREA", (-5, -6, 6), 300, (1, .8, .55), 2, target=(0, 2, 1)); px = lambda y: 2.2 * math.sin(y * .07) + 10 * smooth(y, 15, 60)  # noqa: E731
    def up(t, u):
        for g, ga, m, y0 in C_: y = y0 + 1.7 * t; a = (px(y + .5) - px(y - .5)); g.location = (px(y), y, 0); g.rotation_euler.z = UP - a; ga(t, .95); m.location = (px(y) + 1.15, y + .7, .04 * abs(math.sin(t * 5 + y0))); m.rotation_euler.z = UP - a
        du.update(t, 1, (px(4), 1.7 * t, 0)); [b(t) for b in fr]; y = 1.7 * t; cam(u, (2.9, y - 11.4, 1.5), (-5.5, y - 13, 6.8), (0, y - 4, 1.2), (3.5, y + 14, 1.5), 25, (-.04, .03), .012, t)
    return up


@shot
def l02i(D):
    mood("night", dens=.005, sun=2.6); hf = lambda x, y: 1.4 * np.sin(x * .08 + 1) * np.cos(y * .06) + .5 * fbm(x, y, 3, 3, .1)  # noqa: E731
    terrain(hf, (-90, 90), (-90, 120), (150, 170), SND(), True); camp(0, -36, YEL, 15, 2, 46, 20, True); o, _ = stone_wall(60, 9, 2, 1.6, .8, 5, True, (0, 4.6, 6)); o.rotation_euler = (0, 0, UP); o.location = (0, 42, 0); [tower((x, 42, 0), 3.4, 13, i) for i, x in enumerate((-9, 9, 26, -26))]; town(((-28, 28), (46, 80)), 50, 3, size=(4, 7), h=(5, 9), lit=.35); px = lambda y, s: 5 * math.sin(y * .06) + s * 2.2  # noqa: E731
    def road(): r = random.Random(3); return [obj(boxes([((px(y, 0) + r.uniform(-2.6, 2.6), y, at(hf, px(y, 0), y) + .04), (r.uniform(.3, .9), r.uniform(.3, .9), .08))], .02), mat("peb", (.62, .50, .36), (.45, .35, .25), 1)) for y in np.arange(-25, 40, .55)]
    road(); H = []
    for i in range(6): s = 1 if i % 2 else -1; g, ga = beast("horse", (0, 0, 0), UP * s, [(.30, .16, .08), (.74, .68, .60)][i % 2], ("civil" if s > 0 else "frank", i), i); l = light("POINT", (0, 0, 2), 300, (1, .55, .2) if s > 0 else (.45, .70, 1), .15); b = obj(K._M("lamp", lambda: ball(.20, 12, "lamp")), glow("lp%d" % (s > 0), (1, .62, .22) if s > 0 else (.45, .75, 1), 9)); H.append((g, ga, l, b, s, i, dust(8, lambda r: (r.uniform(-.5, .5), 0, .1), life=1.1, size=.55, rise=.5, c=(.45, .42, .46), seed=i)))
    def up(t, u):
        for g, ga, l, b, s, i, d in H:
            y = s * (-34 + 11 * t + ((i // 2) - 1) * 15 + 6); x = px(y, .75 * s); z = at(hf, x, y); dx = px(y + .5, 0) - px(y - .5, 0); g.location = (x, y, z); g.rotation_euler.z = s * UP - dx; ga(t, 1.8); l.location = (x + .6, y + s * .8, z + 2.3); b.location = (x + .55, y + s * .7, z + 2.0); d.update(t, 1, (x, y - s, z))
        cam(u, (13, -30, 21), (-9, -22, 15), (0, -4, 0), (0, 6, 0), 25, (-.10, .06), t=t)
    return up


@shot
def l02j(D):
    mood("room", dens=0); sky((.03, .04, .06), (.10, .07, .05), power=.6); ground(SND(), 60, 90, .05); b = basket(None, (0, 0, 0), 3.0, 3, full=False); light("AREA", (-3, -3, 6), 420, (1, .82, .56), 1.5, target=(0, 0, 1)); light("AREA", (3, 3, 4), 200, (.45, .65, 1), 1.5, target=(0, 0, 1)); r = random.Random(6); F = []
    for i in range(46):
        a = i * 2.4; q = 1.16 * math.sqrt((i % 23 + .5) / 23); ly = i // 23; o = icecube(None, k=.46) if i % 4 == 1 else fruit("pear" if i % 2 else "peach", k=3.1); F.append((o, Vector((q * math.cos(a), q * math.sin(a), 1.42 - .34 * ly)), a, [r.uniform(-.6, .6), r.uniform(-.6, .6), r.random() * 6]))
    s = scroll(None, (0, 0, .34), (.1, 0, .5), 2.0); gl = light("POINT", (0, 0, 1.0), 0, (1, .60, .18), .2); ht = obj(ball(.5, 20, "halo"), glow("halo", (1, .55, .15), .7, .35, soft=True), (0, 0, .36), scale=(1.8, 1.8, .5))
    def up(t, u):
        k = smooth(u, .28, .72)
        for o, p, a, ro in F: d = Vector((math.cos(a), math.sin(a), 0)); w = k * (1.15 - p.xy.length * .5); o.location = p + d * w * 1.35 + Vector((0, 0, w * .8)); o.rotation_euler = (ro[0] + w * 2, ro[1], ro[2])
        gl.data.energy = 130 * k * (1 + .1 * wob(t, 1, 6)); s.location.z = .30 + .30 * k; s.rotation_euler = (.1, .0, .5 + .35 * u); ht.hide_render = k < .05; cam(u, (1.9, -3.9, 4.6), (.15, -.95, 2.35), (0, 0, 1.2), (0, 0, .55), (26, 24), (-.12, .25), t=t)
    return up


@shot
def l02k(D):
    mood("room", dens=.018); gr = ground(mat("pave", (.50, .40, .30), (.36, .27, .19), .95, 0, .8, .5), 60, 90, .02); m = stone(); arch_wall(12, 7.5, 3.0, 4.6, 1.0, -1.6, .8, .45, 5); [arch_wall(12, 7.5, 2.6, 4.0, 1.0, 9, .8, .45, 6)]
    for s in (-1, 1): o, _ = stone_wall(14, 7.5, .8, .9, .45, 7 + s, False); o.location = (s * 4.6, 4, 0); obj(boxes([((s * 5.1, 4, 3.8), (.4, 15, 8))], 0), m)
    light("AREA", (0, -7, 6), 2600, (1, .80, .52), 2, target=(0, 4, .5)); tr = torches([(-3.6, 7.5, 0), (3.6, 7.5, 0)], 2.4, 120, .35); p = person("civil", (.2, 2.6, 0), UP, 2); bk = basket(None, (.2, 3.5, 0), .9, 2); G = [person("frank", (x, y, 0), a, i) for i, (x, y, a) in enumerate(((-1.9, 5.6, 0), (2.0, 6.0, math.pi), (-.9, 8.2, -UP)))]; [spear(None, (x + d, y, 0), (0, 0, 0), 2.5) for x, y, d in ((-1.9, 5.6, .35), (2.0, 6.0, -.35))]; hs = [beast("horse", (2.3, 3.6 + 0 * i, 0), R(165), [(.28, .15, .08)][i], i=i) for i in range(1)]
    rk = obj(boxes([((-3.9, 1.6, 1.1), (.12, 2.6, .12)), ((-3.9, 1.6, .5), (.12, 2.6, .12)), ((-3.9, .4, .6), (.12, .12, 1.2)), ((-3.9, 2.8, .6), (.12, .12, 1.2))], .02), wood()); [spear(None, (-3.75, .7 + .4 * i, 0), (0, -.14, 0), 2.3) for i in (0, 3, 5)]; mo = motes(((-3, 3), (-1, 7), (.3, 4)), 80, .014); ey = glow("look", (1, .74, .24), 2.2, .8, by_object=True); MK = [obj(torus(.5, .022, 36, 6, "mk"), ey, q, ro, scale=.001) for q, ro in (((-1.9, 5.3, 1.2), (UP, 0, 0)), ((1.6, 3.2, 1.35), (UP, 0, 0)), ((-.9, 7.8, 1.2), (UP, 0, 0)))]
    def up(t, u):
        tr(t); mo.update(t); k = smooth(u, .05, .35); p.location.y = lerp(.4, 2.6, k); p.location.z = .04 * abs(math.sin(t * 5)) * (1 - smooth(u, .3, .36)); bk.location = (.2, lerp(1.0, 3.35, k), lerp(.85, 0, smooth(u, .32, .45))); p.rotation_euler.z = UP + .55 * math.sin(smooth(u, .45, .95) * TAU); [ga(t, .3, .05) for _, ga in hs]
        for i, o in enumerate(MK): q = pop(u, .46 + .13 * i, .56 + .13 * i); o.scale = (max(.001, q * (1.7 if i < 2 else 1.5) * (1 + .03 * math.sin(t * 6))),) * 3; o.color = (1, .74, .24, 1)
        cam(u, (1.0, -4.6, 1.3), (-.5, -2.7, 2.2), (0, 3, 1.4), (0, 4.4, 1.35), 22, (.03, -.03), .006, t)
    return up


@shot
def l02l(D):
    mood("room", dens=.008); table(4.6, 5.4, .9, (0, 0, 0)); light("AREA", (-2.5, -2.6, 5), 380, (1, .80, .52), 1, target=(0, 0, .9)); light("AREA", (3.4, 3, 4), 220, (.42, .62, 1), 1.5, target=(0, 0, .9)); hf = lambda x, y: .90 + .14 * np.clip((np.abs(x) - 1.3) / 1, 0, 1) * (1 + fbm(x, y, 4, 4, 1.6, True)) + .05 * fbm(x, y, 6, 3, 2)  # noqa: E731
    obj(boxes([((0, 0, .93), (4.5, 5.3, .05))], .01), SND()); terrain(hf, (-2.2, 2.2), (-2.6, 2.6), (70, 80), SND(), True); W = empty("mini", None, (0, .55, .95)); W.scale = (.095,) * 3
    for x0, y0, L, ry in ((-9, 0, 18, 0), (9, 0, 18, 0), (0, 9, 18, UP), (0, -9, 18, UP)): o, _ = stone_wall(L, 3.4, 1.0, 1.2, .6, int(x0 + 20), True, (0, 3, 2.6) if y0 < 0 else None, parent=W); o.rotation_euler = (0, 0, ry); o.location = (x0, y0, 0)
    [tower((x, y, 0), 1.7, 5, i, W) for i, (x, y) in enumerate(((-9, -9), (9, -9), (-9, 9), (9, 9)))]; wm = mat("piece", (.48, .11, .06), (.34, .07, .04), .5, 0, 5, .2)
    def kn(): return lathe([(.075, 0), (.08, .02), (.05, .05), (.035, .13), (.05, .16), (.028, .19), (.045, .235), (.022, .28), (.004, .30)], 18, "pawn")
    r = random.Random(3); P = []
    for i in range(30): x, y = -.68 + .272 * (i % 6) + r.uniform(-.03, .03), .0 + .27 * (i // 6) + r.uniform(-.03, .03); P.append((obj(K._M("pawn", kn), wm), x, y, i, r.random()))
    keep = {8, 15, 20}; fl = candle(); c0 = (1.9, -1.9, 1.15); obj(lathe([(.10, .0), (.10, .05), (.035, .06), (.035, .22)], 14), brass(), (1.9, -1.9, .91)); L = light("POINT", (1.8, -1.9, 1.5), 18, (1, .5, .18), .05); rg = [obj(torus(.11, .010, 30, 6, "rgp"), glow("rgp", (1, .66, .18), 4), scale=.001) for _ in keep]; mo = motes(((-2, 2), (-2, 2), (1, 2.6)))
    def up(t, u):
        n = 0
        for o, x, y, i, a in P:
            k = smooth(u, .18 + .30 * a, .34 + .30 * a) if i not in keep else 0; o.location = (x + k * (x * 1.2), y, .965 + 2.6 * k * k); o.rotation_euler = (k * 2, k * 3, i); o.hide_render = k > .98; s = 1.35 if i not in keep else 1.35 + .35 * pop(u, .62, .74); o.scale = (s,) * 3
            if i in keep: q = pop(u, .66 + .03 * n, .78 + .03 * n); rg[n].location = (x, y, .99); rg[n].scale = (max(.001, q * 1.25),) * 3; n += 1
        fl(t, (1.9, -1.9, 1.13), 0, 1, .10); mo.update(t); L.data.energy = 18 * (1 + .2 * wob(t, 1, 7)); cam(u, (1.1, -2.9, 2.7), (-.5, -1.75, 2.15), (0, .45, 1.0), (0, .55, 1.0), 27, (.05, -.04), .003, t)
    return up


@shot
def l02m(D):
    mood("dawn", dens=.0028, rot=(60, 0, 148), sun=5); hf = lambda x, y: .35 * np.sin(x * .4) * np.cos(y * .3) - 1.3 * np.clip((y - 6) / 7, 0, 1) + .25 * fbm(x, y, 3, 4, .4)  # noqa: E731
    terrain(hf, (-60, 60), (-12, 30), (160, 110), SND(), True); s = sea(6, 300, (-170, 170), (130, 130), .9, -.35, water((.05, .28, .34))); sunball((-7, 290, 25), 10, (1, .80, .5), 8); a = saber(None, 1.5); b = saber(None, 1.5); cl = clouds(9, ((-110, 110), (200, 260), (34, 80)), (9, 18), 6, (1, .74, .55)); bi = bird_flock(9, 5, .42, (.96, .95, .92)); light("AREA", (-3, -5, 4), 260, (1, .86, .66), 2, target=(0, 1, .8)); shield(None, (1.55, 1.1, .2), (.35, .15, 0), .5, RED); shield(None, (-1.6, 1.2, .2), (.3, -.2, 0), .5, YEL); ds = [dust(14, lambda r, x=x: (x, .6, .05), start=D * q, life=1.1, size=.28, rise=.6, spread=.8, once=True, c=(.9, .75, .55)) for x, q in ((-.45, .20), (.45, .36))]
    def up(t, u):
        for o, x, q, w in ((a, -.45, .20, .16), (b, .45, .36, -.16)): k = clamp((u - q + .10) / .10); v = math.exp(-max(0, u - q) * D * 5) * (u > q); o.location = (x, .6, 1.42 + 3.2 * (1 - k * k)); o.rotation_euler = (math.pi + .05 + .07 * v * math.sin(t * 38), w, 0 if w > 0 else math.pi)
        [d.update(t) for d in ds]; s(t); cl(t, 3 + 9 * u); bi(t, lambda i, t: ((-10 + 3.4 * t + 1.5 * (i % 5), 30 + 2 * (i % 3), 7 + .8 * (i % 4)), (1, .2, .05))); cam(u, (.9, -2.4, .95), (-.8, -4.4, 1.9), (0, .8, 1.1), (0, 4, 1.45), 24, (.05, -.02), .006, t)
    return up


@shot
def l02n(D):
    mood("dusk", dens=.0032, rot=(74, 0, 158), sun=4.6); s = sea(7, 300, (-170, 170), (130, 130), .8, -1.2, water((.07, .22, .30))); hf = lambda x, y: .5 * fbm(x, y, 3, 4, .3) - 2.4 * np.clip((y - 4) / 5, 0, 1)  # noqa: E731
    terrain(hf, (-40, 40), (-10, 20), (130, 90), SND(), True); rk = obj(ball(1, 14, "rk", .55), rock(), (0, .6, .25), scale=(1.5, 1.05, 1.0)); rk.data.polygons.foreach_set("use_smooth", [False] * len(rk.data.polygons)); obj(boxes([((0, .6, .66), (1.5, 1.1, .2))], .08), rock()); b = basket(None, (0, .5, .76), 1.0, 4); shield(None, (.80, 1.15, 1.02), (R(70), .1, .2), .56, YEL); g = saber(None, 1.45, (-.85, .95, 1.55), (math.pi, .22, math.pi)); sunball((9, 290, 24), 13, (1, .58, .24), 7); light("AREA", (-2.4, -3, 3), 200, (1, .80, .56), 1.2, target=(0, .5, 1)); cl = clouds(8, ((-110, 110), (200, 260), (34, 80)), (9, 18), 3, (1, .58, .36)); ms = Swarm(16, "smoke", lambda r: (r.uniform(-.4, .4), .5 + r.uniform(-.3, .3), 1.3), 2.2, .2, .22, .1, 5, color=(.9, .95, 1)); bi = bird_flock(7, 3, .4)
    def up(t, u):
        s(t); cl(t, 2); ms.update(t, .8); bi(t, lambda i, t: ((-9 + 2.8 * t + 1.7 * (i % 4), 30 + 2 * (i % 3), 9 + .9 * (i % 3)), (1, .2, .05))); cam(u, (-.6, -1.5, 1.75), (1.2, -3.7, 1.6), (0, .6, 1.2), (0, 2, 1.6), 24, (.04, -.01), .004, t)
    return up


if __name__ == "__main__":
    FPS.update(l02b=25, l02m=25)
    lcli()
