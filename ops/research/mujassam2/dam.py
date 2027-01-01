# -*- coding: utf-8 -*-
"""لقطات h01: ردم يأجوج ومأجوج. لا هيئة لهم بحال: مشاعل ودخان فقط. ولا أحد في لقطات كلام النبي ﷺ."""
from common import *  # noqa: F403

GAP, TOP, BW, BH = 21, 62, 3.4, 3.1


def mountains(seed=3, back=True):
    def f(x, y):
        n = fbm(x, y, seed, 5, .035, True); n2 = fbm(x, y, seed + 9, 4, .09)
        edge = GAP - 3 + 7 * (fbm(x, y, seed + 4, 3, .05) - .5)
        c = np.clip((np.abs(x) - edge) / 26, 0, 1)
        h = (c ** .55) * (78 + 52 * (n - .45)) + (n2 - .5) * 9 * c
        return h * np.clip(1.25 - np.abs(y) / 190, .35, 1) + (.5 * (n2 - .5) - 1.3) * (1 - c)
    return terrain(f, (-130, 130), (-120, 130), (170, 150))


def blocks_of(rows=20, seed=2, hole=None):
    """صفوف كتل الحديد؛ كل صف كائن، ليعلو صفاً بعد صف."""
    r = random.Random(seed); L = []
    for k in range(rows):
        it = []; w = GAP + 10; x = -w + (BW / 2 if k % 2 else 0)
        while x < w:
            z = (k + .5) * BH
            if not (hole and math.hypot(x - hole[0], z - hole[1]) < hole[2]):
                it.append(((x, r.uniform(-.28, .28), z), (BW - .16, 7, BH - .16)))
                for sx in (-1, 1):
                    for sz in (-1, 1):
                        it.append(((x + sx * (BW / 2 - .5), it[-1 if len(it) == 1 else -1][0][1] - 3.55 if False else -3.62, z + sz * (BH / 2 - .5)), (.30, .30, .30)))
            x += BW
        L.append(obj(boxes(it, .10, "row%d" % k), hot("damiron", (.27, .25, .25), (.11, .10, .10), .16)))
    return L


def dam(copper=True, **k):
    L = blocks_of(**k)
    if copper:        # النحاس الذي ملأ ما بين الكتل
        obj(boxes([((0, .25, TOP / 2 - .4), (2 * GAP + 18, 6.9, TOP - 1.2))], 0), mat("copper", (.85, .38, .16), (.55, .22, .09), .35, .9, 1.2, .3))
    return L


def night(red=1.0, dens=.0035, key=1.0):
    sky((.010, .018, .050), (.20, .055, .03), power=.9, stars=1.2); fog((.10, .035, .03), dens)
    light("SUN", (0, 0, 50), 2.6 * key, (.46, .60, 1), .03, (R(50), 0, R(-9)))
    if red:
        light("AREA", (0, 34, 50), 90000 * red, (1, .16, .04), 46, target=(0, 0, 66))


def embers(n, area, seed=3, size=.14, rise=4):
    return Swarm(n, "spark", lambda r: tuple(r.uniform(*a) for a in area), 5, size, rise, 1.4, seed)


def redsmoke(n, area, size=9, seed=1, color=(.42, .07, .03)):
    return Swarm(n, "smoke", lambda r: tuple(r.uniform(*a) for a in area), 9, size, 2.2, 1.5, seed, color=color)


def fireset(pts, size=1.0, power=900, seed=0):
    L = []
    for i, p in enumerate(pts):
        L.append((Swarm(10, "flame", lambda r: (r.uniform(-.35, .35) * size, r.uniform(-.35, .35) * size, 0), .7, .9 * size, 2.0 * size, .2, seed + i), light("POINT", Vector(p) + Vector((0, -.3, 1.6 * size)), power, (1, .45, .14), .4), p, i))
    def up(t, k=1.0):
        for s, l, p, i in L:
            s.update(t, k, p); l.data.energy = power * k * (1 + .25 * wob(t, i, 8))
    return up


@shot
def h01a(D):
    night(1.6); mountains(); blocks_of()      # ما خلف السد يدفعه: مع كل دفعة يلتهب ما بين الكتل وتهتز الأرض
    seam = glow("seam", (1, .20, .02), 1.0); obj(boxes([((0, .25, TOP / 2 - .4), (2 * GAP + 18, 6.9, TOP - 1.2))], 0), seam)
    ground(mat("dark", (.12, .10, .10), (.06, .05, .05), 1, 0, .4, .8), 300, 90, .5)
    T = [D * k for k in (0, .36, .66, .90)]; gl = light("AREA", (0, -14, 24), 0, (1, .24, .05), 34, target=(0, 0, 30))
    sm = redsmoke(54, ((-26, 26), (10, 24), (54, 64)), 8, color=(.95, .17, .05)); em = embers(150, ((-24, 24), (-10, 10), (10, 66)), size=.26, rise=6)
    ch = [Swarm(40, "chunk", lambda r: (r.uniform(-16, 16), -4.4, r.uniform(14, 58)), 3.2, .5, 0, 0, 40 + i, gravity=13, start=a, once=True, vel=lambda r: (r.uniform(-2, 2), -r.uniform(2, 9), r.uniform(-1, 4)), color=iron()) for i, a in enumerate(T)]
    def up(t, u):
        q = max([math.exp(-(t - a) * 3.2) for a in T if t >= a], default=0); seam.node_tree.nodes["E"].inputs[1].default_value = .35 + 7 * q; gl.data.energy = 4000 + 26000 * q
        sm.update(t); em.update(t); [c.update(t) for c in ch]; c = smooth(u, 0, 1)
        look((lerp(3, -6, c), lerp(-25, -72, c), lerp(1.6, 13, c)), (0, 0, lerp(27, 33, c)), lerp(20, 27, c), .01, shake=.05 + 1.1 * q * q, t=t)
    return up


def breach(c, r=1.0, seed=1, name="hole"):
    """ثغرة: قرص ضوء أحمر وحوله حافة حديد ممزقة، وشعاع خارج منها."""
    x, z = c; y = -3.72
    g = empty("breach", None, (x, y, z)); rr = random.Random(seed)
    obj(lathe([(.001, 0), (r * .98, 0)], 40, "disc%s" % name, cap=False), glow(name, (1, .22, .03), 6), (0, -.02, 0), (math.pi / 2, 0, 0), 1, g)
    obj(lathe([(.001, 0), (r * .62, 0)], 40, "core%s" % name, cap=False), glow(name + "c", (1, .62, .25), 9), (0, -.05, 0), (math.pi / 2, 0, 0), 1, g)
    it = []
    for i in range(26):
        a = TAU * i / 26 + rr.uniform(-.08, .08); q = r * rr.uniform(1.0, 1.22)
        it.append(((q * math.cos(a), -.10 * rr.random(), q * math.sin(a)), (r * .30, .5 * r, r * rr.uniform(.12, .30)), (rr.uniform(-.4, .4), -a, 0)))
    obj(boxes(it, .03 * r, "rim" + name), iron(), parent=g)
    l = light("SPOT", (x, y - .2, z), 2500 * r * r, (1, .28, .06), .5, target=(x * .6, -40, z * .35), spot=70)
    s = shaft((x, y, z), (x * .5, y - 26, z * .30), r * .8, r * 7, (1, .25, .05), 1.0, .16, "beam" + name)
    return g, l, s


@shot
def h01b(D):
    night(.6, .006, 1.1)
    dam(); mountains()
    g, l, s = breach((2.0, 22.5), .85)
    de = Swarm(34, "chunk", lambda r: (2 + r.uniform(-.8, .8), -4.1, 22 + r.uniform(-.6, .6)), 2.2, .17, 0, 0, 4, gravity=9, vel=lambda r: (r.uniform(-1, 1), -r.uniform(.5, 2.4), r.uniform(-.5, 1.5)), color=iron())
    em = Swarm(60, "spark", lambda r: (2 + r.uniform(-.5, .5), -4, 22.5 + r.uniform(-.5, .5)), 2.4, .07, .4, .9, 5, vel=lambda r: (r.uniform(-1.4, 1.4), -r.uniform(1, 5), r.uniform(-.6, 1.6)))
    def up(t, u):
        de.update(t); em.update(t); k = 1 + .18 * wob(t, 2, 9)
        l.data.energy = 2600 * k
        c = smooth(u)
        look((lerp(-7.5, -1.2, c), lerp(-19, -10.5, c), lerp(17, 21.2, c)), (1.7, -3, 22.3), 27, lerp(-.05, .02, c), shake=.03, t=t)
    return up


@shot
def h01c(D):
    night(0, .004, .7); mountains(); dam(False)
    light("AREA", (0, -60, 30), 30000, (1, .22, .06), 40, target=(0, 0, 30))
    ground(mat("dark", (.10, .07, .06), (.05, .035, .03), 1, 0, .4, .8), 300, 90, .5)
    r = random.Random(4); T = []
    gm = glow("tip", (1, .36, .05), 1.5)
    for i in range(620):
        y = -14 - 100 * r.random() ** .8; x = r.uniform(-1, 1) * (GAP - 3 + .10 * abs(y)); s = r.uniform(.45, .85)
        T.append((obj(K._M("tip", lambda: lathe([(.03, -.5), (.34, -.1), (.28, .25), (.02, 1.1)], 8, "tip")), gm, (x, y, 3), scale=s), x, y, r.uniform(2.2, 5.5), r.random() * 9, s))
    obj(boxes([((x, y, z / 2 - .3), (.16, .16, z)) for o, x, y, z, p, s in T], 0, "sticks"), wood())
    for i in range(7):
        light("POINT", (r.uniform(-16, 16), -18 - 9 * i, 7), 3200, (1, .34, .08), 2)
    sm = redsmoke(30, ((-24, 24), (-54, -8), (3, 9)), 7, color=(.30, .07, .03)); em = embers(150, ((-24, 24), (-58, 0), (4, 26)), size=.18)
    def up(t, u):
        for o, x, y, z, p, s in T:
            o.location = (x + .5 * math.sin(t * 1.9 + p), y + .4 * math.cos(t * 1.5 + p), z + .55 * abs(math.sin(t * 2.6 + p))); q = s * (1 + .25 * math.sin(t * 13 + p)); o.scale = (s, s, q)
        sm.update(t); em.update(t); c = smooth(u)
        look((lerp(-7, 5, c), lerp(-98, -74, c), lerp(20, 11, c)), (0, 0, lerp(17, 30, c)), 25, shake=.08, t=t)
    return up


def dusk(dens=.0022, sun=5.5, rot=(52, 0, -10), top=(.09, .17, .36), hor=(1.0, .46, .18), power=.62):
    sky(top, hor, power=power); fog((.62, .30, .15), dens)
    return light("SUN", (0, 0, 50), sun, (1, .66, .38), .02, tuple(R(a) for a in rot))


@shot
def h01d(D):
    dusk(); mountains()
    blocks_of(7); obj(boxes([((0, .25, 10.3), (2 * GAP + 18, 6.6, 20.4))], 0), iron())
    ground(sand(), 300, 120, .35)
    carts = []
    wh = torus(.55, .12, 24, 8, "whl")
    for i in range(6):
        g = empty("cart"); obj(boxes([((0, 0, .75), (2.0, 3.0, .2)), ((0, 1.9, .9), (.12, 1.1, .12)), ((-.9, 0, .9), (.1, 3, .3)), ((.9, 0, .9), (.1, 3, .3))], .03, "cartb"), wood(), parent=g)
        obj(boxes([((0, 0, 1.75), (1.6, 2.1, 1.7))] + [((sx * .6, -1.1, 1.75 + sz * .6), (.18, .18, .18)) for sx in (-1, 1) for sz in (-1, 1)], .08, "ib"), iron(), parent=g)
        ws = [obj(wh, wood(), (sx * 1.12, sy * .95, .6), (0, math.pi / 2, 0), 1, g) for sx in (-1, 1) for sy in (-1, 1)]
        ms = [man((sx * .55, -2.15, 0), R(90), c, (.82, .76, .64), 1.75, .30, g, i + sx) for sx, c in ((-1, (.50, .38, .24)), (1, (.34, .30, .26)))]
        carts.append((g, ws, ms, (i % 2 - .5) * 9, -40 + i * 7.5))
    du = [dust_(8, (0, 0, .1), i) for i in range(6)]
    def up(t, u):
        for (g, ws, ms, x, y), q in zip(carts, du):
            yy = y + t * 1.7; g.location = (x + .02 * abs(yy), yy, 0)
            for w in ws:
                w.rotation_euler.x = -t * 2.6
            for j, m in enumerate(ms):
                m.location.z = .05 * abs(math.sin(t * 5 + j)); m.rotation_euler.y = .30 + .05 * math.sin(t * 5 + j)
            q.update(t, 1, (x, yy - 1.5, 0))
        c = smooth(u)
        look((lerp(1.5, -2.5, c), lerp(-52, -43, c), lerp(5.5, 3.2, c)), (0, 0, lerp(9, 14, c)), 25, t=t)
    return up


def dust_(n, at, seed=0, **k):
    return Swarm(n, "smoke", lambda r: (at[0] + r.uniform(-1, 1), at[1] + r.uniform(-.8, .8), at[2]), seed=seed, color=(.66, .46, .30), **{**dict(life=2.0, size=.9, rise=.5, spread=.5), **k})


@shot
def h01e(D):
    sky((.020, .035, .09), (.34, .12, .06), power=.8, stars=.8); fog((.18, .07, .05), .0035)
    light("SUN", (0, 0, 50), 2.2, (.55, .66, 1), .03, (R(50), 0, R(-9)))
    mountains(); L = blocks_of()
    ground(mat("dark", (.15, .12, .11), (.07, .06, .055), 1, 0, .4, .8), 300, 90, .4)
    gl = light("AREA", (0, -12, 20), 0, (1, .30, .07), 30, target=(0, 0, 26)); gl2 = light("AREA", (0, -14, 30), 0, (1, .34, .09), 40, target=(0, -50, 0))
    # منافيخ كبيرة عند القدم
    B = []
    for i, x in enumerate((-14, -5, 5, 14)):
        g = empty("bel", None, (x, -12, 0))
        obj(boxes([((0, 0, 1.0), (3.2, 4.2, .2))], .04), wood(), parent=g)
        top = obj(boxes([((0, -2.1, 0), (3.2, 4.2, .2)), ((0, -4.6, .1), (.25, 1.4, .25))], .04), wood(), (0, 2.1, 1.3), (-.5, 0, 0), 1, g)
        bag = obj(lathe([(1.45, 0), (1.6, .35), (1.35, .7), (1.6, 1.05), (1.35, 1.4)], 18, "bag"), mat("leather", (.42, .20, .10), (.24, .11, .05), .7), (0, -.2, 1.05), (0, 0, 0), 1, g)
        obj(tube([(0, 2, 1.1), (0, 5, 1.0), (0, 8, 1.2)], [.45, .3, .25], 12), iron(), parent=g)
        B.append((top, bag, i))
    fl = Swarm(150, "flame", lambda r: (r.uniform(-20, 20), -4.6, r.uniform(-.5, 1.5)), 1.1, 2.3, 6, .8, 2); em = embers(140, ((-20, 20), (-8, -4), (0, 40)), size=.22, rise=7)
    z0 = [o.location.z for o in L]
    def up(t, u):
        for k, o in enumerate(L):
            a = pop(u, .01 + .42 * k / 20, .01 + .42 * k / 20 + .10); o.location.z = z0[k] + 26 * (1 - a); o.hide_render = a < .03
        h = smooth(u, .46, .92); heat("damiron", 1.7 * h * (1 + .07 * wob(t, 1, 5)))
        gl.data.energy = 26000 * h; gl2.data.energy = 60000 * h
        for top, bag, i in B:
            w = .5 + .5 * math.sin(t * 5 + i * 1.6); top.rotation_euler.x = -.12 - .42 * w; bag.scale.z = .45 + .75 * w
        fl.update(t, smooth(u, .42, .6)); em.update(t, smooth(u, .45, .6))
        c = smooth(u)
        look((lerp(-13, 5, c), lerp(-50, -72, c), lerp(7, 13, c)), (0, 0, lerp(16, 30, c)), 25, shake=.05, t=t)
    return up


@shot
def h01f(D):
    sky((.015, .025, .07), (.30, .09, .04), power=.7, stars=.8); fog((.22, .07, .035), .004)
    light("SUN", (0, 0, 50), 1.4, (.55, .66, 1), .03, (R(50), 0, R(-9)))
    mountains(); blocks_of(); heat("damiron", .22)
    ground(mat("dark", (.15, .12, .11), (.07, .06, .055), 1, 0, .4, .8), 300, 90, .4)
    m = molten(); r = random.Random(6); S = []
    for i in range(9):      # ستائر نحاس تنحدر على وجه السد
        x = -17 + i * 4.25 + r.uniform(-1, 1); w = r.uniform(1.0, 2.3); v, f = [], []
        N = 40
        for k in range(N + 1):
            s = k / N; ww = w * (.55 + .45 * math.sin(s * 9 + i) ** 2) * (1 if k < N - 3 else .5 + .5 * (N - k) / 3); xo = .5 * math.sin(s * 7 + i * 2)
            for j in range(5):
                a = (j / 4 - .5) * 2; v.append((xo + ww * a, -.55 * (1 - a * a), -s))
        for k in range(N):
            for j in range(4):
                b = k * 5 + j; f.append((b, b + 1, b + 6, b + 5))
        S.append((obj(mesh_from(v, f, "fall", True), m, (x, -3.95, TOP + .8)), r.uniform(0, .22), r.uniform(.85, 1.1)))
    lip = obj(boxes([((0, -2.5, TOP + .6), (2 * GAP + 6, 4, 1.2))], .4), m)
    pool = obj(lathe([(.01, .0), (10, .02), (14, .0)], 50, "pool", .06), m, (0, -12, .35), scale=.01)
    ls = [light("POINT", (x, -9, 30), 0, (1, .42, .10), 3) for x in (-12, 0, 12)]
    em = embers(170, ((-20, 20), (-10, -4), (0, 62)), size=.24, rise=3); sm = redsmoke(18, ((-20, 20), (-14, -6), (0, 4)), 6, color=(.45, .16, .07))
    def up(t, u):
        z = 0
        for o, d, q in S:
            k = clamp((u - .02 - d * .6) / .55) ** 1.5 * q; o.scale = (1, 1, max(.01, min(1, k) * TOP)); z = max(z, min(1, k))
        flow("molten", t * .45)
        for i, l in enumerate(ls):
            l.location.z = TOP - min(TOP - 8, TOP * z * (.5 + .2 * i)); l.data.energy = 32000 * z * (1 + .1 * wob(t, i, 6))
        p = smooth(u, .55, 1); pool.scale = (max(.01, 1.5 * p),) * 2 + (1,)
        heat("damiron", .22 + .45 * smooth(u, .3, .9)); em.update(t); sm.update(t, smooth(u, .5, .8))
        c = smooth(u, .05, .95)
        look((lerp(7, -7, c), lerp(-34, -58, c), lerp(48, 9, c)), (0, 0, lerp(54, 24, c)), 24, .02, shake=.06, t=t)
    return up


@shot
def h01g(D):
    night(0, .004, 1.7); mountains(5); dam()
    light("AREA", (0, -50, 12), 42000, (1, .30, .09), 30, target=(0, 0, 24))
    ground(mat("dark", (.10, .07, .06), (.05, .035, .03), 1, 0, .4, .8), 300, 90, .5)
    def ladder(h):
        return boxes([((s * .8, 0, h / 2), (.22, .22, h)) for s in (-1, 1)] + [((0, 0, k), (1.6, .14, .14)) for k in np.arange(1, h, 1.3)], .03, "lad%d" % h)
    La = [(obj(ladder(30 + 4 * i), wood(), (x, -15, 0)), x, d, s) for i, (x, d, s) in enumerate(((-9, .12, 1), (1, .24, -1), (10, .05, 1)))]
    T = [D * k for k in (.60, .72, .84)]; P = [(-5, 15), (6, 20), (0, 11)]
    sp = [Swarm(40, "spark", lambda r, p=p: (p[0], -4.1, p[1]), .9, .20, 0, 0, 20 + i, gravity=12, start=T[i], once=True, vel=lambda r: (r.uniform(-8, 8), -r.uniform(3, 13), r.uniform(-3, 8))) for i, p in enumerate(P)]
    fl = [light("POINT", (p[0], -6, p[1]), 0, (1, .6, .25), .5) for p in P]
    pk = []
    for i, p in enumerate(P):      # معاول بلا أيدٍ: ظل أداة ترتد
        g = empty("pick"); obj(tube([(0, -4.2, 0), (0, 0, 0)], .16, 8), wood(), parent=g); obj(tube([(0, -.1, 1.7), (0, .35, .7), (0, .45, 0), (0, .35, -.7), (0, -.1, -1.7)], [.05, .2, .28, .2, .05], 8), iron(), parent=g); g.scale = (1.25,) * 3; pk.append(g)
    em = embers(70, ((-22, 22), (-40, -6), (0, 30)), size=.16)
    du = Swarm(20, "smoke", lambda r: (r.uniform(-14, 14), -12, 1), 2.5, 3, 1, 1.5, 9, color=(.35, .18, .12), start=D * .45, once=True)
    def up(t, u):
        for o, x, d, s in La:
            a = smooth(u, d, d + .30); k = clamp((u - d) / .34)
            o.location = (x + s * 3 * a, -15 - 5 * a * a, 0); o.rotation_euler = (lerp(-.42, 1.35, k ** 2.2), s * .5 * a, 0)
        for i, (g, p) in enumerate(zip(pk, P)):
            e = t - T[i]; w = -1.2 * (1 - smooth(e, -.35, 0)) if e < 0 else -.9 * (1 - math.exp(-e * 5))
            g.location = (p[0], -4.6 + w * 2.2, p[1]); g.rotation_euler = (w, 0, 0); [setattr(o, 'hide_render', not -.5 < e < .75) for o in g.children]
            sp[i].update(t); fl[i].data.energy = 9000 * math.exp(-max(0, e) * 9) if e >= 0 else 0
        em.update(t); du.update(t); sh = max([math.exp(-(t - a) * 8) for a in T if t >= a], default=0)
        c = smooth(u)
        look((lerp(-10, 3, c), lerp(-48, -33, c), lerp(4, 9, c)), (0, 0, lerp(18, 16, c)), 24, .03, shake=.05 + .35 * sh, t=t)
    return up


@shot
def h01h(D):
    S = sky((.10, .16, .30), (.9, .5, .25), power=.9); fog((.45, .30, .20), .0035)
    sun = light("SUN", (0, 0, 20), 4, (1, .7, .42), .02)
    mountains(); dam()
    dune = ground(sand(), 300, 120, .5, height=lambda x, y: 7 * math.exp(-((y + 6) / 9) ** 2) * (.7 + .3 * math.sin(x * .2)))
    top, hor = S["ramp"].elements[1], S["ramp"].elements[0]
    disc = obj(ball(1, 28, "sunball"), glow("sunball", (1, .66, .28), 10)); moon = obj(ball(1, 28, "moonball"), glow("moonball", (.75, .85, 1), 4))
    r = random.Random(5)
    st = [obj(K._M("star", lambda: ball(1, 6, "star")), glow("star", (.9, .95, 1), 1.4, by_object=True), (r.uniform(-190, 190), 300, r.uniform(60, 260)), scale=r.uniform(.3, .9)) for _ in range(190)]
    cl = clouds(8, ((-260, 60), (200, 260), (90, 170)), (16, 30), 3, alpha=.5)
    def up(t, u):
        a = u * 3.0 * TAU + .5; sx, sz = math.cos(a), math.sin(a)
        disc.location = (sx * 90, 270, 60 + sz * 120); disc.scale = (11,) * 3; moon.location = (-sx * 90, 270, 60 - sz * 120); moon.scale = (7,) * 3
        d = smooth(sz, -.25, .30); g = math.exp(-(sz / .28) ** 2)
        v = Vector((-sx, .75, -max(.3, abs(sz)))) if sz > 0 else Vector((sx, .75, -max(.3, -sz)))
        sun.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
        sun.data.energy = 4.6 * d + .9 * (1 - d); sun.data.color = (1, lerp(.82, .5, g), lerp(.66, .22, g)) if d > .4 else (.5, .62, 1)
        top.color = (*(lerp(x, y, d) for x, y in zip((.012, .02, .06), (.16, .33, .62))), 1)
        hor.color = (*(lerp(lerp(x, y, d), z, g * .8) for x, y, z in zip((.04, .05, .11), (.66, .62, .55), (1.0, .42, .14))), 1)
        for o in st:
            o.color = (.9, .95, 1, 1); o.hide_render = d > .35
        cl(t, 60); dune.location.z = lerp(-5.5, .2, smooth(u)); c = smooth(u)
        look((lerp(9, 3, c), lerp(-84, -70, c), lerp(13, 9, c)), (0, 0, lerp(40, 42, c)), 27, t=t)
    return up


@shot
def h01i(D):
    sky((.02, .03, .07), (.06, .07, .12), power=.5); fog((.05, .035, .03), .02)
    br = [(((i + (.5 if k % 2 else 0)) * .62 - 6, 3.0, (k + .5) * .33), (.60, .5, .31)) for k in range(-11, 16) for i in range(20) if not (abs((i + (.5 if k % 2 else 0)) * .62 - 6) < .95 and 3 <= k <= 8)]
    mud = mat("mud", (.56, .41, .27), (.38, .26, .17), 1, 0, 4, .6); obj(boxes(br, .035), mud)
    obj(boxes([((0, 3.45, 1.9), (2.6, .2, 2.4)), ((0, 2.95, .92), (2.1, .9, .12))], .03), mud)
    clay = mat("clay", (.60, .30, .16), (.38, .17, .09), .8); lp = Vector((0, 2.62, .99))
    obj(lathe([(.20, 0), (.34, .07), (.38, .17), (.28, .26), (.10, .29)], 26, "lamp"), clay, lp); obj(tube([(0, 0, .14), (.36, -.04, .17), (.50, -.05, .24)], [.12, .08, .06], 12), clay, lp)
    fl = candle(); L = light("POINT", lp + Vector((.5, -.25, .6)), 60, (1, .50, .18), .08)
    light("AREA", (-4, -2, 5), 130, (.42, .58, 1), 2, target=(0, 3, 1)); sm = Swarm(14, "smoke", lambda r: (0, 0, .5), 2.4, .10, .8, .07, 7, color=(.30, .22, .18))
    du = Swarm(50, "spark", lambda r: (r.uniform(-2, 2), r.uniform(0, 2.6), r.uniform(.4, 3)), 5, .008, .05, .15, 9)
    cu = []
    def up(t, u):
        g = smooth(u, .45, .6) * (1 - .5 * smooth(u, .8, 1)); p = lp + Vector((.50, -.05, .28))      # هبّة تكاد تطفئ السراج
        fl(t, p, 1.0 * g, 1 - .45 * g * abs(math.sin(t * 9))); sm.update(t, .6 + g, p); du.update(t); L.data.energy = 60 * (1 - .55 * g * abs(math.sin(t * 9))) * (1 + .15 * wob(t, 2, 7))
        c = smooth(u)
        look((lerp(-1.3, -.2, c), lerp(-2.0, .35, c), lerp(1.9, 1.5, c)), lp + Vector((.15, 0, lerp(.55, .42, c))), 27, focus=lp, fstop=2, t=t)
    return up


@shot
def h01j(D):
    sky((.012, .02, .055), (.05, .05, .10), power=.8, stars=.6); fog((.03, .03, .06), .0016)
    light("SUN", (0, 0, 50), 1.7, (.50, .62, 1), .03, (R(50), 0, R(-30)))
    hf = lambda x, y: 9 * (fbm(x, y, 7, 5, .012, True) - .4) + 1.2 * np.sin(x * .12 + 2.2 * fbm(x, y, 2, 2, .02))  # noqa: E731
    terrain(hf, (-130, 130), (-60, 230), (170, 190), sand(), True)
    r = random.Random(3); it, li, lp = [], [], []
    for c in range(15):
        cx, cy = r.uniform(-1, 1) * (11 + 2.2 * c), -14 + 11 * c
        for _ in range(30):
            x, y = cx + r.gauss(0, 6), cy + r.gauss(0, 4); z = float(hf(np.array([x]), np.array([y]))[0]); w = r.uniform(1.8, 3.6)
            it.append(((x, y, z + 1.0), (w, w, 2.6))); li.append((x, y - w / 2 - .06, z + .9))
        lp.append((light("POINT", (cx, cy - 2, float(hf(np.array([cx]), np.array([cy]))[0]) + 5), 2600, (1, .55, .2), 1), cy))
    obj(boxes(it, .05), mat("mud", (.56, .41, .27), (.38, .26, .17), 1, 0, 4, .6))
    W = [(obj(K._M("win", lambda: boxes([((0, 0, 0), (.9, .08, .9))], 0, "win")), glow("win", (1, .55, .16), 3, 1, True), p, scale=.7), p[1]) for p in li]
    # جبهة دخان داكنة تزحف من الأفق بحافة حمراء
    fr = Swarm(120, "smoke", lambda q: (q.uniform(-95, 95), q.uniform(-4, 30), q.uniform(0, 9)), 7, 13, 1.5, 2, 4, color=(.10, .018, .012)); rl = [light("AREA", (x, 0, 14), 26000, (1, .12, .03), 20, target=(x, 0, 0)) for x in (-50, 0, 50)]
    em = embers(120, ((-80, 80), (-10, 20), (0, 18)), size=.40, rise=5)
    def up(t, u):
        y = lerp(205, 62, smooth(u, .05, 1))
        fr.update(t, 1, (0, y, 0)); em.update(t, 1, (0, y, 0))
        for i, l in enumerate(rl):
            l.location.y = y - 10; l.data.energy = 26000 * (1 + .25 * wob(t, i, 5))
        for o, yy in W:
            k = smooth(y - yy, -6, 6); o.color = (1 * k + .02, .55 * k, .16 * k, 1)
        for l, cy in lp:
            l.data.energy = 2600 * smooth(y - cy, -6, 8)
        c = smooth(u)
        look((lerp(8, -4, c), -52, lerp(27, 21, c)), (0, lerp(48, 40, c), 4), 27, shake=.10 * u, t=t)
    return up


@shot
def h01k(D):
    night(0, .006, 1.5); dam(); mountains()
    light("AREA", (-9, -22, 30), 9000, (.55, .66, 1), 8, target=(2, -3, 22))
    g, l, s = breach((2.0, 22.5), .85); s.hide_render = True
    ring = obj(torus(1.35, .05, 64, 8, "goldring"), glow("gold", (1, .70, .22), 4), (2, -4.3, 22.5), (math.pi / 2, 0, 0)); r2 = obj(torus(1.7, .022, 64, 8, "gr2"), glow("gold", (1, .7, .22), 4), (2, -4.3, 22.5), (math.pi / 2, 0, 0))
    de = Swarm(46, "chunk", lambda r: (2 + r.uniform(-.7, .7), -4.1, 22.5 + r.uniform(-.7, .7)), 2.0, .20, 0, 0, 4, gravity=9, start=D * .10, once=True, vel=lambda r: (r.uniform(-3, 3), -r.uniform(2, 8), r.uniform(-1, 4)), color=iron())
    sp = Swarm(80, "spark", lambda r: (2, -4.2, 22.5), 1.6, .10, 0, 0, 8, gravity=4, start=D * .10, once=True, vel=lambda r: (r.uniform(-4, 4), -r.uniform(2, 11), r.uniform(-3, 5)))
    em = Swarm(50, "spark", lambda r: (2 + r.uniform(-.5, .5), -4, 22.5 + r.uniform(-.5, .5)), 2.4, .05, .4, .9, 5, vel=lambda r: (r.uniform(-1.2, 1.2), -r.uniform(1, 4), r.uniform(-.6, 1.2)))
    def up(t, u):
        k = pop(u, .09, .17); g.scale = (max(.001, k),) * 3; s.hide_render = k < .5; l.data.energy = 2600 * max(0, k) * (1 + .15 * wob(t, 1, 8))
        de.update(t); sp.update(t); em.update(t, smooth(u, .2, .3))
        a = pop(u, .56, .68); ring.scale = (max(.001, a * (1 + .03 * math.sin(t * 6))),) * 3; r2.scale = (max(.001, pop(u, .62, .76)),) * 3
        c = smooth(u, 0, .9); q = math.exp(-max(0, u - .10) * 22) if u > .10 else 0
        look((lerp(4.5, 1.2, c), lerp(-17, -9.2, c), lerp(20.5, 22.4, c)), (2, -3.5, 22.5), 27, lerp(.05, 0, c), shake=.02 + .22 * q, t=t)
    return up


@shot
def h01l(D):
    night(.9); mountains(); dam()
    ground(mat("dark", (.12, .10, .10), (.06, .05, .05), 1, 0, .4, .8), 300, 90, .5)
    g, l, s = breach((2.0, 22.5), .85)
    sm = redsmoke(22, ((-26, 26), (12, 26), (52, 66)), 9); em = embers(70, ((-24, 24), (-8, 14), (20, 66)), size=.20); f = fireset([(-13, -11, 0), (13, -11, 0)], 1.2, 3600)
    def up(t, u):
        sm.update(t); em.update(t); f(t); l.data.energy = 5200 * (1 + .15 * wob(t, 1, 8)); c = smooth(u, 0, .95)
        look((lerp(1.6, -4, c), lerp(-12, -84, c ** 1.4), lerp(22.4, 12, c)), (lerp(2, 0, c), 0, lerp(22.5, 32, c)), 27, t=t)
    return up


@shot
def h01m(D):
    night(.5, .004, 1.0); mountains(); dam()
    ground(mat("dark", (.12, .10, .10), (.06, .05, .05), 1, 0, .4, .8), 300, 90, .5)
    g, l, s = breach((2.0, 22.5), .85); r = random.Random(11); C = []
    gm = glow("crack", (1, .46, .07), 4)
    for i in range(11):        # شقوق تنتشر من الثغرة على وجه السد
        a = TAU * i / 11 + r.uniform(-.2, .2); p = Vector((2.0, -3.85, 22.5)); pts = [p.copy()]
        for k in range(r.randint(9, 13)):
            a += r.uniform(-.55, .55); p = p + Vector((math.cos(a), 0, math.sin(a))) * r.uniform(1.0, 2.1); pts.append(p.copy())
        for k in range(len(pts) - 1):
            C.append((obj(tube([pts[k], pts[k + 1]], [.20 * (1 - k / 14), .20 * (1 - (k + 1) / 14)], 5), gm), k / 13 + r.uniform(0, .03)))
            if r.random() < .35:
                b = a + r.choice((-1, 1)) * r.uniform(.6, 1.1); q = pts[k + 1] + Vector((math.cos(b), 0, math.sin(b))) * r.uniform(1.2, 2.6)
                C.append((obj(tube([pts[k + 1], q], [.10, .03], 5), gm), (k + 1) / 13 + .03))
    de = [Swarm(40, "chunk", lambda q: (2 + q.uniform(-9, 9), -4.2, 22 + q.uniform(-7, 7)), 2.6, .42, 0, 0, 4 + i, gravity=9, start=D * (.40 + .2 * i), once=True, vel=lambda q: (q.uniform(-1, 1), -q.uniform(1, 5), q.uniform(-1, 2)), color=iron()) for i in range(2)]
    em = embers(120, ((-16, 20), (-14, -4), (4, 40)), size=.18); w = light("AREA", (2, -12, 22), 0, (1, .22, .05), 16, target=(2, 0, 22))
    def up(t, u):
        k = smooth(u, .25, 1)
        for o, a in C:
            o.hide_render = a > k * 1.05
        bpy.data.materials["crack"].node_tree.nodes["E"].inputs[1].default_value = 5 * (1 + .25 * wob(t, 3, 9)); w.data.energy = 7000 * k
        q = 1 + 1.3 * k; g.scale = (q,) * 3; l.data.energy = 3000 * q * q
        for d in de:
            d.update(t)
        em.update(t, .3 + k); c = smooth(u)
        look((lerp(5, -3, c), lerp(-21, -44, c), lerp(20, 17, c)), (lerp(2, 1, c), 0, 22.5), 27, lerp(0, .04, c), shake=.03 + .16 * k, t=t)
    return up


@shot
def h01n(D):
    S = sky((.14, .30, .58), (1.0, .66, .36), power=.85); fog((.85, .55, .34), .006)
    light("SUN", (0, 0, 50), 5, (1, .74, .48), .02, (R(56), 0, R(-34)))
    sun = obj(ball(4, 28, "sunball"), glow("sunball", (1, .72, .36), 9), (6, 150, 19))
    ground(sand(), 400, 130, .25)
    wl, items = stone_wall(34, 6.4, 1.8, seed=4); bpy.data.objects.remove(wl)
    gone = lambda p: abs(p[1] - .0) < 2.6 + 1.0 * math.sin(p[2] * 2.1) and p[2] > .5  # noqa: E731
    g = empty("wall"); g.rotation_euler = (0, 0, R(90))
    obj(boxes([i for i in items if not gone(i[0])], .05), stone(), parent=g)
    F = [i for i in items if gone(i[0])]; F.sort(key=lambda i: i[0][2]); r = random.Random(2)
    B = [(obj(boxes([((0, 0, 0), i[1], *i[2:])], .05, "fb"), stone(), i[0], parent=g), Vector(i[0]), Vector((r.uniform(5, 9), r.uniform(-7, 7), r.uniform(1, 7)))) for i in F]
    M = [man((x, y, 0), R(90) + q, c, (.86, .80, .68), 1.75, .10, None, i) for i, (x, y, q, c) in enumerate(((-3.6, -4.4, -.35, (.62, .52, .38)), (-1.5, -5.6, -.1, (.30, .36, .34)), (1.7, -5.0, .1, (.52, .38, .25)), (3.8, -4.2, .35, (.44, .42, .38))))]
    for x in (-14, 14):
        tower((x, 0, 0), 2.3, 8.6, int(x + 50))
    gr = grass(((-16, 16), (-16, -2)), 900, (.15, .5), 3, (.30, .34, .12)); gr.location.z = 0
    sh = shaft((3, 16, 6.5), (0, -7, 0), .8, 4.5, (1, .78, .45), .8, .16); bi = bird_flock(9, 4, .32)
    def up(t, u):
        n = len(B)
        for i, (o, p, v) in enumerate(B):
            a0 = .05 + .70 * i / n; a = pop(u, a0, a0 + .13); o.location = p + v * (1 - a); o.rotation_euler = (2 * (1 - a), 1.5 * (1 - a), 0); o.hide_render = a < .04
        sh.hide_render = u > .62
        for i, m in enumerate(M):
            m.rotation_euler.y = .10 + .10 * abs(math.sin(t * 2.2 + i)); m.location.z = .03 * abs(math.sin(t * 2.2 + i))
        bi(t, lambda i, t: ((-9 + 2.1 * t + 1.7 * (i % 3) - i * .5, 24 + 2 * (i % 4), 11 + .8 * i + .4 * math.sin(t + i)), (1, .1, .05)))
        c = smooth(u)
        look((lerp(-2.6, 1.2, c), lerp(-10.0, -14.5, c), lerp(1.8, 3.6, c)), (0, 0, lerp(3.0, 4.2, c)), 24, t=t)
    return up


if __name__ == "__main__":
    FPS["h01h"] = 25
    cli()
