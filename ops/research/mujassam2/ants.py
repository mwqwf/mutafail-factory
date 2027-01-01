# -*- coding: utf-8 -*-
"""لقطات h03: نملة سليمان عليه السلام. لا يظهر أحد من الجيش ولا راكب: سيقان خيل وغبار ورايات بلا كتابة وطير.
ولا يظهر النبي بحال: خيمة خالية بضوء نهار عادي، بلا شعاع يرمز إليه. وحدة الطول هنا طول النملة تقريباً."""
from common import *  # noqa: F403


def ant(scale=1.0, c=(.20, .055, .025), c2=(.10, .025, .012), grain=False):
    """نملة مفصّلة وجهها +y. تعيد (المجموعة، مشي(t, سرعة، رفع الرأس، قرون))."""
    g = empty("ant"); g.scale = (scale,) * 3; m = mat("antm", c, c2, .30, .05, 6, .12, rand=.15); dk = mat("antd", (.06, .02, .012), (.03, .01, .01), .35)
    gs = obj(K._M("gaster", lambda: lathe([(.01, -.44), (.17, -.36), (.27, -.18), (.285, .02), (.22, .22), (.10, .34), (.03, .38)], 20, "gaster")), m, (0, -.62, .40), (-math.pi / 2 + .25, 0, 0), 1, g)
    for k in range(3):
        obj(torus((.235, .285, .235)[k], .012, 24, 5, "gr%d" % k), dk, (0, -.80 + .17 * k, .36 + .035 * k), (-math.pi / 2 + .25, 0, 0), 1, g)
    obj(ball(.065, 10, "pet"), m, (0, -.22, .36), (0, 0, 0), (1, .9, 1.5), g)
    obj(K._M("thorax", lambda: lathe([(.01, -.30), (.09, -.24), (.13, -.08), (.15, .08), (.13, .20), (.05, .28)], 16, "thorax")), m, (0, .06, .41), (-math.pi / 2 - .12, 0, 0), 1, g)
    h = empty("head", g, (0, .34, .46))
    obj(K._M("ahead", lambda: lathe([(.02, -.10), (.15, -.06), (.225, .08), (.215, .22), (.15, .34), (.05, .38)], 20, "ahead")), m, (0, 0, 0), (-math.pi / 2 - .35, 0, 0), (1, .82, 1), h)
    for s in (-1, 1):
        obj(ball(.062, 14, "aeye"), mat("aeye", (.015, .012, .012), (.01, .01, .01), .06, 0, bump=0), (s * .185, .13, .055), (0, 0, 0), (.6, 1, 1.15), h)
        obj(ball(.012, 8, "aeg"), glow("aeg", (1, .95, .85), 3), (s * .218, .155, .085), parent=h)
        obj(tube([(s * .09, .30, -.11), (s * .13, .40, -.15), (s * .07, .48, -.17), (s * .015, .48, -.17)], [.035, .032, .02, .006], 8, "mand"), dk, parent=h)
    an = []
    for s in (-1, 1):
        a = empty("anth", h, (s * .07, .27, .03)); obj(tube([(0, 0, 0), (s * .13, .13, .22)], [.018, .016], 7, "a1"), m, parent=a)
        b = empty("antb", a, (s * .13, .13, .22)); obj(tube([(0, 0, 0), (s * .05, .20, .03), (s * .07, .40, -.05)], [.014, .016, .026], 7, "a2"), m, parent=b); obj(ball(.028, 8, "atip"), m, (s * .07, .41, -.055), parent=b); an.append((a, b, s))
    lg = []
    for s in (-1, 1):
        for i, (y, fx, fy) in enumerate(((.17, .50, .40), (.05, .60, .02), (-.08, .54, -.48))):
            l = empty("leg", g, (s * .09, y, .36)); k = (s * fx * .48, fy * .50, .20); ft = (s * fx, fy, -.36)
            obj(tube([(0, 0, 0), k], [.030, .024], 7, "l1"), m, parent=l); obj(ball(.027, 8, "kn"), m, k, parent=l); obj(tube([k, (s * fx * .86, fy * .88, -.14), ft], [.022, .016, .010], 7, "l2"), m, parent=l); lg.append((l, s, (i + (s > 0)) % 2))
    gr = obj(ball(.15, 14, "grainb"), mat("grain", (.88, .66, .28), (.70, .48, .16), .6, 0, 3, .2), (0, .58, -.10), (0, .3, 0), (.8, 1.5, .8), h) if grain else None
    def walk(t, sp=1.0, lift=0.0, ante=1.0, turn=0.0, ph=0.0):
        f = t * 11 * sp + ph
        for l, s, q in lg:
            a = f + math.pi * q; l.rotation_euler = (0, -s * .16 * max(0, math.cos(a)) * min(1, sp), .30 * math.sin(a) * min(1, sp) * s)
        h.rotation_euler = (lift + .04 * math.sin(t * 2.1 + ph), 0, turn)
        for a, b, s in an:
            a.rotation_euler = (.30 * ante * math.sin(t * 5.1 + s + ph), 0, s * .28 * ante * math.sin(t * 3.7 + s * 2 + ph)); b.rotation_euler = (.35 * ante * math.sin(t * 6.3 + s * 1.5 + ph), 0, .2 * ante * math.sin(t * 4.4 + s))
        gs.rotation_euler.x = -math.pi / 2 + .25 + .03 * math.sin(f)
    return g, walk, h


def hoof_leg(k=1.0, seed=0, color=((.34, .19, .10), (.20, .11, .06))):
    """ساق حصان ضخمة: حافر وشعر رسغ ووظيف وركبة. أصلها أسفل الحافر."""
    g = empty("hoofleg"); g.scale = (k,) * 3; sk = mat("horse%d" % (seed % 2), *color, .75, 0, .8, .25)
    obj(K._M("hoof", lambda: lathe([(.01, 0), (2.0, 0), (2.05, .25), (1.85, 1.1), (1.55, 1.9), (1.3, 2.15)], 26, "hoof")), mat("hoofm", (.13, .105, .09), (.07, .055, .05), .45, 0, 1.0, .3, (1, 1, 5)), (0, .2, 0), (-.12, 0, 0), (1, 1.12, 1), g)
    obj(tube([(0, .1, 1.8), (0, -.35, 3.4), (0, -.25, 5.0), (0, 0, 9), (0, .15, 12.5), (0, .2, 14.5), (0, 0, 17), (0, -.3, 24), (0, -.6, 34), (0, -.6, 75)], [1.40, 1.12, 1.30, .95, 1.0, 1.40, 1.35, 2.1, 3.0, 3.6], 22, "hleg"), sk, parent=g)
    r = random.Random(seed); v, f = [], []
    for i in range(170):       # شعر الرسغ
        a = r.uniform(0, TAU); q = 1.28; p = Vector((q * math.cos(a), q * math.sin(a) - .1, r.uniform(2.1, 3.3))); d = Vector((math.cos(a) * .55, math.sin(a) * .55 - .25, -r.uniform(.6, 1.2))); w = Vector((-math.sin(a), math.cos(a), 0)) * .11; b = len(v); v += [p - w, p + w, p + d * .6 + w * .7, p + d]; f += [(b, b + 1, b + 2, b + 3)]
    obj(mesh_from(v, f, "fet"), mat("fet", (.12, .07, .04), (.06, .035, .02), .9), parent=g); return g


def valley(top=(.11, .32, .66), hor=(1.0, .80, .56), dens=.006, fogc=(.92, .74, .52), rot=(52, 0, -40), sun=5.2, grassy=True, seed=1, col=(1, .86, .64)):
    sky(top, hor, power=.95); fog(fogc, dens); light("SUN", (0, 0, 60), sun, col, .012, tuple(R(a) for a in rot))
    terrain(lambda x, y: .7 * (fbm(x, y, seed, 5, .10) - .5) * np.clip(np.hypot(x, y) / 9, .12, 1) + 30 * np.clip((y - 60) / 90, 0, 1) * fbm(x, y, 9, 5, .02, True) + 16 * np.clip((np.abs(x) - 45) / 60, 0, 1) * fbm(x, y, 9, 5, .03, True), (-140, 140), (-30, 190), (190, 190), mat("soil", (.62, .42, .22), (.42, .26, .13), 1, 0, .8, .8, detail=14), True)
    pebbles(((-14, 14), (-7, 22)), 420, 8 + seed, (.04, .34))
    if grassy:
        grass(((-26, 26), (5, 34)), 420, (1.5, 4.6), seed, (.34, .46, .12), avoid=lambda x, y: abs(x) < 4.5, width=.11)


def anthill(loc=(0, 0, 0), k=1.0, seed=0, doors=((0, -1, .9),)):
    """تل نمل: كومة حبيبات تراب وأبواب مظلمة. door=(زاوية x، اتجاه y، ارتفاع)."""
    g = empty("hill", None, loc); g.scale = (k,) * 3; r = random.Random(seed); so = mat("hillm", (.70, .46, .24), (.48, .29, .14), 1, 0, 2.0, 1.0)
    prof = [(5.2, -.15), (4.4, .30), (3.5, 1.0), (2.6, 1.9), (1.7, 2.8), (.95, 3.4), (.55, 3.55), (.34, 3.3), (.30, 2.6)]; obj(lathe(prof, 46, "hill%d" % seed, .09, seed), so, parent=g)
    it = []
    for _ in range(620):
        q = r.random() ** .8; z = 3.5 * q; R0 = np.interp(z, [p[1] for p in prof[:7]], [p[0] for p in prof[:7]]); a = r.uniform(0, TAU); s = r.uniform(.10, .30); it.append(((R0 * math.cos(a), R0 * math.sin(a), z), (s, s * r.uniform(.7, 1.2), s * .8), (r.random() * 3, r.random() * 3, r.random() * 3)))
    obj(boxes(it, .03, "crumb%d" % seed), so, parent=g); D = []
    for x, y, z in doors:
        R0 = np.interp(z, [p[1] for p in prof[:7]], [p[0] for p in prof[:7]]); a = math.atan2(y, x); p = Vector((R0 * math.cos(a), R0 * math.sin(a), z)); n = Vector((math.cos(a), math.sin(a), .62)).normalized(); ro = n.to_track_quat("Z", "Y").to_euler()
        obj(lathe([(.001, 0), (.56, 0)], 26, "door", cap=False), mat("hole", (.015, .008, .005), (.01, .005, .003), 1), p + n * .10, ro, 1, g); obj(torus(.60, .13, 26, 8, "dr"), so, p + n * .06, ro, 1, g); D.append(Vector(loc) + p * k)
    return g, D


def gallop(L, t, f=1.0, k=1.0, lift=5.0):
    """يحرّك سيقاناً [(ساق، موضع، طور)] بخطو ثقيل. تعيد قوة آخر ارتطام."""
    hit = 0
    for g, p, ph in L:
        a = (t * f + ph) % 1.0; up = math.sin(min(1, a / .55) * math.pi) if a < .55 else 0
        g.location = (p[0], p[1] - 2.2 * math.sin(a * TAU) * k, p[2] + lift * up * k); g.rotation_euler = (.35 * up * k, 0, 0); hit = max(hit, math.exp(-max(0, a - .55) * 9) * (a >= .55) * k)
    return hit


def bigdust(n, area, size=5, seed=1, color=(.86, .66, .42), **k):
    return Swarm(n, "smoke", lambda r: tuple(r.uniform(*a) for a in area), seed=seed, color=color, **{**dict(life=5, size=size, rise=1.4, spread=1.4), **k})


@shot
def h03a(D):
    valley(dens=.010); g, walk, h = ant(1.0); obj(ball(1, 22, "rockb"), stone(), (0, 0, .10), (.1, .2, 0), (1.15, 1.35, .62)); g.location = (0, 0, .66); g.rotation_euler = (0, 0, R(-78))
    L = [(hoof_leg(.95, i), (x, y, 0), ph) for i, (x, y, ph) in enumerate(((-6.5, 15, 0), (-1.2, 18, .45), (5.0, 15.5, .2), (10.5, 19, .7), (-12, 20, .55), (2.5, 26, .85)))]
    du = bigdust(34, ((-16, 16), (13, 30), (0, 2)), 3.6); ch = Swarm(50, "chunk", lambda r: (r.uniform(-9, 9), r.uniform(11, 16), .1), 1.2, .18, 0, 0, 5, gravity=12, vel=lambda r: (r.uniform(-3, 3), r.uniform(-6, 0), r.uniform(3, 8)), color=mat("soil"))
    def up(t, u):
        y = lerp(0, -5.5, u); q = gallop([(a, (p[0], p[1] + y, 0), ph) for a, p, ph in L], t, 1.15, 1, 4.2); walk(t, .0, .30 + .1 * u, 1.5, .1 * math.sin(t * 2)); du.update(t, 1, (0, y, 0)); ch.update(t, 1, (0, y, 0))
        c = smooth(u); look((lerp(-.9, .9, c), lerp(-3.0, -3.9, c), lerp(1.0, .85, c)), (0, 2, lerp(1.9, 2.5, c)), 23, lerp(-.05, .05, c), shake=.03 + .14 * q, t=t)
    return up


@shot
def h03b(D):
    valley(dens=.014, rot=(48, 0, 150), sun=4.5); g, walk, h = ant(1.0); g.location = (0, 0, .05); g.rotation_euler = (0, 0, math.pi + R(16)); light("AREA", (-3, -5, 3), 130, (1, .88, .7), 2, target=(0, 0, .5)); light("AREA", (4, -3, 2), 60, (.5, .75, 1), 1.5, target=(0, 0, .5))
    w = rings(6, (1, .78, .36), thick=.018); du = Swarm(50, "spark", lambda r: (r.uniform(-3, 3), r.uniform(-2, 4), r.uniform(0, 3)), 5, .010, .05, .2, 9)
    def up(t, u):
        k = smooth(u, .10, .22); walk(t, 0, .10 + .30 * k + .05 * k * math.sin(t * 9), 1.7, .14 * math.sin(t * 1.8)); du.update(t)
        w(t, (-.13, -.95, .62), (-.25, -1, .42), 3.2, .62, k * (1 - .6 * smooth(u, .7, .9)), 1.9); c = smooth(u); look((lerp(-1.3, .5, c), lerp(-2.5, -3.3, c), lerp(.45, .8, c)), (-.05, -.45, lerp(.60, .78, c)), 27, focus=(-.1, -.7, .5), fstop=1.8, t=t)
    return up


def banner(h=9, w=2.4, l=4.2, color=(.10, .32, .24), seed=0):
    """راية بلا كتابة تخفق. تعيد (المجموعة، دالة الخفق)."""
    g = empty("ban"); obj(tube([(0, 0, 0), (0, 0, h)], [.09, .06], 8, "pole%d" % h), wood(), parent=g); obj(ball(.17, 10, "fin"), mat("gold", (.95, .66, .22), (.8, .5, .14), .3, .9), (0, 0, h + .1), parent=g); n, m = 13, 7
    v = [(l * i / (n - 1), 0, h - .25 - w * j / (m - 1)) for i in range(n) for j in range(m)]; f = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n - 1) for j in range(m - 1)]; me = mesh_from(v, f, "flag", True); o = obj(me, mat("flag%.2f" % color[0], color, tuple(c * .6 for c in color), .8, 0, 2, .2), parent=g); base = np.array(v)
    def up(t):
        q = base.copy(); s = base[:, 0] / l; q[:, 1] = s * .75 * np.sin(s * 7 - t * 8 + seed); q[:, 2] += -.5 * s * s + .18 * s * np.sin(s * 5 - t * 6 + seed); q[:, 0] *= .93; me.vertices.foreach_set("co", q.ravel()); me.update()
    return g, up


@shot
def h03c(D):
    valley((.13, .36, .72), (1.0, .74, .44), dens=.0035, rot=(58, 0, -30), grassy=False, sun=5); r = random.Random(5); B = []; C = ((.10, .34, .26), (.62, .13, .08), (.86, .62, .20), (.14, .24, .50), (.90, .86, .76))
    for i in range(44):
        y = 12 + 62 * r.random(); x = r.uniform(-1, 1) * (7 + .5 * y); g, f = banner(9, 2.4, 4.2, C[i % 5], i); k = r.uniform(.8, 1.3); g.scale = (k,) * 3; B.append((g, f, x, y, r.random() * 6))
    du = bigdust(60, ((-42, 42), (8, 80), (-1, 1.5)), 5.5, rise=.7); b1 = bird_flock(46, 3, .62, (.96, .94, .90)); b2 = bird_flock(20, 9, .75, (.30, .24, .20)); cl = clouds(9, ((-110, 110), (120, 170), (55, 95)), (8, 16), 4)
    def up(t, u):
        for g, f, x, y, p in B:
            g.location = (x, y - t * 2.2, .28 * abs(math.sin(t * 3 + p))); g.rotation_euler = (0, .05 * math.sin(t * 2.3 + p), R(-14)); f(t)
        du.update(t, 1, (0, -t * 2.2, 0)); cl(t, 1)
        b1(t, lambda i, t: ((26 * math.sin(i * 2.4) + 3 * math.sin(t * .8 + i), 62 - t * 7 + 9 * math.cos(i * 1.7) - (i % 6) * 2, 19 + 6 * math.sin(i * 1.3) + .7 * math.sin(t + i)), (.1 * math.sin(t + i), -1, -.02)))
        b2(t, lambda i, t: ((-34 + t * 5 + 2.2 * (i % 10), 52 + 3 * (i // 10), 27 + .9 * abs((i % 10) - 5)), (1, -.15, 0))); c = smooth(u)
        look((lerp(-6, 5, c), -14, lerp(2.0, 9.5, c)), (lerp(-1, 1, c), 30, lerp(8.5, 11, c)), 23, shake=.05, t=t)
    return up


@shot
def h03d(D):
    sky((.12, .34, .68), (1.0, .78, .52), power=.95); fog((.80, .78, .68), .0018); light("SUN", (0, 0, 60), 5, (1, .84, .60), .012, (R(46), 0, R(-16)))
    hf = lambda x, y: np.clip((np.abs(x - 7 * np.sin(y * .04)) - 15) / 26, 0, 1) ** .7 * 34 * (.35 + fbm(x, y, 4, 5, .03, True)) + 1.0 * (fbm(x, y, 3, 4, .08) - .5)  # noqa: E731
    terrain(hf, (-110, 110), (-70, 170), (190, 200), mat("valley", (.60, .44, .22), (.36, .38, .15), 1, 0, .05, .6, detail=12), True); r = random.Random(4)
    for i in range(46):
        y = r.uniform(-42, 22); x = 7 * math.sin(y * .04) + r.uniform(-11, 11); q = r.uniform(.28, .55); obj(K._M("mh", lambda: lathe([(4.6, -.3), (3.4, 1.0), (1.8, 2.7), (.7, 3.5), (.4, 3.2), (.01, 2.6)], 18, "mh", .1)), mat("hillm", (.74, .48, .25), (.50, .30, .14), 1, 0, 2.0, 1.0), (x, y, 0), scale=q)
    tv = K._M("treeb", lambda: ball(1, 9, "treeb")); leaf = mat("leaf", (.18, .30, .10), (.09, .17, .05), .95, 0, 1.5, .9, rand=.4)
    for _ in range(190):
        y = r.uniform(-60, 120); x = 7 * math.sin(y * .04) + r.choice((-1, 1)) * r.uniform(15, 27); q = r.uniform(.6, 1.6); obj(tv, leaf, (x, y, float(hf(np.array([x]), np.array([y]))[0]) + q * .6), scale=(q, q, q * 1.3))
    du = bigdust(80, ((-13, 13), (-6, 50), (0, 3)), 5.2, 3, rise=1.1, life=4); B = [banner(9, 2.4, 4.2, c, i) for i, c in enumerate(((.10, .34, .26), (.62, .13, .08), (.86, .62, .20), (.14, .24, .50)) * 4)]; p = [(r.uniform(-9, 9), r.uniform(-7, 22)) for _ in B]; bi = bird_flock(16, 5, .8)
    def up(t, u):
        y = lerp(58, 14, u); du.update(t, 1, (7 * math.sin(y * .04), y, 0))
        for (g, f), (a, b) in zip(B, p):
            g.location = (7 * math.sin((y + b) * .04) + a, y + b - 4, .3); f(t)
        bi(t, lambda i, t: ((-14 + 2 * i, y - 8 + 3 * (i % 4), 22 + 1.5 * (i % 3)), (0, -1, -.05))); c = smooth(u); look((lerp(-13, -3, c), lerp(-62, -50, c), lerp(40, 27, c)), (2, lerp(10, 20, c), 2), 24, t=t)
    return up


@shot
def h03e(D):
    valley(dens=.008); anthill((-3.4, 7, 0), .62, 2, ((.4, -1, 1.0),)); anthill((4.6, 9.5, 0), .70, 3, ((-.4, -1, .9),)); anthill((.6, 14, 0), .8, 4); h = hoof_leg(1.05, 1); T = D * .62; A = [ant(.55) for _ in range(9)]; r = random.Random(3); ps = [(r.uniform(-3.4, 3.4), r.uniform(-.5, 3.0), r.uniform(-2, 2)) for _ in A]
    ch = Swarm(70, "chunk", lambda r: (r.uniform(-2.4, 2.4), 4.6 + r.uniform(-2, 1), .1), 1.7, .22, 0, 0, 5, gravity=12, start=T, once=True, vel=lambda r: (r.uniform(-6, 6), r.uniform(-7, 2), r.uniform(3, 9)), color=mat("soil")); du = Swarm(44, "smoke", lambda r: (r.uniform(-2, 2), 4.6 + r.uniform(-2, 2), .3), 2.4, 1.5, 0, 0, 6, start=T, once=True, color=(.86, .66, .42), vel=lambda r: (r.uniform(-5, 5), r.uniform(-4, 3), r.uniform(.3, 1.6)))
    jp = [(obj(K._M("jp", lambda: boxes([((0, 0, 0), (1, .8, .7))], .15, "jp")), mat("jpm", (.55, .36, .18), (.38, .23, .11), 1, 0, 2, .6), scale=r.uniform(.08, .2)), r.uniform(-3, 3), r.uniform(-1.5, 2), r.random() * 3) for _ in range(40)]
    def up(t, u):
        e = t - T; k = smooth(t, 0, T); z = lerp(11.5, .0, (t / T) ** 2.4) if e < 0 else 0; h.location = (0, 5 - .6 * (1 - k), z); h.rotation_euler = (.28 * (1 - k), 0, 0); ch.update(t); du.update(t)
        for (g, w, _), (x, y, a) in zip(A, ps):
            s = t * 1.1; g.location = (x + s * math.sin(-a) * .8, y + s * math.cos(a) * .0 - s * .5, .02); g.rotation_euler = (0, 0, math.pi + a * .4); w(t, 1.3, 0, 1, 0, x)
        q = math.exp(-e * 5) if e > 0 else 0
        for o, x, y, p in jp:
            o.location = (x, y, .1 + (.55 * abs(math.sin(e * 9 + p)) * math.exp(-e * 2.6) if e > 0 else .03 * abs(math.sin(t * 20 + p)))); o.rotation_euler = (p + (3 * (1 - math.exp(-e * 2)) if e > 0 else 0), p, p)
        c = smooth(u); look((lerp(-1.6, 1.0, c), lerp(-5.2, -6.2, c), lerp(.9, 1.3, c)), (0, 4, lerp(4.4, 2.9, smooth(t, 0, T))), 22, lerp(.05, -.04, c), shake=.03 + .55 * q, t=t)
    return up


def caravan(A, t, path, sp=1.0, gap=1.25, scale=1.0):
    """صف نمل على مسار path(s) -> (موضع، اتجاه)."""
    for i, (g, w, _) in enumerate(A):
        p, d = path(t * sp - i * gap); g.location = p; g.rotation_euler = (0, 0, math.atan2(-d[0], d[1])); w(t, 1.0, 0, 1, 0, i * 1.7)


@shot
def h03f(D):
    valley(dens=.007); A = [ant(.80, grain=i % 2 == 0) for i in range(9)]; h, w, _ = ant(1.15); anthill((3.4, 15, 0), .9, 2); anthill((-5, 21, 0), 1.0, 3); wv = rings(3, (.95, .55, .25), "shk", .02)
    def up(t, u):
        caravan(A, t, lambda s: ((1.15 + .35 * math.sin(s * .5), -5.2 + s + 7.5, .02), (.17 * math.cos(s * .5), 1, 0)), 1.5, 1.5); k = smooth(u, .30, .46); h.location = (-.75, lerp(.3, 1.3, smooth(u, 0, .28)), .03); h.rotation_euler = (.22 * k, 0, lerp(0, R(-38), k)); w(t, 1 - k, .55 * k, .5 + 1.6 * k, .1 * k * math.sin(t * 5))
        wv(t, (-.45, 1.6, 1.15), (.5, .7, .5), 1.3, .9, k * .7); c = smooth(u); look((lerp(-2.4, -1.5, c), lerp(-3.6, -2.0, c), lerp(1.3, .95, c)), (lerp(0, -.45, c), 2, lerp(.8, 1.05, c)), 24, t=t, shake=.015)
    return up


@shot
def h03g(D):
    valley(dens=.006); _, D1 = anthill((0, 11, 0), 1.25, 2, ((0, -1, .8), (-.75, -1, 1.5), (.8, -1, 1.3))); anthill((-11, 17, 0), 1.0, 3); anthill((11, 19, 0), 1.1, 4); A = [[ant(.72, grain=(i + j) % 3 == 0) for i in range(8)] for j in range(3)]; s0 = [Vector((-4.5, -7, 0)), Vector((-9.5, 1, 0)), Vector((9, 0, 0))]; eD = [D1[0], D1[1], D1[2]]; h, w, _ = ant(1.25); obj(ball(1, 22, "rockb"), stone(), (1.7, -.6, .05), (.1, .2, 0), (1.0, 1.2, .55)); wv = rings(6, (1, .76, .34), thick=.009)
    hp = lambda x, y: max(0, (1 - math.hypot(x, y - 11) / 6.3)) * 4.4  # noqa: E731
    def up(t, u):
        k = smooth(u, .03, .12); h.location = (1.7, -.6, .55); h.rotation_euler = (.2, 0, R(20) + .5 * math.sin(t * 1.1)); w(t, 0, .45 + .10 * math.sin(t * 8), 2.0, .2 * math.sin(t * 2)); wv(t, (1.6, -.3, .45), (0, 0, 1), 7.5, .42, k, .1)
        for j, L in enumerate(A):
            a, b = s0[j], eD[j]; d = b - a; n = d.length
            for i, (g, q, _) in enumerate(L):
                s = (t * 2.4 * (1 if u > .1 else .6) + (7 - i) * 1.35 - 2) / n; g.hide_render = not 0 <= s < .985; p = a.lerp(b, clamp(s)); z = hp(p.x, p.y); g.location = (p.x, p.y, z + .02); sl = min(.75, max(0, hp(p.x + d.x / n * .5, p.y + d.y / n * .5) - z) * 1.7); g.rotation_euler = (sl, 0, math.atan2(-d.x, d.y)); q(t, 1.5, 0, 1.2, 0, i + j)
                for o in g.children_recursive:
                    o.hide_render = g.hide_render
        c = smooth(u); look((lerp(3.6, -1.2, c), lerp(-5.6, -7.6, c), lerp(3.2, 5.4, c)), (lerp(1.1, .7, c), lerp(2.5, 5.0, c), lerp(1.2, 1.1, c)), 23, t=t)
    return up


@shot
def h03h(D):
    valley((.10, .26, .55), (1.0, .66, .36), dens=.008, fogc=(.88, .62, .38), rot=(42, 0, -20), sun=6); _, dd = anthill((0, 5.5, 0), 1.0, 2, ((0, -1, .55),)); g, w, _ = ant(1.1); last = [ant(.7) for _ in range(3)]
    # ظل الحافر: ساق لا تراها الكاميرا
    h = hoof_leg(1.0, 1)
    for o in h.children:
        o.visible_camera = False
    du = bigdust(26, ((-16, 16), (14, 28), (0, 2)), 3.2)
    def up(t, u):
        for i, (a, q, _) in enumerate(last):
            s = t * 1.5 - i * 1.2; y = 1.0 - 1.2 + s * .8; vis = y < 1.35; a.location = (.15 * i - .1, y, .02 + max(0, y - .3) * .45); a.rotation_euler = (.2, 0, 0); q(t, 1.3, 0, 1, 0, i)
            for o in a.children_recursive:
                o.hide_render = not vis
        k = smooth(u, .30, .48); g.location = (.95, -.75, .03); g.rotation_euler = (.16 * k, 0, lerp(R(20), math.pi + R(40), k)); w(t, .8 * math.sin(k * math.pi), .35 * k, 1.4, .15 * math.sin(t * 2)); z = lerp(17, 7.5, smooth(u, .1, 1)); h.location = (-1.0, -6.3 + (17 - z) * .0 + lerp(-9, 0, smooth(u, .1, 1)), z); du.update(t)
        c = smooth(u); look((lerp(-2.6, -1.0, c), lerp(-4.4, -4.9, c), lerp(1.0, 1.7, c)), (.35, .6, lerp(.9, 1.15, c)), 24, shake=.02 + .03 * u, t=t)
    return up


@shot
def h03i(D):
    valley(dens=.007); anthill((0, 2.2, 0), .55, 2, ((0, -1, .8),)); anthill((-4.6, 4, 0), .45, 3); anthill((4.4, 5, 0), .5, 4); L = [(hoof_leg(.95, i), (x, y, 0), ph) for i, (x, y, ph) in enumerate(((-5.2, 11, .1), (-.6, 10, .55), (4.8, 11.5, .3), (-10.5, 15, .8), (10.5, 16, .0), (1.8, 19, .7)))]; du = bigdust(46, ((-15, 15), (8, 20), (0, 2)), 3.4); g, w, _ = ant(.55); T = D * .36
    def up(t, u):
        e = clamp(t / T); y = 9 * (1 - smooth(e)) ** 1.0
        for i, (a, p, ph) in enumerate(L):
            k = 1 - smooth(u, .18 + .03 * i, .36 + .03 * i); q = (t * 1.2 + ph) % 1.0; v = math.sin(min(1, q / .55) * math.pi) * (q < .55); a.location = (p[0], p[1] + y, 3.6 * v * k); a.rotation_euler = (.3 * v * k, 0, 0)
        du.update(t, lerp(1, .0, smooth(u, .35, .95)), (0, y * .8, 0)); g.location = (.05, -.28, 1.55 * .55 - .08); g.location = (0, .32, .62); g.rotation_euler = (.3, 0, math.pi); w(t, 0, .3, 1.3); q = (1 - smooth(u, .3, .45)) * abs(math.sin(t * 7.5)); c = smooth(u)
        look((lerp(-1.5, 1.0, c), lerp(-4.8, -6.0, c), lerp(1.0, 1.5, c)), (0, 4, lerp(3.1, 2.9, c)), 22, shake=.02 + .15 * q, t=t)
    return up


@shot
def h03j(D):
    valley((.16, .34, .62), (1.0, .72, .42), dens=.007, fogc=(1.0, .74, .46), rot=(64, 0, 155), sun=4.5); light("AREA", (-7, -9, 9), 900, (1, .86, .66), 5, target=(0, 3, 1)); obj(ball(5, 28, "sunball"), glow("sunball", (1, .76, .40), 9), (14, 150, 30)); anthill((0, 5, 0), 1.1, 2, ((0, -1, .8),)); anthill((-9, 13, 0), .8, 3); anthill((9, 15, 0), .9, 4); g, w, _ = ant(1.1); g.location = (0, 5, 3.95); wv = rings(8, (1, .84, .46), thick=.016); cl = clouds(8, ((-90, 90), (110, 150), (40, 80)), (7, 14), 4, (1, .88, .72)); sh = [shaft((14 + 3 * i, 60, 24 + 3 * i), (-6 + 5 * i, 2, 0), 1.0, 5, (1, .80, .46), .7, .08) for i in range(3)]; bi = bird_flock(8, 2, .5); em = Swarm(60, "spark", lambda r: (r.uniform(-1.5, 1.5), 5 + r.uniform(-1, 1), r.uniform(4.5, 7)), 3, .05, 2.6, .5, 4)
    def up(t, u):
        w(t, 0, .6, 1.4); g.rotation_euler = (.2, 0, math.pi + R(28)); wv(t, (0, 5, 5.0), (0, 0, 1), 5.0, .36, 1, 11); em.update(t); cl(t, 1); bi(t, lambda i, t: ((-12 + 3 * t + 1.6 * i, 30 + 2 * (i % 3), 17 + i % 4), (1, 0, .05))); c = smooth(u)
        look((lerp(-4, 2.5, c), lerp(-7, -9, c), lerp(1.3, 3.0, c)), (0, 5, lerp(3.2, 7.2, c)), 23, t=t)
    return up


@shot
def h03k(D):
    valley((.16, .36, .66), (1.0, .76, .46), dens=.008, grassy=False, rot=(60, 0, 172), sun=6.5, col=(1, .78, .48)); cl = mat("tent", (.80, .66, .46), (.66, .50, .32), .9, 0, 1, .2); st = mat("tent2", (.48, .12, .08), (.36, .08, .05), .9, 0, 1, .2); W, Dp, H, TT = 7, 11, 5.2, 9.4
    def strip(ps, qs, n, name):      # شرائح قماش متبادلة اللون
        for m, par in ((cl, 0), (st, 1)):
            v, f = [], []
            for k in range(n):
                if k % 2 == par:
                    a, b = k / n, (k + 1) / n; i = len(v); v += [Vector(ps[0]).lerp(Vector(ps[1]), a), Vector(ps[0]).lerp(Vector(ps[1]), b), Vector(qs[0]).lerp(Vector(qs[1]), b), Vector(qs[0]).lerp(Vector(qs[1]), a)]; f.append((i, i + 1, i + 2, i + 3))
            obj(mesh_from(v, f, name), m)
    for s in (-1, 1):
        strip(((s * W, -6, 0), (s * W, Dp, 0)), ((s * W, -6, H), (s * W, Dp, H)), 14, "side"); strip(((s * W, -6, H), (s * W, Dp, H)), ((0, -6, TT), (0, Dp, TT)), 14, "roof"); strip(((s * W, Dp, 0), (s * 2.6, Dp, 0)), ((s * W, Dp, H), (s * .9, Dp, 8.6)), 5, "front")
        obj(tube([(s * 2.7, Dp, 0), (s * 1.9, Dp - .1, 3), (s * .9, Dp, 8.4)], [.5, .30, .25], 10), st)      # ستارة معقودة
    obj(boxes([((0, 2.5, .03), (8.4, 15, .06))], .02), mat("rug", (.52, .09, .06), (.36, .05, .04), .95, 0, 6, .3)); R2 = [((0, 2.5, .07), (7.2, 13.6, .02)), ((0, 2.5, .09), (6.4, 12.6, .02)), ((0, 2.5, .11), (5.2, 11.0, .02))]; [obj(boxes([b], 0), mat("rg%d" % i, *c, .95, 0, 5, .2)) for i, (b, c) in enumerate(zip(R2, (((.86, .62, .26), (.7, .46, .18)), ((.09, .22, .30), (.05, .14, .2)), ((.56, .10, .07), (.42, .06, .05)))))]
    obj(boxes([((x, y, .13), (.85, .85, .02), (0, 0, math.pi / 4)) for x in (-1.5, 0, 1.5) for y in np.arange(-2, 7.6, 1.5)], 0), mat("rg0", (.86, .62, .26)))
    for x in (-5.4, 5.4):
        for y in (2, 7):
            obj(ball(1, 20, "cush"), mat("cu%d" % (x > 0), *(((.14, .34, .30), (.08, .22, .2)) if x > 0 else ((.86, .58, .22), (.66, .4, .14))), .9, 0, 3, .2), (x, y, .55), scale=(1.1, 1.4, .55))
    for x in (-3.2, 3.2):
        obj(tube([(x, 9.5, 0), (x, 9.5, 7.0)], .14, 10), wood())
    lp = [obj(ball(.32, 14, "lan"), glow("lan", (1, .55, .18), 4), (x, 5, 5.4)) for x in (-2.8, 2.8)]; [obj(tube([(x, 5, 5.7), (x, 5, 8.0)], .03, 5), iron()) for x in (-2.8, 2.8)]; light("POINT", (0, 4, 5), 260, (1, .58, .24), .6); light("AREA", (0, 10.5, 4), 900, (1, .78, .48), 5, target=(0, -2, 0)); du = Swarm(80, "spark", lambda r: (r.uniform(-3, 3), r.uniform(-2, 10), r.uniform(.3, 6)), 6, .022, .1, .2, 9); anthill((-2.2, 24, 0), .7, 2); anthill((3.5, 29, 0), .9, 3); bi = bird_flock(6, 2, .5)
    def up(t, u):
        du.update(t); bi(t, lambda i, t: ((-9 + 2.4 * t + 1.3 * i, 42, 9 + i % 3), (1, 0, 0)))
        for i, o in enumerate(lp):
            o.location.x = (-2.8, 2.8)[i] + .08 * math.sin(t * 1.3 + i)
        c = smooth(u); look((lerp(-1.6, .2, c), lerp(-5.2, 1.5, c), lerp(2.6, 3.0, c)), (0, 11, lerp(3.4, 3.2, c)), 22, t=t)
    return up


@shot
def h03l(D):
    sky((.02, .035, .07), (.08, .07, .09), power=.5); fog((.10, .07, .05), .01); obj(boxes([((0, 2, -.2), (30, 18, .4))], .05), wood()); light("AREA", (-7, -3, 11), 900, (1, .76, .44), 2, target=(0, 1, 2)); light("AREA", (8, -4, 6), 260, (.4, .62, 1), 3, target=(0, 1, 2)); k0 = empty("bk", None, (.3, 2.6, 2.6)); k0.rotation_euler = (R(-24), 0, R(-8)); gr = mat("cover", (.05, .24, .20), (.03, .15, .13), .45, 0, 1.5, .2); gd = mat("gold", (.95, .66, .22), (.8, .48, .12), .30, .9, 3, .2); W, H = 5.0, 6.8
    obj(boxes([((0, .62, 0), (W - .25, 1.0, H - .25))], .05), mat("pages", (.90, .80, .60), (.74, .62, .42), .95, 0, 1, .2, (1, 30, 1)), parent=k0); obj(boxes([((0, 0, 0), (W, .16, H)), ((0, 1.24, 0), (W, .16, H)), ((W / 2, .62, 0), (.18, 1.35, H))], .05), gr, parent=k0)
    F = [((0, -.10, s * (H / 2 - .32)), (W - .5, .05, .09)) for s in (-1, 1)] + [((s * (W / 2 - .28), -.10, 0), (.09, .05, H - .55)) for s in (-1, 1)] + [((0, -.10, s * (H / 2 - .62)), (W - 1.1, .05, .04)) for s in (-1, 1)] + [((s * (W / 2 - .58), -.10, 0), (.04, .05, H - 1.2)) for s in (-1, 1)]
    F += [((0, -.11, 0), (q, .05, q), (0, a, 0)) for q, a in ((1.75, 0), (1.75, math.pi / 4))]; obj(boxes(F, .01), gd, parent=k0); obj(boxes([((0, -.13, 0), (1.45, .05, 1.45), (0, a, 0)) for a in (0, math.pi / 4)], .01), gr, parent=k0); obj(torus(.58, .05, 40, 6), gd, (0, -.16, 0), (math.pi / 2, 0, 0), 1, k0); obj(torus(.30, .04, 8, 6), gd, (0, -.16, 0), (math.pi / 2, 0, 0), 1, k0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            obj(boxes([((sx * (W / 2 - .95), -.11, sz * (H / 2 - 1.0)), (.5, .05, .5), (0, math.pi / 4, 0))], .01), gd, parent=k0)
    obj(boxes([((0, 2.1, .25), (6.4, 3.6, .5)), ((0, .55, .62), (6.0, .35, .5))], .06), wood()); g, w, _ = ant(.85); au = light("AREA", (.3, -1.5, 3.4), 0, (1, .74, .34), 3, target=(.3, 2.6, 2.6)); du = Swarm(70, "spark", lambda r: (r.uniform(-4, 4), r.uniform(-3, 2), r.uniform(.2, 7)), 6, .020, .15, .2, 9); wv = rings(4, (1, .80, .40), thick=.02)
    def up(t, u):
        k = smooth(u, 0, .5); g.location = (lerp(-3.6, -1.2, k), lerp(-3.4, -1.9, k), .02); g.rotation_euler = (.14 * smooth(u, .5, .6), 0, R(-54)); w(t, 1 - smooth(u, .44, .54), .4 * smooth(u, .5, .62), 1.2); du.update(t); au.data.energy = 420 * smooth(u, .35, .8); wv(t, (-.85, -1.55, .9), (.5, .6, .5), 1.5, .6, smooth(u, .5, .62), .8); c = smooth(u)
        look((lerp(-4.4, -1.6, c), lerp(-6.2, -8.6, c), lerp(1.3, 2.4, c)), (lerp(-1.4, 0, c), 0, lerp(1.2, 2.7, c)), 24, t=t)
    return up


@shot
def h03m(D):
    valley((.12, .24, .50), (1.0, .56, .26), dens=.006, fogc=(1.0, .60, .32), rot=(66, 0, 160), sun=4.5, col=(1, .68, .38)); light("AREA", (-7, -9, 8), 800, (1, .80, .56), 5, target=(0, 3, 1)); obj(ball(9, 30, "sunball"), glow("sunball", (1, .60, .24), 7), (-10, 170, 32)); _, dd = anthill((0, 5, 0), 1.05, 2, ((0, -1, .7), (.9, -1, 1.2))); anthill((-8, 14, 0), .8, 3); anthill((9, 16, 0), .9, 4); A = [ant(.82, grain=i % 3 == 1) for i in range(10)]; h, w, _ = ant(1.2); obj(ball(1, 22, "rockb"), stone(), (-1.5, -2.0, .05), (.1, .2, 0), (.95, 1.1, .55)); r = random.Random(2); B = []; du = bigdust(34, ((-24, 24), (70, 92), (0, 3)), 5, color=(.95, .60, .34)); bi = bird_flock(14, 2, .7, (.3, .2, .16))
    for i in range(14):
        g, f = banner(9, 2.4, 4.2, ((.10, .34, .26), (.62, .13, .08), (.86, .62, .20))[i % 3], i); B.append((g, f, r.uniform(-18, 18), r.uniform(58, 72)))
    def up(t, u):
        for g, f, x, y in B:
            g.location = (x, y + 2.5 * t, 0); f(t)
        du.update(t, 1, (0, 2.5 * t, 0)); bi(t, lambda i, t: ((-10 + 1.7 * i, 70 + 4 * t + i % 3, 19 + 2 * abs(i - 7) * .5), (0, 1, .03)))
        for i, (g, q, _) in enumerate(A):
            s = t * 1.5 + (9 - i) * 1.25 - 5; p = Vector((0, 1.0, .75)).lerp(Vector((2.2, -5.5, .02)), clamp(s / 7)); p.z = max(.02, .75 - s * .75); vis = 0 <= s < 7; g.location = p; g.rotation_euler = (-.35 if p.z > .05 else 0, 0, math.pi + .32); q(t, 1.1, 0, 1, 0, i)
            for o in g.children_recursive:
                o.hide_render = not vis
        h.location = (-1.5, -2.0, .56); h.rotation_euler = (.1, 0, R(-40) + .1 * math.sin(t)); w(t, 0, .35, 1.3, .2 * math.sin(t * 1.4)); c = smooth(u)
        look((lerp(-.6, -1.8, c), lerp(-5.6, -8.2, c), lerp(1.0, 2.6, c)), (lerp(-.8, .2, c), 3, lerp(1.4, 3.2, c)), 23, t=t)
    return up


if __name__ == "__main__":
    cli()
