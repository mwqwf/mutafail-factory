# -*- coding: utf-8 -*-
"""لقطات h02: عباس بن فرناس. الطائر من الخلف أو من أعلى دائماً، بلا وجه."""
from common import *  # noqa: F403


def feather_mesh(n=9):
    """ريشة مقوّسة بساق: طولها على +y وعرضها على x."""
    v, f = [], []
    for k in range(n + 1):
        s = k / n; w = .5 * math.sin(math.pi * min(1, s * .92 + .06)) ** .55 * (1 - .25 * s); z = .10 * math.sin(s * math.pi) - .10 * s * s
        v += [(-w * .55, s, z - .05 * w), (0, s, z + .03), (w, s, z - .07 * w)]
    for k in range(n):
        b = 3 * k; f += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
    return mesh_from(v, f, "feather", True)


def fmat(name="featherm", c=(.93, .90, .84), c2=(.70, .64, .56)): return mat(name, c, c2, .75, 0, 2.2, .35, (9, .6, 1), rand=.10)
def silk(): return mat("silk", (.80, .62, .30), (.66, .48, .20), .45, 0, 1.2, .15, rand=.05)


def wing(side, parent, feathers=True, span=4.4):
    """جناح: أضلاع خشب وحرير وثلاثة صفوف ريش. الطرف على x*side، والطائر وجهه +y."""
    g = empty("wing", parent); s = side
    bone = [(0, .35, 0), (1.3 * s, .78, .16), (2.7 * s, .74, .20), (span * s, .22, .06)]
    obj(tube(bone, [.075, .065, .05, .025], 8, "bone%d" % s), wood(), parent=g)
    def at(q):
        q *= 3; i = min(2, int(q)); return Vector(bone[i]).lerp(Vector(bone[i + 1]), q - i)
    v, f = [], []
    for k in range(13):
        q = k / 12; p = at(q); L = lerp(1.5, .7, q ** 1.5)
        v += [p, p + Vector((.05 * s, -L * .5, -.16 if feathers else .08)), p + Vector((.12 * s, -L, -.42 if feathers else -.02))]
    for k in range(12):
        b = 3 * k
        for j in range(2):
            q = (b + j, b + j + 3, b + j + 4, b + j + 1); f.append(q if s > 0 else q[::-1])
    obj(mesh_from(v, f, "silk%d" % s, True), silk(), (0, 0, -.02), parent=g)
    F = []
    fm = K._M("feather", feather_mesh)
    for row, (n, L0, L1, back, z, w) in enumerate(((17, 1.9, 2.5, .25, -.06, .30), (15, 1.15, 1.45, .12, .03, .28), (14, .65, .75, .0, .10, .24))):
        for k in range(n):
            q = (k + .5) / n; p = at(q) + Vector((0, -back, z)); fan = lerp(.02, 1.12 if row == 0 else .75, q ** 1.9) * s
            L = lerp(L0, L1, math.sin(q * 2.2)) if row else lerp(L0, L1, q)
            o = obj(fm, fmat("featherm%d" % row, *(((.90, .87, .80), (.62, .55, .46)), ((.95, .92, .87), (.78, .72, .63)), ((.98, .95, .90), (.86, .80, .71)))[row]), p, (-.06 * row, 0, math.pi + fan), (w * 1.15, L, 1), g)
            F.append((o, p.copy(), (-.06 * row, 0, math.pi + fan), (w * 1.15, L, 1), q, row))
            if not feathers:
                o.hide_render = True
    return g, F


def flyer(tailgap=False, body=True):
    """رجل بجناحين في وضع الطيران: الرأس إلى +y، والظهر إلى +z."""
    g = empty("flyer"); wl, fl = wing(-1, g); wr, fr = wing(1, g)
    wl.location, wr.location = (-.16, .2, .14), (.16, .2, .14); legs = []
    if body:
        robe = mat("robe", (.13, .34, .36), (.08, .22, .25), .8, 0, 3, .3); robe2 = mat("sash", (.72, .42, .14), (.5, .28, .09), .7); turb = mat("turban", (.94, .90, .82), (.78, .73, .64), .8, 0, 4, .4)
        obj(lathe([(.02, -1.05), (.24, -1.0), (.27, -.6), (.25, -.2), (.29, .2), (.33, .5), (.20, .72), (.10, .80)], 18, "torso"), robe, rot=(-math.pi / 2, 0, 0), scale=(1, .8, 1), parent=g)
        obj(torus(.262, .05, 22, 8, "belt"), robe2, (0, -.15, 0), (math.pi / 2, 0, 0), (1, .82, 1.5), g)
        obj(ball(.155, 16, "head"), mat("skin", (.44, .28, .18), (.38, .24, .15), .8), (0, .95, .02), parent=g)
        for i in range(4):
            obj(torus(.165 - .022 * i, .062, 20, 8, "tb%d" % i), turb, (0, .90 + .065 * i, .06 + .035 * i), (-math.pi / 2 + .45 + .10 * i, 0, .2 * i), 1, g)
        obj(ball(.14, 14, "tbc"), turb, (0, 1.02, .13), parent=g)
        for s in (-1, 1):
            l = empty("leg", g, (.13 * s, -.95, 0)); legs.append(l)
            obj(tube([(0, 0, 0), (.03 * s, -.5, 0), (.03 * s, -1.0, -.02)], [.155, .13, .085], 10, "legm%d" % s), mat("trous", (.80, .74, .62), (.62, .56, .45), .85, 0, 4, .3), parent=l)
            obj(ball(.085, 10, "foot"), mat("shoe", (.30, .17, .09), (.2, .1, .05), .7), (.03 * s, -1.08, -.03), (0, 0, 0), (.9, 1.7, .8), l)
            obj(tube([(.25 * s, .45, .02), (.8 * s, .72, .03), (1.35 * s, .88, .09)], [.095, .07, .05], 8, "arm%d" % s), robe, parent=g)
    def pose(t, beat=.8, f=3.0, base=.10, k=1.0):
        w = base + .24 * beat * math.sin(t * f)
        wl.rotation_euler = (.05 * math.cos(t * f) * beat, w, 0); wr.rotation_euler = (.05 * math.cos(t * f) * beat, -w, 0)
        for F in (fl, fr):
            for o, p, r, s, q, row in F:
                o.rotation_euler = (r[0] - .22 * beat * q * math.cos(t * f) + .035 * math.sin(t * 13 + q * 17 + row), r[1], r[2])
        for i, l in enumerate(legs):
            l.rotation_euler = (.10 * math.sin(t * 2.3 + i * 2), 0, .05 * (1 if i else -1))
    return g, pose, fl + fr


def face(g, loc, d, bank=0.0):
    g.location = loc; e = Vector(d).to_track_quat("Y", "Z").to_matrix().to_4x4() @ Matrix.Rotation(bank, 4, "Y"); g.rotation_euler = e.to_euler()


def day(top=(.10, .30, .66), hor=(.80, .74, .62), power=.95, dens=.0022, fogc=(.66, .70, .74), rot=(48, 0, -35), sun=5.0, col=(1, .86, .66)):
    sky(top, hor, power=power); fog(fogc, dens); return light("SUN", (0, 0, 80), sun, col, .015, tuple(R(a) for a in rot))


def house_items(r, x, y, w, d, h, rot):
    c, s = math.cos(rot), math.sin(rot); P = lambda a, b: (x + a * c - b * s, y + a * s + b * c)  # noqa: E731
    return [((x, y, h / 2), (w, d, h), (0, 0, rot))], [((*P(0, 0), h + .22), (w + .5, d + .5, .5), (0, 0, rot))], [((*P(a, -d / 2 - .02), h * .55), (.5, .1, .8), (0, 0, rot)) for a in np.arange(-w / 2 + .9, w / 2 - .3, 1.5)] + [((*P(w / 2 + .02, b), h * .55), (.1, .5, .8), (0, 0, rot)) for b in np.arange(-d / 2 + .9, d / 2 - .3, 1.5)]


def river_x(y): return 18 * math.sin(y * .018 + .6) + 10


def cordoba(hill=True, n=620, seed=2, trees=420, far=230):
    """قرطبة من الجو: بيوت بيض بسقوف قرميد ونهر وجسر ونخل وهضبة الرصافة. y شمالاً."""
    def hf(x, y):
        h = 2.2 * (fbm(x, y, 5, 3, .02) - .5); rx = 18 * np.sin(y * .018 + .6) + 10
        return h - 3.0 * np.exp(-((x - rx) / 9) ** 2) + np.clip((np.abs(x) - 120) / 90, 0, 1) * 34 * fbm(x, y, 9, 4, .02, True) + np.clip((y - 150) / 110, 0, 1) * 50 * fbm(x, y, 8, 4, .018, True)
    terrain(hf, (-260, 260), (-150, 330), (200, 190), mat("field", (.34, .38, .15), (.52, .42, .22), 1, 0, .05, .3, detail=8), True)
    wt = mat("water", (.10, .30, .36), (.07, .22, .30), .12, .2, .15, .25); obj(mesh_from([(-200, -160, -.95), (260, -160, -.95), (260, 340, -.95), (-200, 340, -.95)], [(0, 1, 2, 3)], "river"), wt)
    r = random.Random(seed); W, T, D, pos = [], [], [], []
    for _ in range(n * 3):
        if len(pos) >= n:
            break
        y = r.uniform(-70, 130); x = river_x(y) + r.choice((-1, 1, -1)) * r.uniform(13, 74); w, d = r.uniform(4, 7.5), r.uniform(4, 7.5)
        if any(abs(x - a) < (w + c) / 2 + .7 and abs(y - b) < (d + e) / 2 + .7 for a, b, c, e in pos[-260:]) or abs(x - river_x(0) + 46) < 15 and abs(y - 34) < 15:
            continue
        pos.append((x, y, w, d)); a, b, c = house_items(r, x, y, w, d, r.uniform(2.8, 5.6), r.uniform(-.14, .14)); W += a; T += b; D += c
    obj(boxes(W, .05, "houses"), mat("lime", (.92, .87, .77), (.78, .71, .60), .95, 0, .5, .2)); obj(boxes(T, .10, "roofs"), mat("tile", (.66, .27, .13), (.48, .18, .09), .9, 0, 1.2, .5)); obj(boxes(D, 0, "wins"), mat("dwin", (.10, .08, .07), (.06, .05, .05), .9))
    mx, my = river_x(0) - 46, 34       # المسجد الجامع: صفوف سقوف متوازية وصحن
    obj(boxes([((mx, my, 4), (26, 26, 8))], .1), mat("mstone", (.80, .66, .46), (.64, .50, .33), .9, 0, .6, .3)); obj(boxes([((mx - 11.5 + 2.1 * i, my - 4, 8.5), (1.7, 17, 1.0)) for i in range(12)], .25), mat("tile")); obj(boxes([((mx, my + 9, 8.05), (22, 6.5, .1))], 0), mat("court", (.86, .78, .62), (.76, .66, .5), .9))
    B = []                              # الجسر الروماني
    for i in range(17):
        x = river_x(6) - 17 + i * 2.15; B.append(((x, 6, 2.5), (2.2, 3.4, .7))); B += [((x, 6 + q, 3.1), (2.2, .3, .6)) for q in (-1.6, 1.6)]
        if i % 2 == 0:
            B.append(((x, 6, .6), (1.0, 3.2, 3.6)))
    obj(boxes(B, .05, "bridge"), stone())
    tv, leaf = K._M("treeb", lambda: ball(1, 9, "treeb")), mat("leaf", (.16, .28, .09), (.08, .16, .05), .95, 0, 1.5, .9, rand=.4)
    for _ in range(trees):
        y = r.uniform(-120, 170); x = river_x(y) + r.choice((-1, 1)) * (r.uniform(10.5, 14) if r.random() < .35 else r.uniform(60, 130)); q = r.uniform(1.0, 2.4); obj(tv, leaf, (x, y, q * .8), (0, 0, r.random() * 6), (q, q, q * r.uniform(1, 1.6)))
    return hf


def speedlines(n=26, seed=2, color=(1, 1, 1), box=((-7, 7), (-10, 14), (-5, 5))):
    """خطوط هواء رفيعة تمر بالمشاهد."""
    r = random.Random(seed); L = [(obj(K._M("wind", lambda: tube([(0, -1, 0), (0, 0, 0), (0, 1, 0)], [.002, .012, .002], 5, "wind")), glow("wind", color, 1.2, .5, by_object=True), scale=(1, r.uniform(1, 2.6), 1)), [r.uniform(*b) for b in box], r.uniform(14, 24)) for _ in range(n)]
    def up(t, c=(0, 0, 0), k=1.0):
        for o, p, v in L:
            span = box[1][1] - box[1][0]; y = box[1][0] + (p[1] - box[1][0] - t * v) % span
            o.location = (c[0] + p[0], c[1] + y, c[2] + p[2]); o.color = (*color, .38 * k); o.hide_render = k < .02
    return up


@shot
def h02a(D):
    day((.09, .26, .62), (1.0, .66, .36), dens=.0026, rot=(62, 0, 160), sun=4.5); cordoba(n=420)
    light("SUN", (0, 0, 80), 2.4, (.75, .85, 1), .2, (R(150), 0, 0)); obj(ball(13, 28, "sunball"), glow("sunball", (1, .78, .42), 9), (-40, 320, 86))
    g, pose, _ = flyer(); cl = clouds(12, ((-130, 130), (120, 260), (50, 110)), (9, 20), 5, (1, .86, .74), alpha=.6); sl = speedlines(30); bi = bird_flock(8, 3, .55)
    def up(t, u):
        cy = -20 + 9 * t; y = cy + lerp(2.1, 9.5, u ** .9); z = 41 + 2.6 * math.sin(u * 2.4) - 1.5 * (1 - u); x = 1.6 * math.sin(u * 3)
        face(g, (x, y, z), (.12 * math.cos(u * 3), 1, .10 * math.cos(u * 2.4)), .22 * math.sin(u * 5 + .4)); pose(t, 1.1, 5.2, .12)
        cl(t, 2); sl(t, (0, y - 4, z)); bi(t, lambda i, t: ((-9 + 2.6 * i, y + 9 + 2 * (i % 3), z - 4 + .9 * (i % 4) + .3 * math.sin(t * 2 + i)), (.05, 1, .05)))
        look((x * .5, cy, z - lerp(2.3, -2.6, smooth(u, .1, .9))), (x * .8, cy + 10, z + lerp(1.2, -1.9, smooth(u, 0, .8))), 21, lerp(.16, -.12, u), shake=.10, t=t)
    return up


@shot
def h02b(D):
    sky((.02, .05, .09), (.05, .12, .16), power=.7); light("AREA", (-5, -5, 7), 900, (1, .82, .58), 3, target=(0, 0, 0)); light("AREA", (6, 4, 3), 700, (.35, .7, 1), 3, target=(0, 0, 0)); light("AREA", (0, -3, -6), 160, (1, .6, .3), 5, target=(0, 0, 0))
    g, pose, _ = flyer(body=False); g.scale = (.72,) * 3
    obj(tube([(0, .8, 0), (0, -1.1, 0)], .07, 10), wood(), parent=g); obj(boxes([((0, .1, 0), (.5, .12, .12)), ((0, -.5, 0), (.42, .1, .1))], .02), wood(), parent=g)
    q = empty("gap", g, (0, -2.1, 0)); ga = glow("gap", (1, .42, .10), 3.5)
    pts = [Vector((-.16, .95, 0)), Vector((.16, .95, 0)), Vector((.95, -1.05, 0)), Vector((.5, -1.35, 0)), Vector((0, -1.45, 0)), Vector((-.5, -1.35, 0)), Vector((-.95, -1.05, 0)), Vector((-.16, .95, 0))]
    for a, b in zip(pts, pts[1:]):       # شكل متقطع مكان ما نُسي
        m = max(2, round((b - a).length / .27))
        for k in range(m):
            obj(tube([a.lerp(b, (k + .15) / m), a.lerp(b, (k + .7) / m)], .028, 6), ga, parent=q)
    du = Swarm(60, "spark", lambda r: (r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-4, 4)), 6, .016, .1, .2, 9)
    def up(t, u):
        g.rotation_euler = (R(62), 0, lerp(-.9, .35, smooth(u))); pose(t, .35, 2.2, .06); du.update(t); k = pop(u, .30, .48); q.scale = (max(.001, k * (1 + .05 * math.sin(t * 7))),) * 3
        c = smooth(u); look((0, lerp(-9.6, -7.4, c), lerp(1.8, .9, c)), (0, 0, lerp(-.1, -.45, c)), 25, lerp(.75, .42, c), t=t)
    return up


@shot
def h02c(D):
    sky((.03, .05, .10), (.10, .09, .10), power=.6); fog((.20, .13, .08), .012); obj(boxes([((0, 0, -.1), (6, 3.4, .2)), ((0, -1.62, -.25), (6, .15, .3))], .03), wood()); br = mat("brass", (.90, .58, .20), (.66, .38, .11), .28, .9, 3, .2)
    light("AREA", (-3.4, 2.6, 4.2), 240, (1, .78, .48), 1.0, target=(0, 0, 0)); light("AREA", (3, -3, 3), 70, (.5, .7, 1), 2, target=(0, 0, 0)); cn = light("POINT", (1.5, .75, .95), 26, (1, .5, .18), .05)
    def gear(R0, n, th=.07):
        v = lathe([(R0 * .30, -th), (R0 * .9, -th), (R0 * .9, th), (R0 * .30, th)], 40, "gr%.2f" % R0, cap=False, shade=False); g = empty("gear"); obj(v, br, parent=g)
        obj(boxes([((R0 * .97 * math.cos(a), R0 * .97 * math.sin(a), 0), (R0 * .18, TAU * R0 / n * .48, th * 1.9), (0, 0, a)) for a in (TAU * k / n for k in range(n))] + [((0, 0, 0), (R0 * 1.9, .05, th)), ((0, 0, 0), (.05, R0 * 1.9, th))], .008), br, parent=g); return g
    G = [(gear(.52, 20), (-.95, .15, .62), 1, 0), (gear(.33, 13), (-.10, .18, .74), -20 / 13, .1), (gear(.22, 9), (-.62, .17, 1.34), -20 / 9, .2)]
    for g, p, k, a in G:
        g.location = p; g.rotation_euler = (math.pi / 2, 0, 0)
    obj(boxes([((-.95, .32, .31), (.10, .10, .62)), ((-.10, .32, .37), (.1, .1, .74)), ((-.5, .34, .05), (1.5, .35, .1))], .01), wood())
    a = empty("astro", None, (.95, -.15, .62)); obj(lathe([(.01, 0), (.50, 0), (.54, .02), (.54, .06), (.48, .06), (.46, .03), (.01, .03)], 50, "ast"), br, rot=(math.pi / 2, 0, 0), parent=a); obj(torus(.33, .018, 40, 6, "r3"), br, (0, -.05, .06), (math.pi / 2, 0, 0), 1, a); ru = obj(boxes([((0, 0, 0), (.9, .02, .06))], .005), br, (0, -.08, 0), parent=a); obj(torus(.08, .02, 20, 6, "r4"), br, (0, 0, .63), (math.pi / 2, 0, 0), 1, a)
    gl = mat("glassw", (.25, .55, .62), (.18, .42, .50), .08, .1, emit=(.1, .35, .4), power=.25); obj(lathe([(.16, 0), (.17, .7), (.19, .74)], 24, "wc"), br, (.30, .72, 0)); wl = obj(lathe([(.14, 0), (.14, .7)], 24, "ww"), gl, (1.05, .85, 0)); obj(lathe([(.19, 0), (.21, .05), (.165, .08), (.165, .9), (.2, .95)], 24, "cyl"), mat("cglass", (.6, .75, .75), (.5, .66, .68), .1, .4), (-1.75, .72, 0))
    obj(boxes([((.1, -.85, .012), (1.7, 1.0, .015), (0, 0, .08))], 0), mat("paper", (.86, .74, .52), (.70, .55, .34), .95, 0, 2, .2)); dr = mat("ink", (.24, .12, .07), (.18, .09, .05), .9)
    obj(tube([(-.5, -.8, .03), (-.1, -.6, .03), (.1, -.72, .03), (.3, -.6, .03), (.75, -.75, .03)], .010, 6), dr); obj(tube([(-.5, -.8, .03), (-.1, -.9, .03), (.1, -.82, .03), (.35, -.88, .03), (.75, -.75, .03)], .008, 6), dr)
    fm = K._M("feather", feather_mesh); rr = random.Random(3); [obj(fm, fmat(), ((-1.75, -1.05, .05, 2.2), (-1.25, -1.35, .06, 1.7), (1.55, -1.2, .05, -1.9), (1.85, -.5, .06, -2.6), (-1.95, -.35, .05, 2.8))[i][:3], (0, .1, (2.2, 1.7, -1.9, -2.6, 2.8)[i]), (.15, .55, 1)) for i in range(5)]; fl = candle()
    obj(lathe([(.10, 0), (.12, .03), (.05, .06), (.045, .42)], 16), br, (1.5, .75, 0))
    # ظل طائرة حديثة بجناحين مائلين إلى الخلف (المستقيمان يرسمان صليباً) يعبر الطاولة: مجسّم لا تراه الكاميرا، ظله وحده
    pl = obj(mesh_from([(0, 1.7, 0), (.17, 1.35, 0), (.18, .55, 0), (1.95, -.75, 0), (1.95, -1.05, 0), (.18, -.25, 0), (.13, -1.25, 0), (.75, -1.75, 0), (.75, -1.95, 0), (0, -1.65, 0),
                         (-.75, -1.95, 0), (-.75, -1.75, 0), (-.13, -1.25, 0), (-.18, -.25, 0), (-1.95, -1.05, 0), (-1.95, -.75, 0), (-.18, .55, 0), (-.17, 1.35, 0)], [tuple(range(18))], "jet"), iron()); pl.visible_camera = False; pl.scale = (.42,) * 3; su = light("SUN", (0, 0, 9), 5.0, (1, .84, .6), .004, (R(25), 0, R(20)))
    du = Swarm(50, "spark", lambda r: (r.uniform(-2, 2), r.uniform(-1, 1.5), r.uniform(.2, 2.4)), 5, .006, .05, .1, 9)
    def up(t, u):
        for g, p, k, ph in G:
            g.rotation_euler.y = ph + t * .9 * k
        ru.rotation_euler.y = t * .5; wl.scale.z = lerp(.5, 1, u); fl(t, (1.5, .75, .44), 0, 1, .14); cn.data.energy = 26 * (1 + .15 * wob(t, 1, 7)); du.update(t)
        k = clamp((u - .42) / .58); pl.location = (lerp(-1.7, 2.9, k), lerp(-2.0, -1.5, k), 2.6); pl.rotation_euler = (0, 0, R(-80))
        c = smooth(u); look((lerp(-1.3, .4, c), lerp(-2.5, -3.0, c), lerp(1.5, 3.5, c)), (lerp(-.6, .05, c), lerp(.1, -.12, c), lerp(.55, .2, c)), 24, focus=(-.3, 0, .5), fstop=5, t=t)
    return up


@shot
def h02d(D):
    sky((.03, .06, .10), (.08, .10, .12), power=.7); light("AREA", (-4, -4, 6), 760, (1, .80, .52), 2, target=(0, 0, 0)); light("AREA", (5, 3, 4), 520, (.4, .68, 1), 2.5, target=(0, 0, 0))
    g = empty("g"); w, F = wing(1, g); w.location = (-2.0, 0, 0); r = random.Random(4); g.rotation_euler = (R(66), 0, 0)
    S = [(Vector((r.uniform(-3, 7), r.uniform(-5, 4), r.uniform(1.5, 6))), [r.uniform(-3, 3) for _ in range(3)], r.random()) for _ in F]; du = Swarm(50, "spark", lambda r: (r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(-3, 3)), 5, .012, .05, .1, 9)
    fm = K._M("feather", feather_mesh); ex = [(obj(fm, fmat(), (0, 0, 0), scale=(.22, 1.0, 1)), r.uniform(-3, 3), r.uniform(-2, 3), r.random() * 6) for _ in range(16)]
    def up(t, u):
        for (o, p, ro, sc, q, row), (v, a, e) in zip(F, S):
            d = .03 + .62 * (q * .75 + .25 * e) + .05 * row; k = smooth(u, d, d + .20); b = pop(u, d, d + .22)
            o.location = p + v * (1 - b) + Vector((.3 * math.sin(6 * k + e * 9), 0, 0)) * (1 - k); o.rotation_euler = tuple(x + y * (1 - k) for x, y in zip(ro, a)); o.scale = tuple(x * min(1, .55 + .45 * k) for x in sc)
        w.rotation_euler.y = -.06 - .20 * smooth(u, .8, .92) + .1 * math.sin(t * 2); du.update(t)
        for o, x, y, p in ex:
            o.location = (x + .5 * math.sin(t * 1.4 + p), y, 3.4 - ((t * .9 + p) % 7)); o.rotation_euler = (.9 * math.sin(t * 1.6 + p), .8 * math.cos(t * 1.3 + p), p + t * .5)
        c = smooth(u); look((lerp(-.9, .7, c), lerp(-5.6, -8.6, c), lerp(.4, .9, c)), (lerp(-.6, .25, c), 0, lerp(.05, -.15, c)), 25, lerp(.10, -.02, c), t=t)
    return up


@shot
def h02e(D):
    day(rot=(52, 0, -40)); cordoba(); bi = bird_flock(12, 5, .8); cl = clouds(7, ((-60, 60), (-30, 120), (44, 52)), (4, 8), 2, alpha=.45)
    def up(t, u):
        c = smooth(u); y = lerp(-95, -52, c); bi(t, lambda i, t: ((-10 + 2.4 * i, y + 20 + 3 * (i % 3) + 2 * t, 27 + 1.2 * (i % 4)), (.15, 1, 0))); cl(t, 3)
        look((lerp(34, 4, c), y, lerp(62, 33, c)), (lerp(2, 0, c), lerp(8, 30, c), 0), 25, lerp(-.07, .03, c), t=t)
    return up


def hill_scene():
    def hf(x, y):       # هضبة حافتها عند y=0 ثم سفح حاد
        k = np.clip((y + .6 * np.sin(x * .7)) / 9, 0, 1); return 30 * (1 - k ** .6) + .5 * (fbm(x, y, 3, 4, .15) - .5) * (y < 9) - 8 * k
    terrain(hf, (-60, 60), (-50, 40), (150, 150), mat("turf", (.40, .42, .16), (.55, .42, .22), 1, 0, .35, .8), False); return hf


@shot
def h02f(D):
    day((.10, .30, .66), (1.0, .76, .50), rot=(54, 0, -48), sun=5.5, dens=.003); hill_scene(); e = empty("town"); n0 = set(bpy.data.objects); cordoba(n=430, trees=260)
    for o in set(bpy.data.objects) - n0:
        if o.parent is None and o.type == "MESH":
            o.location.y += 95; o.location.z -= 8
    gr = grass(((-9, 9), (-16, -.5)), 1100, (.25, .7), 2, (.42, .44, .16)); gr.location.z = 29.95; g, pose, _ = flyer(); du = [Swarm(16, "smoke", lambda r: (r.uniform(-.3, .3), 0, 0), 1.0, .35, .6, .5, 3, color=(.72, .58, .40))]; sl = speedlines(20, 4)
    ft = Swarm(14, "chunk", lambda r: (r.uniform(-1, 1), -1, 31), 3, .07, 0, 0, 5, gravity=1.2, start=D * .48, once=True, vel=lambda r: (r.uniform(-2, 2), r.uniform(0, 3), r.uniform(0, 2)), color=fmat()); cl = clouds(8, ((-140, 140), (170, 250), (50, 100)), (9, 18), 4, alpha=.6)
    def up(t, u):
        k = smooth(u, .34, .58); run = lerp(-11, -.6, (u / .46)) if u < .46 else -.6 + (u - .46) * D * 8.5
        z = 30 + 1.25 * (1 - k) + .10 * abs(math.sin(t * 10)) * (1 - k) + (2.0 * k - 1.3 * math.sin(clamp((u - .46) / .22) * math.pi) + 7.0 * max(0, u - .64) ** 1.2 * 1.8 if u > .46 else 1.2 * k)
        face(g, (0, run, z), (0, lerp(.35, 1, k), lerp(1, .12, k)) if k < .97 else (0, 1, .28)); pose(t, lerp(.5, 1.5, smooth(u, .3, .5)), lerp(4, 7.5, k), .14)
        du[0].update(t, 1 - smooth(u, .42, .5), (0, run - .4, 30.1)); ft.update(t); sl(t, (0, run, z), smooth(u, .5, .65)); cl(t, 2)
        c = smooth(u, .05, 1); look((lerp(2.8, -2.6, c), run - lerp(5.2, 7.6, c), lerp(30.8, z + 1.5, c)), (0, run + 1.5, lerp(31.3, z + .1, c)), 24, lerp(.05, -.06, c), shake=.07, t=t)
    return up


@shot
def h02g(D):
    day((.10, .26, .58), (1.0, .70, .42), rot=(58, 0, -62), dens=.003); cordoba(); g, pose, _ = flyer(); g.scale = (1.7,) * 3
    N = 46; path = [Vector((lerp(-62, 40, k / N), 6 + 10 * math.sin(k / N * 3), 30 + 11 * math.sin(k / N * math.pi) - 4 * k / N)) for k in range(N + 1)]
    seg = [obj(tube([path[k], path[k].lerp(path[k + 1], .62)], .17, 6), glow("path", (1, .68, .20), 3)) for k in range(N)]; cl = clouds(6, ((-90, 90), (110, 190), (45, 80)), (8, 15), 4, alpha=.6); bi = bird_flock(7, 8, .8)
    def up(t, u):
        q = lerp(.20, .93, u); i = min(N - 1, int(q * N)); p = path[i].lerp(path[i + 1], q * N - i); d = path[i + 1] - path[i]; face(g, p, d, -.15); pose(t, .8, 4, .12)
        for k, o in enumerate(seg):
            o.hide_render = k > q * N - 2.2
        bi(t, lambda j, t: ((p.x - 9 - 2 * j, p.y + 8 + 2 * (j % 3), p.z + 4 + (j % 3)), (1, .05, 0))); cl(t, 2); c = smooth(u)
        look((p.x - lerp(7, 15, c), p.y - lerp(9, 13, c), p.z + lerp(5, 11, c)), (p.x - lerp(0, 2, c), p.y + 1, p.z - 1.5), 25, lerp(.06, -.05, c), t=t)
    return up


@shot
def h02h(D):
    day(rot=(40, 0, -35), dens=.0025); cordoba(); g, pose, _ = flyer(); bi = bird_flock(20, 7, .62, (.97, .96, .94)); cl = clouds(8, ((-40, 40), (-40, 90), (17, 23)), (3, 6), 6, alpha=.42); r = random.Random(4)
    off = [(r.choice((-1, 1)) * r.uniform(3.4, 8), r.uniform(-9, 9), r.uniform(-4, 1.4)) for _ in range(20)]
    def up(t, u):
        y = -40 + t * 9; x = -14 + 2 * math.sin(t * .8); z = 42; face(g, (x, y, z), (.1 * math.cos(t * .8), 1, .02), .28 * math.sin(t * .9)); pose(t, .9, 4.2, .08)
        bi(t, lambda i, t: ((x + off[i][0] + .5 * math.sin(t * .9 + i), y + off[i][1] + .9 * math.sin(t * .6 + i * 2), z + off[i][2]), (.06 * math.sin(t + i), 1, 0))); cl(t, 1); c = smooth(u)
        look((x + lerp(-1.5, 1.5, c), y - lerp(1.5, 4.5, c), z + lerp(8.5, 11.5, c)), (x, y + 1.2, z), 25, lerp(-.16, .12, c), t=t)
    return up


@shot
def h02i(D):
    day((.16, .34, .62), (1.0, .78, .56), rot=(44, 0, -40), dens=.0022); cordoba(); g, pose, F = flyer(body=False); sl = speedlines(40, 6, box=((-3.4, 3.4), (-3, 9), (-3.4, 3.4))); cl = clouds(8, ((-50, 30), (-30, 60), (48, 62)), (4, 8), 6, alpha=.5); fm = K._M("feather", feather_mesh); r = random.Random(3); loose = [(obj(fm, fmat(), scale=(.05, .22, .25)), r.uniform(-1, 1), r.uniform(-1, 1), r.random()) for _ in range(14)]
    def up(t, u):
        c = smooth(u, .05, 1); k = u ** 2.1; tilt = lerp(.10, 1.05, smooth(u, .18, .62)); ro = .22 * math.sin(t * 2.3) * (1 + 1.5 * u) + .25 * smooth(u, .3, .8)
        p = Vector((-16 + 3 * math.sin(t * .7), lerp(-62, -8, u), lerp(74, 9, k))); d = Vector((.05, math.cos(tilt), -math.sin(tilt)))
        sh = .03 + .22 * u; look(p, p + d * 10, 20, ro, shake=sh, t=t)      # بعين الطائر: جناحاه على طرفي الشاشة والأرض تصعد
        M = bpy.context.scene.camera.rotation_euler.to_matrix().to_4x4(); right, upv, fw = M.col[0].xyz, M.col[1].xyz, -M.col[2].xyz
        B = Matrix((right, fw, upv)).transposed().to_4x4(); g.rotation_euler = B.to_euler(); g.scale = (.52,) * 3; g.location = p + fw * 1.75 - upv * .62; pose(t, lerp(.5, 1.7, u), lerp(4, 13, u), .25); cl(t, 1)
        for o, a, b, e in loose:
            q = ((t * (1.1 + e) + e * 3) % 1.6) / 1.6; o.location = p + fw * (3.6 - 3.4 * q) + right * a * (1.0 + q) + upv * (b + q * 1.2); o.rotation_euler = (t * 7 + e * 9, t * 5, e * 9); o.hide_render = u < .35
        sl(t, p, 0)
    return up


@shot
def h02j(D):
    day((.14, .32, .62), (1.0, .76, .52), rot=(52, 0, -48), dens=.006, fogc=(.82, .70, .56)); hf = lambda x, y: 1.3 * (fbm(x, y, 4, 4, .05) - .5) + 14 * np.clip((y - 30) / 60, 0, 1) * fbm(x, y, 6, 4, .04, True)  # noqa: E731
    terrain(hf, (-90, 90), (-40, 130), (170, 170), mat("turf", (.48, .42, .20), (.60, .44, .24), 1, 0, .35, .8), False); grass(((-12, 12), (-12, 14)), 1300, (.2, .6), 5, (.50, .46, .18)); T0 = D * .27
    for i, (x, y, q) in enumerate(((-15, 22, 2.4), (17, 28, 3), (-26, 34, 3.2), (9, 42, 3))):
        obj(tube([(0, 0, 0), (.1, 0, 2.2 * q / 2)], [.35, .22], 8), wood(), (x, y, 0)); obj(ball(1, 12, "oak"), mat("leaf", (.20, .30, .10), (.10, .17, .05), .95, 0, 1.5, .9), (x, y, q * 1.6), scale=(q, q, q * .8))
    g, pose, _ = flyer(); im = (0, 9, 0); hit = Swarm(60, "smoke", lambda r: (r.uniform(-.6, .6), 9 + r.uniform(-.6, .6), .2), 3.0, 2.0, 0, 0, 4, start=T0, once=True, color=(.74, .58, .38), vel=lambda r: (r.uniform(-4, 4), r.uniform(-3, 2), r.uniform(.3, 2.4))); ch = Swarm(36, "chunk", lambda r: (0, 9, .2), 1.8, .16, 0, 0, 8, gravity=9, start=T0, once=True, vel=lambda r: (r.uniform(-5, 5), r.uniform(-7, 2), r.uniform(2, 8)), color=mat("turf"))
    tr = Swarm(26, "smoke", lambda r: (r.uniform(-.2, .2), 0, 0), 1.3, .4, .2, .3, 6, color=(.95, .93, .90)); fm = K._M("feather", feather_mesh); r = random.Random(6); fe = [(obj(fm, fmat("featherm%d" % (i % 3)), scale=(.22, .9, 1)), r.uniform(-1, 1), r.uniform(-.9, .3), r.uniform(.6, 1.5), r.random() * 6) for i in range(46)]
    def up(t, u):
        e = t - T0
        if e < 0:
            k = clamp(t / T0); p = Vector((lerp(-3.5, 0, k), lerp(13, 9, k), lerp(9.5, .6, k ** 1.6))); face(g, p, (.7, -.8, -1.0 * k - .1), 1.0 + .35 * math.sin(t * 9)); pose(t, 1.5, 13, .1); tr.update(t, .6, p); g.hide_render = False
        for o in g.children_recursive:
            o.hide_render = e >= .04
        tr.update(t, .6 if e < 0 else 0, g.location)
        hit.update(t); ch.update(t)
        for o, a, b, v, ph in fe:
            o.hide_render = e < 0
            if e >= 0:
                s = 1 - math.exp(-e * 2.3); o.location = (a * 5.2 * v * s + .5 * math.sin(e * 2 + ph), 9 + b * 9 * s, max(.12, .5 + 6.2 * v * s - .62 * e * e * (.8 + .5 * v))); gq = o.location.z > .13; o.rotation_euler = ((1.0 * math.sin(e * 2.2 + ph), .9 * math.cos(e * 1.9 + ph), ph + e) if gq else (0, .1, ph))
        q = math.exp(-e * 4) if e > 0 else 0; c = smooth(u); look((lerp(-2.4, 1.2, c), lerp(-8.5, -4.8, c), lerp(1.0, 1.7, c)), (lerp(-1.5, 0, smooth(u, 0, .25)), 9, lerp(4.2, 2.2, smooth(u, 0, .3))), 25, shake=.05 + .55 * q, t=t)
    return up


@shot
def h02k(D):
    sky((.10, .26, .46), (.92, .74, .52), power=.9); fog((.80, .68, .52), .010); light("SUN", (0, 0, 9), 4.6, (1, .84, .62), .02, (R(48), 0, R(-38))); light("AREA", (4, -4, 5), 160, (.5, .75, 1), 3, target=(0, 0, 1))
    ground(mat("turf", (.52, .44, .22), (.64, .48, .27), 1, 0, .6, .6), 200, 120, .10); grass(((-7, 7), (1.2, 9)), 700, (.2, .6), 5, (.50, .48, .18)); m = K._M("feather", feather_mesh)
    # طائر كبير يهبط على ذيله المنشور
    b = empty("big"); wm, gm = fmat("bw1", (.96, .94, .90), (.80, .75, .68)), mat("bbeak", (.95, .55, .12), (.8, .4, .08), .5)
    obj(lathe([(.02, -.95), (.20, -.75), (.40, -.25), (.43, .15), (.30, .55), (.17, .78), (.15, .95)], 20, "bbd"), wm, parent=b); obj(ball(.21, 18), wm, (0, .03, 1.06), parent=b); obj(lathe([(.075, 0), (.03, .17), (.004, .30)], 10), gm, (0, .20, 1.05), (-math.pi / 2 - .15, 0, 0), 1, b); [obj(ball(.03, 8), mat("eye", (.02, .02, .02), (.01, .01, .01), .1), (s * .15, .15, 1.12), parent=b) for s in (-1, 1)]
    tl = empty("tail", b, (0, -.10, -.80)); tf = [obj(m, fmat("featherm%d" % (i % 2)), parent=tl, scale=(.30, 1.15, 1)) for i in range(9)]; wg = []
    for s in (-1, 1):
        w = empty("w", b, (s * .30, 0, .45)); wg.append((w, s))
        for k in range(13):
            q = k / 12; obj(m, fmat("featherm%d" % (k % 2)), (s * (.10 + 1.25 * q), -.02 * (k % 2), .12 * math.sin(q * 3)), (math.pi / 2, 0, 0), (.25, lerp(.9, 1.45, q), 1), w).rotation_euler = (-math.pi / 2, s * lerp(.05, 1.0, q * q), 0)
        for k in range(10):
            q = k / 9; obj(m, fmat("featherm2"), (s * (.05 + 1.15 * q), -.07, .16 + .1 * math.sin(q * 3)), (-math.pi / 2, s * .4 * q, 0), (.22, .6, 1), w)
    legs = [obj(tube([(0, 0, 0), (0, .05, -.38), (0, .16, -.40)], [.045, .03, .02], 8), gm, (s * .15, .05, -.72), parent=b) for s in (-1, 1)]
    du = Swarm(22, "smoke", lambda r: (r.uniform(-.6, .6), r.uniform(-.5, .5), .05), 1.4, .6, .3, 1.3, 4, color=(.78, .64, .44), start=D * .20, once=True); ring = obj(torus(1, .03, 50, 8), glow("tl", (1, .62, .15), 4), scale=.001)
    # الجناحان بلا ذيل، على حامل
    st = empty("stand", None, (0, 0, 0)); g, pose, _ = flyer(body=False); g.parent = st; g.location = (0, 0, 2.35); g.scale = (.62,) * 3; obj(tube([(0, .8, 0), (0, -1.0, 0)], .07, 10), wood(), parent=g); obj(tube([(0, .25, 0), (0, .2, 2.2)], [.09, .06], 8), wood(), parent=st); obj(boxes([((0, .2, .06), (1.5, .16, .12)), ((0, .2, .06), (.16, 1.3, .12))], .02), wood(), parent=st)
    ga = glow("gap", (1, .36, .08), 4); q0 = empty("gap", g, (0, -2.0, 0)); pts = [Vector(p) for p in ((-.16, .95, 0), (.16, .95, 0), (.95, -1.0, 0), (0, -1.4, 0), (-.95, -1.0, 0), (-.16, .95, 0))]
    for x, y in zip(pts, pts[1:]):
        n = max(2, round((y - x).length / .27)); [obj(tube([x.lerp(y, (k + .15) / n), x.lerp(y, (k + .7) / n)], .032, 6), ga, parent=q0) for k in range(n)]
    def up(t, u):
        k = smooth(u, 0, .22); f = 1 - smooth(u, .20, .30); b.location = (lerp(-2.2, 0, k), lerp(1.6, 0, k), lerp(5.2, 1.14, k) + .05 * math.sin(t * 9) * f); b.rotation_euler = (lerp(-.1, .30, k) - .22 * smooth(u, .26, .34), 0, math.pi + R(-24) + .12 * math.sin(t * .8)); sp = lerp(.3, 1, smooth(u, .04, .16))
        for i, o in enumerate(tf):
            o.rotation_euler = (-math.pi / 2 - .45, (i - 4) * .20 * sp, 0); o.location.y = -.012 * abs(i - 4)
        fold = smooth(u, .25, .38)
        for w, s in wg:
            w.rotation_euler = (0, s * (-.35 + .65 * math.sin(t * 11) * f + 1.0 * fold), -s * .5 * fold); w.scale = (lerp(1, .55, fold), 1, lerp(1, .8, fold))
        du.update(t); z = pop(u, .33, .42) * (1 - smooth(u, .50, .54)); ring.location = Vector((.28, .62, .12)); ring.scale = (max(.001, z * .95),) * 3; second = u >= .56
        for o in b.children_recursive + [b, ring]:
            o.hide_render = second
        for o in st.children_recursive:
            o.hide_render = not second
        v = clamp((u - .56) / .44); g.rotation_euler = (R(68), 0, lerp(-.55, .25, smooth(v))); pose(t, .3, 2.4, .05); q0.scale = (max(.001, pop(v, .22, .42) * (1 + .05 * math.sin(t * 7))),) * 3
        if not second:
            c = smooth(u / .56); look((lerp(-.8, .7, c), lerp(-6.4, -4.1, c), lerp(1.3, 1.7, c)), (0, 0, lerp(2.3, 1.15, c)), 25, t=t)
        else:
            c = smooth(v); look((lerp(1.2, -.4, c), lerp(-6.4, -7.4, c), lerp(1.4, 1.9, c)), (0, 0, lerp(2.2, 1.85, c)), 24, t=t)
    return up


def moon_land(seed=5, rim=True):
    r = random.Random(seed); C = [(0, 0, 17, 7.0)] + [(r.uniform(-130, 130), r.uniform(-110, 190), r.uniform(2, 15) * r.random() + 1.4, 0) for _ in range(190)]; C = C[:1] + [c for c in C[1:] if math.hypot(c[0], c[1]) > 24 + c[2] * 1.4]
    def hf(x, y):
        z = 1.1 * (fbm(x, y, seed, 5, .05) - .5) + 20 * np.clip((y - 110) / 80, 0, 1) * fbm(x, y, 7, 4, .02)
        for a, b, q, d in C:
            d = d or q * .32; s = np.sqrt((x - a) ** 2 + (y - b) ** 2) / q; z = z + np.where(s < 1, d * (s ** 2.6 - 1) + d * .32, d * .32 * np.exp(-((s - 1) / .28)))
        return z
    terrain(hf, (-130, 130), (-110, 200), (300, 330), mat("moon", (.56, .55, .54), (.38, .375, .38), 1, 0, .35, .6, detail=12), True); return hf


def earth(loc, s):
    m = mat("earth", (.03, .16, .46), (.20, .32, .12), .5, 0, .9, 0, detail=10, rand=0); o = obj(ball(1, 48, "earth"), m, loc, scale=s); c = obj(ball(1.012, 48, "earthc"), puff_mat(), loc, scale=s); c.color = (.45, .72, 1, .30); r = random.Random(2)
    for _ in range(46):
        a, h = r.uniform(0, TAU), r.gauss(0, .5); h = max(-.95, min(.95, h)); q = math.sqrt(1 - h * h); p = Vector((q * math.cos(a), q * math.sin(a), h)); w = obj(K._M("ec", lambda: ball(1, 12, "ec")), puff_mat(), Vector(loc) + p * s * 1.005, scale=(s * r.uniform(.12, .34), s * r.uniform(.05, .10), s * .02)); w.rotation_euler = p.to_track_quat("Z", "Y").to_euler(); w.color = (1, 1, 1, .85)
    return o


@shot
def h02l(D):
    sky((.0, .0, .003), (.0, .0, .004), power=.3, stars=2.2); light("SUN", (0, 0, 90), 6.5, (1, .96, .90), .004, (R(64), 0, R(-62))); light("SUN", (0, 0, 90), .25, (.4, .6, 1), .2, (R(30), 0, R(120))); moon_land(); earth((-44, 190, 92), 15)
    ring = [obj(tube([(17.6 * math.cos(a), 17.6 * math.sin(a), 3.3), (17.6 * math.cos(a + .05), 17.6 * math.sin(a + .05), 3.3)], .16, 6), glow("mark", (1, .66, .18), 4)) for a in (TAU * k / 72 for k in range(72))]
    def up(t, u):
        for k, o in enumerate(ring):
            o.hide_render = k / 72 > smooth(u, .42, .80)
        c = smooth(u) ** 1.1; look((lerp(-46, -4, c), lerp(-118, -35, c), lerp(64, 24, c)), (lerp(-8, 0, c), lerp(50, 1, smooth(u, 0, .8)), lerp(22, 0, smooth(u, 0, .8))), 24, lerp(-.14, .02, c), t=t)
    return up


@shot
def h02m(D):
    sky((.0, .0, .003), (.0, .0, .004), power=.3, stars=2.2); light("SUN", (0, 0, 90), 6, (1, .95, .88), .004, (R(60), 0, R(-66))); light("AREA", (3, -4, 3), 40, (.45, .7, 1), 2, target=(0, 0, .6)); light("AREA", (-3, 3, 2), 130, (1, .78, .45), 1, target=(0, 0, .7))
    hf = lambda x, y: .22 * (fbm(x, y, 5, 4, .3) - .5) - 9 * np.clip((y - 1.6) / 18, 0, 1) ** .55 * (y < 60) + 17 * np.clip((y - 22) / 60, 0, 1) * fbm(x, y, 11, 5, .035) - .9 * np.exp(-((x - 2.6) ** 2 + (y + .3) ** 2) / .8) - .7 * np.exp(-((x + 2.3) ** 2 + (y + 1.0) ** 2) / .5)  # noqa: E731
    terrain(hf, (-60, 60), (-8, 110), (240, 330), mat("moon", (.56, .55, .54), (.38, .375, .38), 1, 0, .5, .6, detail=12), True); earth((9, 105, 36), 17); pebbles(((-4, 4), (-4, 1.4)), 90, 3, (.02, .16))
    v, f = [], []; N = 20; M = 60       # ريشة مفصّلة بشعيراتها
    me = []; r = random.Random(2)
    for k in range(M):
        s = (k + .5) / M
        for sd in (-1, 1):
            w = .42 * math.sin(math.pi * min(1, s * .90 + .08)) ** .6 * (1 - .2 * s) * (.8 if sd < 0 else 1) * r.uniform(.94, 1.04); y0 = s * 2.5; a = Vector((0, y0, .10 * math.sin(s * 3) + .02)); b = a + Vector((sd * w, .42 * w + .10, -.10 * w)); h = .034; n = len(v); v += [a, a + Vector((0, h * 1.5, 0)), b + Vector((0, h * .8, 0)), b]; f.append((n, n + 1, n + 2, n + 3) if sd < 0 else (n, n + 3, n + 2, n + 1))
    g = empty("fe"); obj(mesh_from(v, f, "bigf"), fmat("bigf", (1, .98, .94), (.90, .86, .80)), parent=g); obj(tube([(0, -.7, -.02), (0, 0, .02), (0, 1.25, .11), (0, 2.5, .03)], [.030, .032, .02, .005], 8), fmat("bigf"), parent=g)
    du = Swarm(40, "spark", lambda r: (r.uniform(-2, 2), r.uniform(-1, 1), r.uniform(0, 2.6)), 6, .010, .05, .1, 9)
    def up(t, u):
        k = smooth(u, 0, .42); w = (1 - k); g.location = (.30 + .9 * w * math.sin(t * 2.2), .15, .14 + 2.4 * w); g.rotation_euler = (R(60) + .5 * w * math.sin(t * 2.4), .9 * w * math.cos(t * 2.2) + .03 * math.sin(t * 2), R(-14) + w); du.update(t); c = smooth(u)
        look((lerp(-1.1, -.2, c), lerp(-4.0, -5.4, c), lerp(1.0, .85, c)), (lerp(.1, .30, c), .5, lerp(1.35, 1.95, c)), 24, t=t)
    return up


if __name__ == "__main__":
    FPS.update(h02a=25, h02b=12.5, h02i=25, h02j=25)
    cli()
