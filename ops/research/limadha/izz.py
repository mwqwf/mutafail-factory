# -*- coding: utf-8 -*-
"""لقطات l01: العز بن عبد السلام. الشيخ من الخلف دائماً، والأمراء بخوذ وزرد يستر رؤوسهم."""
from kit import *  # noqa: F403

UP = R(90)


def square(lit=.0, n=110, seed=4):
    """ساحة في القاهرة: أرض مبلطة وبيوت حولها وقباب."""
    ground(mat("pave", (.60, .47, .33), (.46, .34, .23), .95, 0, .8, .5), 300, 90, .03)
    town(((-60, 60), (17, 90)), n, seed, size=(5, 9), h=(6, 11), domes=5, lit=lit); town(((-60, -17), (-12, 17)), 20, seed + 1, size=(5, 8), h=(6, 10), lit=lit); town(((17, 60), (-12, 17)), 20, seed + 2, size=(5, 8), h=(6, 10), lit=lit)


def stage(w=11, d=3.2, h=1.1, y=6):
    obj(boxes([((-w / 2 + .25 + i * .5, y, h - .06), (.48, d, .12)) for i in range(int(w * 2))] + [((-w / 2 + .6 + i * (w - 1.2) / 6, y - d / 2 + .15, h / 2 - .05), (.2, .2, h - .1)) for i in range(7)] + [((0, y - d / 2 + .05, h * .5), (w, .06, .16))], .02, "stage"), wood())
    return h


@shot
def l01a(D):
    mood("dawn", rot=(58, 0, -52)); square(); h = stage(); E = [person("emir", (-4.2 + 1.4 * i, 6.2, h), -UP + .05 * (i % 3 - 1), i) for i in range(7)]; s = person("sheikh", (0, .6, 0), UP)
    light("AREA", (-4, -3, 6), 500, (1, .80, .55), 2, target=(0, 5, 2)); bn = [banner((x, 8.6, 0), c, 5.4, 1.6, 1.1, i) for i, (x, c) in enumerate(((-7, RICH[0]), (6, RICH[1])))]; P = []
    for i in range(7):       # ذهب يهبط أمام كل أمير: ثمنه
        for k in range(9): P.append((coin(None, (0, 0, 0), k=3.4), -4.2 + 1.4 * i, k, -.06 + .09 * i + .02 * k))
    du = motes(((-5, 5), (-2, 7), (.3, 4)), 50, .014)
    def up(t, u):
        for j, e in enumerate(E): e.rotation_euler.z = -UP + .10 * wob(t, j, 1.4)
        for o, x, k, a in P:
            q = clamp((u - a) / .09); o.location = (x + .03 * wob(k, x), 5.05 + .03 * wob(k, x + 3), h + .042 * k + 4.5 * (1 - q * q)); o.rotation_euler = ((1 - q) * 9, (1 - q) * 5, 0); o.hide_render = q <= 0
        [b(t) for b in bn]; du.update(t); cam(u, (-1.0, -2.3, 1.35), (1.0, -3.9, 2.4), (-.5, 6, 2.1), (0, 6, 1.95), (23, 27), (-.05, .02), .015, t)
    return up


@shot
def l01b(D):
    mood("dusk", rot=(66, 0, -40)); square(.1); s = person("sheikh", (0, 0, 0), UP); S = []
    for i in range(12):
        a = R(-62) + R(124) * i / 11; q = 4.3 + .25 * (i % 2); p = (q * math.cos(a + UP), q * math.sin(a + UP), 0); e = person("emir", p, a + UP + math.pi, i); S.append((saber(None, 1.15), p, a + UP + math.pi, i))
    light("AREA", (0, -3, 6), 420, (1, .74, .46), 2, target=(0, 0, 1)); light("AREA", (0, 9, 4), 700, (1, .5, .22), 3, target=(0, 0, 1)); du = dust(8, lambda r: (r.uniform(-5, 5), r.uniform(5.4, 7), .1), life=4, size=.8, rise=.2, c=(.8, .5, .3))
    def up(t, u):
        for g, p, f, i in S:
            k = pop(u, .04 + .028 * i, .16 + .028 * i); c, n = math.cos(f), math.sin(f); g.location = (p[0] + .34 * c + .30 * n, p[1] + .34 * n - .30 * c, lerp(.85, 1.32, k)); d = Vector((lerp(-.5, .42, k) * c, lerp(-.5, .42, k) * n, lerp(-.5, 1, k))); g.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        du.update(t); a = lerp(-1.05, .35, smooth(u)); look((3.4 * math.sin(a * .6), -3.4 * math.cos(a * .6), lerp(2.7, 1.25, smooth(u))), (0, 1.2, lerp(1.25, 1.75, smooth(u))), 21, lerp(-.08, .04, u), shake=.03, t=t)
    return up


@shot
def l01c(D):
    mood("dawn", dens=.0017, rot=(66, 0, -58)); cairo(); cl = clouds(8, ((-90, 90), (120, 230), (40, 70)), (7, 14), 5, (1, .86, .74)); bi = bird_flock(12, 4, .7); sunball((34, 240, 34), 9)
    def up(t, u):
        cl(t, 2); bi(t, lambda i, t: ((-26 + 3.2 * t + 2.2 * (i % 5), -18 + 3 * (i % 4) + 4 * t, 21 + .9 * i * .5), (.5, 1, 0))); cam(u, (-34, -66, 40), (-6, -44, 19), (4, 20, 4), (3, 34, 8), 25, (-.06, .02), t=t)
    return up


def cairo(seed=6, n=420):
    """القاهرة من الجو: سور وبيوت وقباب ونيل عن اليسار وجبل عن اليمين."""
    hf = lambda x, y: np.clip((x - 62) / 50, 0, 1) ** .8 * 34 * (.6 + fbm(x, y, 5, 4, .03, True)) - 2.4 * np.exp(-((x + 82) / 17) ** 2)  # noqa: E731
    terrain(hf, (-230, 230), (-110, 300), (150, 140), mat("dust", (.70, .55, .38), (.56, .42, .28), 1, 0, .05, .3, detail=8), True); obj(mesh_from([(-102, -110, -.7), (-62, -110, -.7), (-62, 300, -.7), (-102, 300, -.7)], [(0, 1, 2, 3)], "nile"), water())
    town(((-54, 58), (-28, 130)), n, seed, size=(4, 8), h=(3.5, 8), domes=14, lit=.02)
    for x in (-57, 61):
        o, _ = stone_wall(165, 7, 2, 2.4, 1.2, 3, True); o.location = (x, 51, 0)
    o, _ = stone_wall(118, 7, 2, 2.4, 1.2, 4, True, (0, 6, 5.5)); o.rotation_euler = (0, 0, UP); o.location = (2, -32, 0); [tower((x, -32, 0), 3.4, 10, i) for i, x in enumerate((-57, -5, 9, 61))]
    r = random.Random(4); [palm((r.choice((r.uniform(-62, -58), r.uniform(-120, -104))), r.uniform(-60, 140), 0), r.uniform(5, 8), i) for i in range(26)]; [boat((-82 + r.uniform(-9, 9), -40 + 22 * i, -.5), 1.0, i=i, facing=UP) for i in range(7)]


@shot
def l01d(D):
    mood("room"); room(8, 7, 4.5, (1.8, 2.6, .9, 1.4)); table(3, 1.4, .8); light("AREA", (-2.5, -2.5, 4), 260, (1, .76, .48), 1.2, target=(0, 0, .9)); light("AREA", (3, 2, 3.4), 200, (.55, .72, 1), 1, target=(0, 0, .8)); coin_pile(150, .36, .22, 3, None, (-.95, .05, .8))
    g = empty("chest", None, (.2, .05, .8)); obj(boxes([((0, 0, .24), (1.1, .66, .48))] + [((x, -.335, .24), (.07, .02, .48)) for x in (-.5, -.2, .2, .5)], .02, "cb"), wood(), parent=g); obj(boxes([((x, -.34, .24), (.08, .03, .50)) for x in (-.36, .36)] + [((0, -.34, .46), (1.12, .03, .05)), ((0, -.34, .03), (1.12, .03, .05))], .006, "cs"), iron(), parent=g); coin_pile(90, .44, .12, 5, g, (0, 0, .42))
    L = empty("lid", g, (0, .33, .48)); obj(boxes([((0, -.33, .07), (1.14, .70, .14)), ((0, -.33, .17), (1.14, .46, .10))], .02, "lid"), wood(), parent=L); obj(boxes([((x, -.33, .14), (.08, .73, .20)) for x in (-.36, .36)], .01, "ls"), iron(), parent=L)
    lk = empty("lock", None, (.2, -.36, 1.28)); obj(boxes([((0, 0, -.14), (.24, .10, .22))], .02, "lk"), brass(), parent=lk); obj(torus(.085, .020, 24, 8, "lks"), iron(), (0, 0, 0), (math.pi / 2, 0, 0), (1, 1.3, 1), lk); scroll(None, (1.15, -.28, .87), (0, 0, .5), .9)
    T = D * .36; ds = Swarm(30, "smoke", lambda r: (.2 + r.uniform(-.6, .6), -.3 + r.uniform(-.1, .3), 1.28), 1.4, .22, 0, 0, 3, color=(.66, .52, .36), start=T, once=True, vel=lambda r: (r.uniform(-.9, .9), -r.uniform(.1, 1), r.uniform(0, .5))); fc = [(coin(), i) for i in range(14)]; mo = motes(((-2, 2), (-2, 2), (.8, 3))); r = random.Random(5); V = [(r.uniform(-1.2, 1.2), -r.uniform(.3, 1.3), r.uniform(1.2, 2.6)) for _ in fc]
    def up(t, u):
        k = clamp(t / T); L.rotation_euler.x = -R(112) * (1 - k ** 3) ; q = clamp((u - .58) / .10); lk.location.z = 1.28 + .55 * (1 - q * q); lk.location.y = -.42; lk.hide_render = u < .5; [setattr(o, "hide_render", u < .52) for o in lk.children]
        ds.update(t); mo.update(t); e = t - T
        for (o, i), v in zip(fc, V):
            o.hide_render = e < 0
            if e >= 0: o.location = (.2 + v[0] * (.3 + e), -.35 + v[1] * e, max(.81 if abs(.2 + v[0] * (.3 + e)) < 1.4 and -.35 + v[1] * e > -.7 else .01, 1.25 + v[2] * e - 4.9 * e * e)); o.rotation_euler = (e * 11 + i, e * 7, 0) if o.location.z > .82 else (0, 0, i)
        sh = math.exp(-abs(e) * 9) if e > 0 else 0; cam(u, (-1.5, -2.5, 1.9), (.55, -2.1, 1.35), (-.1, 0, 1.1), (.2, 0, 1.1), 27, (.04, -.02), .006 + .07 * sh, t)
    return up


@shot
def l01e(D):
    mood("room", dens=.02); W = 12; fl = mat("marble", (.30, .25, .22), (.16, .12, .11), .25, .1, 1.5, .1); obj(boxes([((x * 1.5, y * 1.5, -.05), (1.47, 1.47, .1)) for x in range(-5, 6) for y in range(-8, 6)], .01, "fl"), fl); m = mat("dkstone", (.44, .33, .24), (.28, .19, .13), .9, 0, 1, .4); obj(boxes([((0, 8, 6), (16, .5, 12))] + [((s * 7.5, 0, 6), (.5, 18, 12)) for s in (-1, 1)], .05), m)
    for s in (-1, 1):
        for y in (-7, -3, 1, 5): obj(lathe([(.62, 0), (.62, .3), (.44, .5), (.40, 5.6), (.62, 6.0), (.66, 6.5)], 20, "col"), m, (s * 4.6, y, 0)); obj(boxes([((s * 4.6, y, 9), (1.3, 1.2, 5))], .05), m)
    obj(boxes([((0, 5.2 + k * .4, .15 + .3 * k), (5.2 - k * .7, 3.6 - .8 * k, .3)) for k in range(4)], .03), m); th = empty("throne", None, (0, 6.3, 1.2)); rd = cloth((.48, .04, .05), "redv"); obj(boxes([((0, 0, .45), (1.5, 1.2, .9)), ((0, .55, 1.7), (1.5, .18, 2.6)), ((-.72, 0, 1.15), (.16, 1.2, .5)), ((.72, 0, 1.15), (.16, 1.2, .5))], .04), gold(), parent=th); obj(boxes([((0, -.05, .95), (1.25, 1.05, .2)), ((0, .44, 1.9), (1.2, .08, 1.9))], .05), rd, parent=th); [obj(ball(.14, 14, "kb"), gold(), (x, .55, 3.1), parent=th) for x in (-.72, .72)]
    obj(boxes([((0, -2, .012), (2.0, 15, .02))], 0), rd); light("AREA", (0, 2.2, 10), 900, (1, .62, .32), 1.4, target=(0, 6, 1)); light("AREA", (-6, -6, 7), 260, (.45, .6, 1), 2, target=(0, 4, 2)); H = []
    for i, (x, y) in enumerate(((-2.2, 2.5), (2.2, 2.5), (0, -1.0))):
        g = empty("lan", None, (x, y, 9)); obj(C.tube([(0, 0, 0), (0, 0, -4.2)], .025, 6, "lanr"), iron(), parent=g); obj(lathe([(.05, .5), (.32, .2), (.40, -.1), (.22, -.42), (.05, -.5)], 12, "lanb"), glow("lanb", (1, .52, .16), 3.2), (0, 0, -4.6), parent=g); [obj(torus(q, .03, 20, 6, "lanh%.2f" % q), brass(), (0, 0, z), parent=g) for q, z in ((.34, -4.4), (.41, -4.7), (.24, -5.0))]; H.append((g, light("POINT", (x, y, 4), 260, (1, .5, .18), .3), i))
    bn = [banner((x, 6.9, 0), c, 7.5, 1.5, 3.2, i, pole=True) for i, (x, c) in enumerate(((-4.0, RICH[1]), (2.6, RICH[0])))]; T = [D * .10, D * .55]; ds = [Swarm(44, "smoke", lambda r: (r.uniform(-5, 5), r.uniform(-2, 7), r.uniform(6, 9)), 2.6, .5, 0, 0, 5 + i, gravity=3.0, color=(.55, .42, .30), start=a, once=True, vel=lambda r: (0, 0, -.5)) for i, a in enumerate(T)]; ch = [Swarm(24, "chunk", lambda r: (r.uniform(-4, 4), r.uniform(-1, 6), 9), 1.8, .09, 0, 0, 8 + i, gravity=9, start=a, once=True, vel=lambda r: (0, 0, 0), color=m) for i, a in enumerate(T)]
    def up(t, u):
        q = max([math.exp(-(t - a) * 2.6) for a in T if t >= a], default=0); w = .05 + .40 * q
        for g, l, i in H:
            g.rotation_euler = (w * math.sin(t * 5 + i), w * math.cos(t * 4.3 + i * 2), 0); l.location = g.location + g.rotation_euler.to_matrix() @ Vector((0, 0, -4.9)); l.data.energy = 260 * (1 - .5 * q * abs(math.sin(t * 21)))
        [b(t) for b in bn]; [s.update(t) for s in ds + ch]; cam(u, (1.6, -8.5, 1.0), (-.5, -1.2, 1.7), (0, 6, 3.3), (0, 6.2, 2.7), 22, (.05, -.03), .02 + .22 * q, t)
    return up


def gatewall(y=0, w=5, h=6.5, W=50, H=10, seed=2):
    o, _ = stone_wall(W, H, 2.2, 1.5, .75, seed, True, (0, w, h)); o.rotation_euler = (0, 0, -UP); o.location = (0, y, 0); [tower((s * (w / 2 + 3.6), y, 0), 2.6, H + 3, seed + s) for s in (-1, 1)]


@shot
def l01f(D):
    mood("dusk", dens=.006, rot=(76, 0, 180), sun=5); ground(sand(), 400, 140, .16); gatewall(); town(((-40, 40), (-60, -5)), 60, 3, size=(5, 8), h=(6, 11), domes=3, lit=.15); sunball((5, 190, 16), 8, (1, .58, .22), 8); g, gait = beast("donkey", (0, 0, 0), UP, load="packs"); s = person("sheikh", (0, 0, 0), UP); [palm((x, y, 0), h, i) for i, (x, y, h) in enumerate(((-11, 16, 7), (-14, 21, 9), (14, 24, 8)))]; light("AREA", (4, -9, 5), 300, (.6, .7, 1), 3, target=(0, 2, 1)); du = dust(12, lambda r: (r.uniform(-.7, .7), 0, .05), life=1.6, size=.4, rise=.25, c=(.9, .6, .38)); bi = bird_flock(8, 3, .4)
    st = C.tube([(0, 0, 0), (0, 0, 1.75)], .022, 7, "staff"); sf = obj(st, wood())
    def up(t, u):
        y = -4.5 + 1.5 * t; g.location = (.55, y + 1.5, 0); gait(t, .9); s.location = (-.45, y, .03 * abs(math.sin(t * 5))); s.rotation_euler.x = .03 * math.sin(t * 5); sf.location = (-.05, y + .35, .05 * abs(math.sin(t * 2.5))); sf.rotation_euler = (.16 * math.sin(t * 2.5), 0, 0); du.update(t, 1, (.2, y, 0)); bi(t, lambda i, t: ((-9 + 1.8 * i * .8 + t, 42 + 2 * (i % 3), 13 + .9 * (i % 4)), (1, .3, .05)))
        cam(u, (-1.9, y - 5.2, .75), (1.7, y - 6.6, 2.3), (0, y + 3, 1.9), (.1, y + 4, 1.9), 25, (.03, -.02), .012, t)
    return up


@shot
def l01g(D):
    mood("dusk", dens=.0045, rot=(64, 0, 150)); ground(sand(), 400, 140, .2); gatewall(0, 7, 7.5); town(((-45, 45), (-70, -6)), 90, 3, size=(5, 8), h=(6, 11), domes=5, lit=.1); g, gait = beast("donkey", (0, 0, 0), UP, load="packs"); s = person("sheikh", (0, 0, 0), UP); r = random.Random(3); P = []
    for k in range(300):
        y = 9 - 50 * (k / 300) ** .9; w = 2.2 + (1.6 if y < 0 else .22 * (y + 3)) ; P.append((r.uniform(-1, 1) * min(w, 2.7 if -3 < y < 3 else 7), y))
    L, mv = crowd("civil", P, UP, 4, 8, .2); du = dust(26, lambda r: (r.uniform(-6, 6), r.uniform(0, 22), .1), life=3, size=1.6, rise=.4, c=(.9, .62, .40))
    def up(t, u):
        v = 2.6 * t
        for o, p in zip(L, P):
            y = p[1] + v; f = 1 + .10 * max(0, y); o.location.x = (p[0] if abs(p[0]) < 2.9 else p[0] * (.42 if y < 3 else .42 + .58 * smooth(y, 3, 16))) * (1 if y < 3 else min(1.9, f)); o.location.y = y; o.location.z = .05 * abs(math.sin(t * 6 + p[0] * 9)); o.rotation_euler.x = .04 * math.sin(t * 6 + p[0] * 9)
        ys = 15 + 1.5 * t; g.location = (.5, ys + 1.5, 0); gait(t, .9); s.location = (-.5, ys, 0); du.update(t); cam(u, (1.5, ys + 8.5, 2.4), (5, ys + 9, 8.5), (0, ys, 1.4), (0, 8, 0), 25, (0, .06), .02, t)
    return up


@shot
def l01h(D):
    mood("room", dens=.018); m = mat("dkstone", (.44, .33, .24), (.28, .19, .13), .9, 0, 1, .4); n = 7; obj(boxes([((0, .5 * k, .11 + .22 * k), (6, 4 - .0 * k, .22)) for k in range(n)], .02, "steps"), m); rd = cloth((.48, .04, .05), "redv"); obj(boxes([((0, -1.5 + .5 * k - .005, .11 + .22 * k), (1.7, .02, .23)) for k in range(n)] + [((0, -1.26 + .5 * k, .225 + .22 * k), (1.7, .5, .02)) for k in range(n)], .004, "carp"), rd); ztop = .22 * n
    pd = empty("ped", None, (0, 2.1, ztop)); obj(lathe([(.42, 0), (.40, .08), (.28, .16), (.26, .62), (.38, .72), (.38, .78)], 28, "pdm"), m, parent=pd); obj(boxes([((0, 0, .84), (.62, .62, .16))], .07, "cush"), rd, parent=pd); light("AREA", (-1.5, -1.2, 6), 420, (1, .74, .42), .8, target=(0, 1.8, 2)); light("AREA", (3, 4, 4), 260, (.45, .62, 1), 1.5, target=(0, 1, 1.4)); c = crown(None, k=1.15); T = D * .46; mo = motes(((-2, 2), (-2, 3), (.5, 4)))
    B = [Vector((0, 2.1, ztop + .93))] + [Vector((.10 * k * (1 if k % 2 else .4), 1.7 - .5 * k * 1.0, max(.24, ztop - .22 * k) + .02)) for k in range(1, 7)]; dt = .27; tn = glow("rim", (1, .7, .3), 1)
    def up(t, u):
        e = t - T
        if e < 0: c.location = B[0] + Vector((.02 * math.sin(t * 31), .02 * math.cos(t * 27), .012 * abs(math.sin(t * 33)))) * smooth(u, .10, .44); c.rotation_euler = (.10 * smooth(u, .15, .45) * math.sin(t * 19), .08 * math.sin(t * 17) * smooth(u, .15, .45), t * .1)
        else:
            k = min(len(B) - 2, int(e / dt)); f = min(1, e / dt - k); p = B[k].lerp(B[k + 1], f); p.z += .32 * 4 * f * (1 - f) * (.9 ** k); c.location = p + Vector((0, 0, .20 * min(1, e * 3))); a = min(e, dt * 6); c.rotation_euler = (a * 7.2, a * 1.6, a * 2)
        mo.update(t); y = c.location.y; cam(u, (-1.1, -.9, 2.5), (.9, -3.9, .75), (0, 2.1, 2.5), (0, lerp(2, y, .8), 1.0), 27, (-.04, .05), .01, t)
    return up


@shot
def l01i(D):
    mood("dusk", dens=.007, rot=(68, 0, -65)); hf = lambda x, y: 1.4 * np.sin(x * .07 + 1) * np.cos(y * .05) + 6 * np.clip((np.abs(x) - 14) / 30, 0, 1) * fbm(x, y, 4, 3, .03)  # noqa: E731
    terrain(hf, (-120, 120), (-30, 260), (150, 180), sand(), True); sunball((-46, 220, 20), 9, (1, .58, .22), 8); H = []
    for i, (x, y) in enumerate(((0, 0), (-3.2, -4.5), (3.0, -4), (-6, -9.5), (5.8, -9), (0, -9), (-2.6, -14), (3, -14))): g, ga = beast("horse", (0, 0, 0), UP, [(.28, .15, .08), (.10, .07, .06), (.72, .66, .58), (.40, .22, .10)][i % 4] if i else (.86, .83, .78), ("emir" if i == 0 else "soldier", i), i); H.append((g, ga, x, y, i))
    bn = [banner((0, 0, 0), RICH[k], 4.2, 1.7, .9, k, facing=-UP) for k in (0, 1)]; du = [dust(13, lambda r: (r.uniform(-.8, .8), -1.2, .1), life=1.3, size=.9, rise=.9, spread=.6, c=(.92, .64, .42), seed=i) for i in range(8)]
    def up(t, u):
        v = 13 * t; z = lambda x, y: float(hf(np.array([x]), np.array([y]))[0])  # noqa: E731
        for (g, ga, x, y, i), d in zip(H, du): yy = 20 + y + v + .6 * math.sin(t * 1.1 + i); g.location = (x, yy, z(x, yy)); ga(t, 2.0, 1); d.update(t, 1, (x, yy, g.location.z))
        for b, (i, s) in zip(bn, ((3, .5), (4, .5))): g = H[i][0]; b(t, (g.location.x + s, g.location.y, g.location.z + .8))
        y = 20 + v; cam(u, (-5.0, y + 3.4, 1.3), (3.2, y - 21, 5.0), (.5, y - 1.5, 1.7), (0, y + 6, 1.6), (23, 26), (.06, -.05), .06, t)
    return up


def alley():
    mood("night", dens=.03, sun=.9, rot=(30, 0, 55)); pv = mat("cob", (.34, .29, .25), (.20, .17, .15), .6, 0, 1, .5, rand=.3); r = random.Random(3); obj(boxes([((x * .42 + (.2 if y % 2 else 0), y * .42, r.uniform(-.06, -.03)), (.39, .39, .1)) for x in range(-5, 6) for y in range(-20, 14)], .05, "cob"), pv); wl = mat("alw", (.50, .38, .27), (.34, .24, .17), 1, 0, 1.4, .8); W = []
    for s in (-1, 1): o, _ = stone_wall(18, 7, .8, .7, .36, 4 + s, False, material=wl); o.location = (s * 2.35, 0, 0)
    arch_wall(5.5, 7, 1.5, 2.9, .8, 5.4, .7, .36, 8, wl); g, op = arch_door(1.5, 2.85); g.location = (0, 5.3, 0); return g, op


@shot
def l01j(D):
    g, op = alley(); gl = light("AREA", (0, 5.0, .06), 40, (1, .55, .2), .8, target=(0, 2, 0)); obj(boxes([((0, 5.22, .02), (1.35, .05, .04))], 0), glow("slit", (1, .6, .2), 7)); s = saber(None, 1.35); lw = light("AREA", (-1.6, -1, 4), 320, (.55, .7, 1), .8, target=(0, 1.5, 1.4)); light("AREA", (1.8, 2.5, 3.2), 60, (1, .6, .3), .5, target=(0, 1.0, 1.5)); tr = torches([(-1.8, 4.3, .6)], 2.0, 60, .28); mo = motes(((-1.5, 1.5), (-1, 5), (.3, 3)))
    def up(t, u):
        y = lerp(-3.2, 2.0, smooth(u, 0, 1)); st = .04 * math.sin(t * 5.4); tr(t); mo.update(t)      # بعين حامل السيف: النصل يتقدم نحو الباب
        d = Vector((lerp(-.30, -.12, u), 1, lerp(1.1, .28, smooth(u, .1, .7)))); s.location = (.36 + .01 * wob(t, 1, 4), y + .95, 1.24 + st * .6); s.rotation_euler = (d.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(R(70), 3, "Z")).to_euler()
        look((.02 + .03 * math.sin(t * 2.7), y, 1.62 + st), (-.02, 5.3, 1.42), 23, .02 * math.sin(t * 2.7), t=t)
    return up


@shot
def l01k(D):
    g, op = alley(); op(1.9); light("AREA", (0, 7.2, 1.7), 900, (1, .66, .32), 1.5, target=(0, 0, .6)); obj(boxes([((0, 8.2, 1.5), (4, .1, 4))], 0), glow("inside", (1, .62, .28), 2.0)); p = person("sheikh", (0, 5.75, 0), UP); light("AREA", (-1.5, -2.0, 3.0), 210, (.6, .74, 1), .8, target=(0, .5, 0))
    s = saber(None, 1.55); T = D * .50; light("AREA", (1.1, -1.4, 1.6), 90, (.8, .9, 1), .5, target=(0, .4, .5)); H = [(T, 0), (T + .34, 1), (T + .54, 2)]; sp = [Swarm(34, "spark", lambda r: (.05, .5, .05), .6, .018, 0, 0, 5 + i, gravity=7, start=a, once=True, vel=lambda r: (r.uniform(-2.4, 2.4), r.uniform(-2.4, 1), r.uniform(.5, 3))) for a, i in H[:2]]; ds = Swarm(14, "smoke", lambda r: (r.uniform(-.3, .3), .5, .05), 1.4, .25, 0, 0, 7, color=(.6, .46, .32), start=T, once=True, vel=lambda r: (r.uniform(-.8, .8), r.uniform(-.8, .3), r.uniform(.05, .4))); mo = motes(((-1.5, 1.5), (-1, 5), (.3, 3)))
    def up(t, u):
        e = t - T
        if e < 0: k = clamp(t / T); q = clamp((k - .42) / .58); s.location = (.12 + .01 * math.sin(t * 24) * (1 - q), .5, 1.75 - 1.62 * q * q); s.rotation_euler = (R(150) + .02 * math.sin(t * 29) + 1.9 * q, .1, .4 + q)
        else:
            b = .30 * math.exp(-e * 3.2) * abs(math.sin(e * 9.2)); f = 1 - math.exp(-e * 6); s.location = (.12 - .2 * f, .5 - .22 * f, .06 + b); s.rotation_euler = (R(150) + 1.9 + (R(270) - R(150) - 1.9) * f + .5 * b, .1 - .1 * f, 1.4 + .5 * f)
        [x.update(t) for x in sp]; ds.update(t); mo.update(t); sh = math.exp(-e * 8) if e > 0 else 0; cam(u, (-.55, -2.2, 1.45), (.45, -1.9, .42), (.05, 1.5, 1.35), (-.05, 2.4, .72), 24, (-.04, .03), .005 + .04 * sh, t, (.1, .9))
    return up


@shot
def l01l(D):
    g, op = alley(); op(1.9); light("AREA", (0, 7.2, 1.9), 1000, (1, .66, .32), 1.5, target=(0, 0, .6)); obj(boxes([((0, 8.2, 1.5), (4, .1, 4))], 0), glow("inside", (1, .62, .28), 2.0)); p = person("sheikh", (.0, 5.0, 0), UP * .55); n = person("emir", (-.1, 2.2, -.58), UP, 0); s = saber(None, 1.2, (.75, 1.55, .05), (R(90), 0, 2.2)); light("AREA", (-1.7, -1.4, 3.4), 110, (.5, .66, 1), .8, target=(0, 1.8, .6)); mo = motes(((-1.5, 1.5), (-1, 5), (.3, 3)), 80); sf = shaft((0, 6.6, 2.4), (0, .4, .2), .7, 1.6, (1, .66, .32), .9, .16)
    def up(t, u):
        n.rotation_euler = (0, .10 + .05 * math.sin(t * 6) * (1 - smooth(u, .3, .6)) + .10 * smooth(u, .55, .7), UP); n.location.z = -.58 + .012 * math.sin(t * 6); p.rotation_euler.z = R(75) + .05 * math.sin(t); mo.update(t); cam(u, (1.35, -1.9, .95), (-.95, -.9, 1.5), (0, 3.4, 1.15), (0, 4.4, 1.25), 24, (.03, -.02), .004, t)
    return up


@shot
def l01m(D):
    mood("room", dens=.015); ground(mat("dkfl", (.20, .14, .10), (.12, .08, .06), .6, 0, 2, .4), 40, 60, .0); light("AREA", (-2, -2.5, 4.5), 330, (1, .76, .44), .8, target=(0, 0, .3)); light("AREA", (3, 2, 3), 220, (.45, .62, 1), 1, target=(0, 0, .3)); coin_pile(420, .85, .50, 3, None, (0, .55, 0), 1.3); scroll(None, (.62, -.55, .07), (0, 0, .25), 1.5); sh = []
    for s in (-1, 1):      # قيد حديد بطوقين
        g = empty("shk", None, (s * .30 - .25, -.50, .10)); obj(torus(.15, .030, 30, 10, "cuff"), iron(), parent=g); obj(boxes([((0, -.16, 0), (.10, .07, .09))], .012, "cufl"), iron(), parent=g); sh.append((g, s))
    ln = chain(9, .038); cs = [(coin(k=1.3), i) for i in range(34)]; r = random.Random(2); V = [(r.uniform(-.7, .7), r.uniform(0, 1.1), r.random(), r.uniform(6, 14)) for _ in cs]; mo = motes(((-1.5, 1.5), (-1.5, 1.5), (.1, 2)))
    def up(t, u):
        h = .34 * smooth(u, .05, .45)
        for g, s in sh: g.location = (s * .30 - .22, -.55, .06 + h + .02 * math.sin(t * 3 + s)); g.rotation_euler = (.45 * h * 3 + .1 * math.sin(t * 2.4), s * .25, .2 * s)
        set_chain(ln, sh[0][0].location + Vector((.15, 0, 0)), sh[1][0].location - Vector((.15, 0, 0)), .06 + .02 * math.sin(t * 4)); mo.update(t)
        for (o, i), (x, y, a, w) in zip(cs, V):
            z = 2.4 - 3.4 * (((t * .55 + a) % 1) ** 2); fl = .5 * (1 - min(1, math.hypot(x, y - .55) / .85)); o.location = (x, y, max(fl + .02, z)); o.rotation_euler = (t * w, t * w * .6, 0) if z > fl else (.3, .2, i)
        cam(u, (1.1, -2.1, 1.15), (-.35, -1.75, .62), (.1, .2, .30), (-.1, -.1, .36), 29, (.05, -.02), .003, t)
    return up


@shot
def l01n(D):
    mood("noon", dens=.005, rot=(44, 0, -46)); square(0, 110, 8); h = stage(); E = [person("emir", (-4.2 + 1.4 * i, 6.3, h), -UP, i) for i in range(7)]; A, _ = crowd("civil", grid(9, 3, 1.2, 1.2, 0, -.6, 3, .3), UP, 5); piles = []; T = [D * (.05 + .125 * i) for i in range(7)]; s = person("sheikh", (4.9, 3.1, 0), R(140)); light("AREA", (-3, -2, 6), 260, (1, .84, .6), 2, target=(0, 6, 1.5))
    for i in range(7): piles.append(coin_pile(54, .34, .30, i, None, (-4.2 + 1.4 * i, 5.0, h), 1.3))
    br = [[obj(torus(1, .27, 14, 7, "ring"), iron(), scale=(.085, .055, .055)) for _ in range(8)] for _ in range(7)]; fl = [Swarm(18, "spark", lambda r, i=i: (-4.2 + 1.4 * i, 5.7, h + 1.0), .7, .03, 0, 0, i, gravity=6, start=T[i], once=True, vel=lambda r: (r.uniform(-2, 2), r.uniform(-2, 0), r.uniform(.5, 3))) for i in range(7)]; r = random.Random(4); V = [[(r.uniform(-1.6, 1.6), -r.uniform(.3, 2), r.uniform(.6, 2.6)) for _ in range(8)] for _ in range(7)]
    def up(t, u):
        for i in range(7):
            e = t - T[i]; k = pop(e, .05, .35); piles[i].scale = (max(.001, k),) * 3; fl[i].update(t); E[i].rotation_euler = (0, .07 * (1 - smooth(e, 0, .3)), -UP)
            for j, o in enumerate(br[i]):       # القيد يتفكك حلقة حلقة
                a = (j / 7 - .5); p = Vector((-4.2 + 1.4 * i + a * .62, 5.68, h + .98 - .14 * (1 - 4 * a * a)))
                if e > 0: v = V[i][j]; p += Vector((v[0] * e, v[1] * e, v[2] * e - 4.9 * e * e)); p.z = max(p.z, h + .05)
                o.location = p; o.rotation_euler = (math.pi / 2 * (j % 2) + 9 * max(0, e) * (p.z > h + .06), a * 1.1, 0)
        x = lerp(-4.2, 3.0, smooth(u, 0, .85)); cam(u, (x - 1.2, 1.4, 2.5), (x * .15, -4.9, 4.0), (x, 6, 1.7), (.2, 6, 1.4), 25, (-.03, .02), .01, t, (.55, 1)) if u > .55 else look((lerp(-4.2, 3.0, smooth(u, 0, .85)) - 1.2, 1.4, 2.5), (x, 6, 1.7), 25, -.03, shake=.01, t=t)
    return up


@shot
def l01o(D):
    mood("dusk", dens=.0035, rot=(78, 0, 176), sun=4.5); cairo(6, 300); K_ = [o for o in bpy.data.objects if o.parent is None and o.type in ("MESH", "EMPTY")]; [setattr(o.location, "z", o.location.z - 15) for o in K_]; o, _ = stone_wall(60, 15, 3, 1.3, .65, 7, False); o.rotation_euler = (0, 0, UP); o.location = (0, -42, -15); obj(boxes([((x * 1.7, -40.9, .35), (.95, .5, .75)) for x in range(-16, 17) if abs(x) > 1], .05), stone())
    s = person("sheikh", (0, -42.0, -.05), UP); ck = []; sunball((6, 260, 20), 15, (1, .55, .20), 7); cl = clouds(9, ((-120, 120), (200, 260), (40, 90)), (10, 20), 7, (1, .60, .36)); bi = bird_flock(11, 6, .55); light("AREA", (-3, -46, 3.5), 90, (.55, .68, 1), 1.5, target=(0, -42, 1)); mo = Swarm(40, "spark", lambda r: (r.uniform(-4, 4), -42 + r.uniform(-3, 5), r.uniform(0, 4)), 5, .012, .1, .3, 4)
    def up(t, u):
        s.rotation_euler = (0, .02 * math.sin(t * 1.5), UP + .03 * math.sin(t)); cl(t, 1.5); mo.update(t); bi(t, lambda i, t: ((-16 + 3.5 * t + 1.9 * (i % 6), -8 + 2.4 * (i % 4), 7 + .9 * (i % 5)), (1, .25, .05))); cam(u, (.9, -45.4, 1.15), (-.7, -50.5, 3.0), (.1, -38, 1.55), (0, -30, 1.35), 25, (.03, -.01), .004, t)
    return up


if __name__ == "__main__":
    FPS.update(l01i=25, l01k=25, l01h=25)
    lcli()
