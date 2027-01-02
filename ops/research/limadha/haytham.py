# -*- coding: utf-8 -*-
"""لقطات l05: جنون ابن الهيثم. الضوء هو البطل: كرة زجاج وثقب ضوء وباب. العالم من الخلف دائماً، والحاكم عرش وظل."""
from kit import *  # noqa: F403
from izz import UP, gatewall, cairo  # noqa: E402


def glass():
    s = bpy.context.scene.cycles; s.transmission_bounces, s.max_bounces, s.glossy_bounces = 4, 6, 2; m = bpy.data.materials.new("glassb"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputMaterial"); g = n.nodes.new("ShaderNodeBsdfGlass"); g.inputs["Color"].default_value = (.97, .99, 1, 1); g.inputs["Roughness"].default_value = 0; g.inputs["IOR"].default_value = 1.48; n.links.new(g.outputs[0], o.inputs[0]); return m


def study(w=7.5, d=7, h=5, win=(1.2, 3.0, .9, 1.8), shelves=True):
    room(w, d, h, win); r = random.Random(8)
    if shelves:
        for s in (-1, 1):
            x = s * (w / 2 - .45); obj(boxes([((x, .6, .5 + .75 * k), (.55, 3.4, .06)) for k in range(5)] + [((x, .6 + q, 1.9), (.55, .07, 3.8)) for q in (-1.7, 0, 1.7)], .01), wood())
            for k in range(4):
                y = -1.0
                while y < 2.2:
                    t = r.uniform(.07, .15); c = BOOKC[r.randrange(len(BOOKC))] if isinstance(BOOKC, (list, tuple)) else (.40, .10, .06); hh = r.uniform(.38, .56)
                    if r.random() < .82: obj(boxes([((0, 0, hh / 2), (.36, t * .9, hh))], .012, "spn"), leather() if r.random() < .3 else cloth(c), (x - s * .03, y, .53 + .75 * k), (r.choice((0, 0, .12)), 0, 0))
                    y += t


def papers(n, seed=3, k=1.0): r = random.Random(seed); return [(sheet(None, k=k * r.uniform(.8, 1.2)), i, [r.uniform(-1, 1) for _ in range(6)]) for i in range(n)]


@shot
def l05a(D):
    mood("room", dens=.010); study(); light("AREA", (1.2, 3.2, 3.2), 420, (1, .80, .52), 1.2, target=(0, 0, 1)); light("AREA", (-2.6, -2.6, 4), 210, (1, .72, .42), 1, target=(0, 1.2, 1)); light("AREA", (2.8, -2, 3), 130, (.42, .60, 1), 1, target=(0, 1, 1)); p = person("civil", (0, .9, 0), UP, 1); table(1.9, .8, .85, (0, 2.0, 0)); P = papers(64, 3, 1.1); r = random.Random(5); B = [(book(None, c=BOOKC[i % len(BOOKC)]), i, [r.uniform(-1, 1) for _ in range(5)]) for i in range(16)]; T = .30; mo = motes(((-2.5, 2.5), (-2, 3), (.3, 4)), 90, .008); st = [book(None, (-.6 + .05 * (i % 2), 1.9, .86 + .11 * i), (0, 0, .2 * i), c=BOOKC[i % len(BOOKC)]) for i in range(3)]; fl = candle(); L = light("POINT", (.7, 1.8, 1.35), 40, (1, .55, .2), .06)
    def up(t, u):
        e = clamp((u - T * .2) / 1); w = smooth(u, .04, .34); fl(t, (.7, 1.95, 1.0), .3 * w, 1, .12); mo.update(t)
        for o, i, q in P:
            a = i * 2.4 + t * (1.8 + .5 * q[0]) * (.3 + w); d = (.35 + 1.55 * abs(q[1])) * (.25 + .75 * w) + .25; z = lerp(.9, .5 + 3.4 * (.5 + .5 * q[2]), w) + .15 * math.sin(t * 2 + i); o.location = (d * math.cos(a), 1.1 + d * .95 * math.sin(a), z); o.rotation_euler = (q[3] + t * 1.9 * q[4] * w, q[5] + t * 1.6 * q[3] * w, a)
        for o, i, q in B: a = i * 1.9 + t * 1.3 * (.3 + w); d = .5 + 1.35 * w * (.6 + .4 * q[0]); o.location = (d * math.cos(a), 1.3 + d * math.sin(a), lerp(.95, 1.4 + 1.6 * (.5 + .5 * q[1]), w)); o.rotation_euler = (t * q[2] * w * 2, t * q[3] * w * 2, a)
        p.rotation_euler = (.05 * math.sin(t * 5) * w, 0, UP + .18 * math.sin(t * 2.4) * w); cam(u, (-.9, -2.5, 1.4), (.7, -2.75, 1.8), (0, 1.2, 1.55), (0, 1.2, 1.75), (22, 21), (-.20, .32), .012 * w, t, (0, 1))
    return up


@shot
def l05b(D):
    mood("room", dens=0); gm = glass(); study(9, 9, 5.4, (1.4, 3.4, .9, 1.8)); light("AREA", (1.4, 4.4, 3.4), 900, (1, .82, .52), 1.5, target=(0, 0, 1)); light("AREA", (-3, -2, 4), 260, (1, .76, .5), 1, target=(0, 1, 1)); light("AREA", (3, -2, 3.4), 220, (.45, .62, 1), 1, target=(0, 1, 1)); table(2.2, 1.3, .85, (0, 0, 0)); g = obj(ball(.34, 48, "gl"), gm, (0, 0, 1.28)); obj(lathe([(.20, 0), (.19, .03), (.05, .06), (.045, .08), (.13, .11), (.15, .13)], 30, "gst"), brass(), (0, 0, .85)); p = person("civil", (-.25, 3.1, 0), UP, 1); [book(None, (x, y, .87), (0, 0, a), c=BOOKC[i % len(BOOKC)]) for i, (x, y, a) in enumerate(((-.72, .2, .3), (.72, .1, -.4)))]; cs = [(obj(ball(.10, 12, "orb"), glow("orb%d" % i, c, 7), (x, 3.9, z))) for i, (x, z, c) in enumerate(((-2.3, 2.4, (1, .5, .15)), (2.6, 2.1, (.3, .65, 1)), (-1.6, 3.2, (1, .72, .3))))]; mo = motes(((-2, 2), (-1, 3), (.9, 3)), 70, .006)
    def up(t, u): mo.update(t); p.location.x = -.25 + .5 * u; g.rotation_euler.z = t; cam(u, (-.62, -1.75, 1.42), (.46, -1.15, 1.32), (0, 0, 1.28), (0, 0, 1.29), (32, 34), (-.06, .05), .002, t)
    return up


def inverted(z0=2.2, w=3.0, y=3.42, m=None, seed=4):
    """صورة مدينة مقلوبة من ضوء على الجدار: حاوية تُدار 180° لتعتدل."""
    g = empty("inv", None, (0, y, z0)); r = random.Random(seed); m = m or glow("invc", (1, .66, .26), 2.6); d = glow("invd", (.50, .22, .07), 1.0); B = []; x = -w / 2
    while x < w / 2: q = r.uniform(.22, .42); h = r.uniform(.35, .95); B.append(((x + q / 2, 0, -.6 + h / 2), (q * .94, .02, h))); x += q
    obj(boxes(B, 0, "ib"), m, parent=g); obj(boxes([((b[0][0], -.02, b[0][2] + .1), (.07, .01, .11)) for b in B[::2]], 0, "iw"), d, parent=g); [obj(mesh_from([(0, 0, 0)] + [(.24 * math.cos(a), 0, .24 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], [tuple(range(15))], "idm%.1f" % x), m, (x, -.005, z), parent=g) for x, z in ((-.55, .22), (.62, .30))]; obj(mesh_from([(.13 * math.cos(a), 0, .13 * math.sin(a)) for a in np.linspace(0, TAU, 20)[:-1]], [tuple(range(19))], "isn"), glow("isn", (1, .86, .5), 6), (-1.0, 0, .85), parent=g); return g


@shot
def l05c(D):
    mood("room", dens=.030); study(7, 7, 4.6, None, False); g = inverted(2.25, 3.2, 3.05); g.rotation_euler.y = math.pi; hl = light("POINT", (0, 2.2, 2.2), 40, (1, .66, .28), .5); p = person("civil", (-1.25, 1.1, 0), R(64), 1); obj(boxes([((3.44, -1.2, 2.2), (.1, .6, .6))], 0), wood()); ho = (2.6, -2.6, 2.5); sb = [shaft(ho, (x, 3.3, z), .03, .32, (1, .76, .40), 1.3, .16) for x, z in ((-1.1, 1.6), (0, 2.2), (1.1, 2.9), (0, 2.9), (-1.0, 2.7), (.9, 1.6))]; obj(ball(.07, 12, "ho"), glow("ho", (1, .86, .55), 16), ho); light("AREA", (-2.6, -2.4, 3.8), 60, (.45, .6, 1), 1, target=(0, 1, 1)); light("SPOT", ho, 500, (1, .74, .36), .05, target=(-.6, 2.6, 1.6), spot=R(60)) if 0 else None; table(1.3, .7, .85, (.95, 1.7, 0)); [book(None, (.8 + .3 * i, 1.7, .86), (0, 0, .3 * i), c=BOOKC[i % len(BOOKC)]) for i in range(2)]; mo = motes(((-2.5, 2.5), (-2, 3.2), (.5, 3.8)), 160, .010)
    def up(t, u): mo.update(t); k = smooth(u, .05, .32); hl.data.energy = 26 * k; g.scale = (max(.001, k * (1 + .006 * wob(t, 1, 3))),) * 3; [setattr(s, "hide_render", u < .03) for s in sb]; cam(u, (1.3, -2.9, 1.6), (-.3, -2.6, 2.1), (-.3, 2.4, 1.9), (-.05, 3.2, 2.1), (22, 25), (-.05, .03), .004, t)
    return up


@shot
def l05d(D):
    mood("room", dens=.008); study(9, 9, 5, (2.4, 3.2, .9, 1.7)); light("AREA", (-2.4, -2.4, 4.6), 330, (1, .80, .5), 1, target=(0, 0, .9)); light("AREA", (2.8, 2.6, 3.6), 240, (.45, .62, 1), 1, target=(0, 0, .9)); table(2.6, 3.4, .85, (0, 0, 0)); px = lambda y: .30 * math.sin(y * 2.6) + .1 * math.sin(y * 5 + 1)  # noqa: E731
    hf = lambda x, y: .90 + .20 * np.clip((np.abs(x - .30 * np.sin(y * 2.6) - .1 * np.sin(y * 5 + 1)) - .13) / .32, 0, 1) ** .9 + .10 * np.clip((np.abs(x) - .75) / .4, 0, 1) * (1 + fbm(x, y, 3, 4, 4, True))  # noqa: E731
    terrain(hf, (-1.2, 1.2), (-1.6, 1.6), (110, 140), mat("relief", (.74, .58, .36), (.50, .46, .22), 1, 0, 1.6, .5), True); w = obj(mesh_from([(-1.19, -1.59, 0), (1.19, -1.59, 0), (1.19, 1.59, 0), (-1.19, 1.59, 0)], [(0, 1, 2, 3)], "nw"), water((.05, .30, .44))); r = random.Random(4); gm = mat("fld", (.30, .52, .14), (.20, .38, .10), .9); hs = []
    for i in range(46): y = r.uniform(-1.5, 1.5); s = r.choice((-1, 1)); x = px(y) + s * r.uniform(.26, .5); hs.append(obj(boxes([((0, 0, .02), (r.uniform(.05, .1), r.uniform(.05, .1), r.uniform(.03, .07)))], .006), plaster(), (x, y, at(hf, x, y)), (0, 0, r.random())))
    F = [(obj(K._M("tft", lambda: lathe([(.004, 0), (.03, .03), (.012, .09), (.002, .12)], 6, "tft", .2, 2)), gm, (x, y, at(hf, x, y)), scale=.001), r.random()) for x, y in ((px(y) + s * r.uniform(.17, .62), y) for y in np.arange(-1.5, 1.5, .035) for s in (-1, 1))]; [palm((px(y) + s * .34, y, .98), 5, i, .045) for i, (y, s) in enumerate(((-1.2, 1), (-.6, -1), (-.1, 1), (.5, -1), (1.0, 1)))]; bt = [boat((0, 0, 0), .035, i=i) for i in range(3)]; p = person("civil", (.3, 2.6, 0), -UP, 1) if 0 else None; hd = None; mo = motes(((-1.5, 1.5), (-1.5, 1.5), (1, 2.6)), 70, .006)
    def up(t, u):
        l = 1.005 + .060 * math.sin(smooth(u, .12, .98) * TAU * 1.0 - .2); w.location.z = l - .02; mo.update(t)
        for o, a in F: k = smooth(u, .30 + .25 * a, .48 + .25 * a); o.scale = (max(.001, k * 1.25),) * 3
        for i, b in enumerate(bt): y = -1.2 + .9 * i + .10 * t; b.location = (px(y), y, l - .01); b.rotation_euler.z = R(80) - .6 * math.cos(y * 2.6)
        cam(u, (.9, -2.3, 2.2), (-.75, -1.6, 1.75), (0, .1, .95), (0, .35, .98), (27, 26), (.06, -.04), .003, t)
    return up


@shot
def l05e(D):
    mood("dawn", dens=.004, rot=(60, 0, 40), sun=5); ground(mat("pvd", (.62, .48, .33), (.45, .34, .23), 1, 0, .8, .6), 200, 120, .05); gatewall(0, 15, 7.5); town(((-46, 46), (24, 90)), 110, 4, size=(5, 8), h=(6, 11), domes=6, lit=.05); G = (.10, .30, .20); W_ = (.92, .90, .84); bn = [banner((s * 3.3, 1.5 + 2.9 * i, 0), (G, W_)[(i + (s > 0)) % 2], 5.0, 1.8, 1.1, i) for i in range(5) for s in (-1, 1)]; gd = [person("soldier", (s * 3.0, 1.0 + 1.45 * i, 0), 0 if s < 0 else math.pi, i) for i in range(9) for s in (-1, 1)]; H = [(beast("horse", (0, 0, 0), -UP, c, None, i), x, y) for i, (x, y, c) in enumerate(((-1.2, 12.4, (.84, .81, .76)), (1.2, 12.6, (.28, .15, .08))))]; cp = empty("canopy"); obj(boxes([((x, y, 1.5), (.07, .07, 3.0)) for x in (-.9, .9) for y in (-.7, .7)], .01), gold(), parent=cp); obj(lathe([(1.45, 0), (1.35, .10), (.9, .42), (.3, .72), (.04, .9)], 8, "cnp"), cloth((.12, .36, .24), "cnp"), (0, 0, 2.95), (0, 0, R(22.5)), parent=cp); p = person("civil", (0, -1.2, 0), UP, 1); dn, dg = beast("donkey", (.95, -1.5, 0), UP, load="packs"); rg = obj(boxes([((0, 6, .02), (2.2, 15, .05))], .01), cloth((.58, .08, .07), "crp")); pe = Swarm(70, "spark", lambda r: (r.uniform(-2.5, 2.5), r.uniform(-1, 11), 4.5), 4, .02, -.9, .3, 3); bi = bird_flock(10, 4, .6)
    def up(t, u):
        [b(t) for b in bn]; y = 11.2 - 5.2 * smooth(u, 0, .95); cp.location = (0, y, .05 * abs(math.sin(t * 4))); v = 1.1 * t
        for (q, ga), x, y0 in H: q.location = (x, y + 1.3, 0); ga(t, .8)
        p.location.y = -1.2 + .5 * v; dn.location.y = -1.6 + .5 * v; dg(t, .6); pe.update(t); bi(t, lambda i, t: ((-9 + 3 * t + 1.8 * (i % 5), 14, 15 + .7 * i), (1, .2, 0))); cam(u, (-1.1, -5.4, 1.4), (1.1, -6.4, 3.3), (0, 5, 2.2), (0, 9, 2.6), (24, 24), (-.04, .03), .008, t)
    return up


def nile(w=26, seed=2, cliffs=0, green=True, Y=(-60, 240)):
    hf = lambda x, y: 4.0 * np.clip((np.abs(x - 7 * np.sin(y * .02)) - w / 2) / 10, 0, 1) ** .6 - 2.2 * (np.abs(x - 7 * np.sin(y * .02)) < w / 2) + cliffs * np.clip((np.abs(x) - w / 2 - 26) / 20, 0, 1) ** .6 * (.6 + .7 * fbm(x, y, 4, 4, .03, True)) + .5 * fbm(x, y, 5, 3, .1)  # noqa: E731
    terrain(hf, (-120, 120), Y, (170, 190), mat("bank", (.40, .44, .16) if green else (.74, .55, .35), (.66, .50, .30), 1, 0, .06, .5, detail=8), True); return hf


@shot
def l05f(D):
    mood("dawn", dens=.0035, rot=(60, 0, -46), sun=5.2); hf = lambda x, y: 1.5 * np.clip((3.5 - y) / 3, 0, 1) - 2.0 * np.clip((y - 3) / 3, 0, 1) + 3.5 * np.clip((y - 62) / 8, 0, 1) + .25 * fbm(x, y, 4, 3, .2)  # noqa: E731
    terrain(hf, (-90, 90), (-14, 130), (130, 130), mat("bank", (.66, .50, .30), (.44, .42, .18), 1, 0, .25, .6), True); s = sea(3, 66, (-100, 100), (130, 60), .22, .1, water((.07, .28, .34))); [palm((x, 72 + 3 * math.sin(x), 3), 8, i) for i, x in enumerate(range(-44, 46, 6))]; B = [(boat((x, y, .2), 1.15, (.90, .84, .70), i, R(20 * (i - 1))), x, y) for i, (x, y) in enumerate(((-6, 9), (3.5, 13), (11, 9.5)))]; p = person("civil", (-.7, -1.6, 1.5), UP, 1); h = person("emir", (1.0, -1.3, 1.5), UP, 5) if 0 else None; r = random.Random(5); W = [(person("civil", (0, 0, 0), UP, i + 2), (-3.6 + 1.5 * (i % 6) + r.uniform(-.2, .2)), -9 - 1.5 * (i // 6), r.random()) for i in range(18)]; tl = [(obj(boxes([((0, 0, .8), (.05, .05, 1.7)), ((.1, 0, 1.62), (.5, .07, .07))], .01), wood()), i) for i in range(18)]; cr = [obj(boxes([((0, 0, .32), (.8, .62, .62))], .03), wood(), (x, y, 1.5), (0, 0, a)) for x, y, a in ((2.6, .6, .2), (3.5, .9, -.1), (2.9, -.3, .4))]; rl = scroll(None, (-.25, -1.3, 2.35), (0, 0, .2), .7); light("AREA", (-4, -5, 6), 360, (1, .84, .6), 2, target=(0, 2, 1)); bi = bird_flock(9, 3, .6)
    def up(t, u):
        s(t); v = 2.3 * t
        for (o, x, y, a), (q, i) in zip(W, tl): yy = min(y + v, 1.2 - .5 * (i % 3)); z = at(hf, x, yy); x2 = x + (1.9 * (1 if x > -.7 else -1) * smooth(yy, -4.5, -2) if abs(x + .7) < 1.2 else 0); o.location = (x2, yy, z + .05 * abs(math.sin(t * 6 + a * 6)) * (yy == y + v)); q.location = (x2 + .32, yy, z)
        for i, (b, x, y) in enumerate(B): b.location.z = .35 + .07 * math.sin(t * 1.5 + i); b.rotation_euler.x = .04 * math.sin(t * 1.3 + i)
        bi(t, lambda i, t: ((-12 + 3.4 * t + 1.9 * (i % 5), 34, 15 + .8 * i), (1, .2, 0))); cam(u, (-2.0, -5.0, 3.0), (.8, -8.0, 5.0), (0, 4, 2.1), (0, 12, 2.6), (24, 24), (.04, -.03), .008, t)
    return up


@shot
def l05g(D):
    mood("dusk", dens=.0024, rot=(66, 0, -58), sun=5); hf = nile(26, 2, 22); s = sea(-60, 240, (-44, 44), (70, 150), .25, 0, water((.07, .27, .36))); cx = lambda y: 7 * math.sin(y * .02)  # noqa: E731
    r = random.Random(4); [palm((cx(y) + sd * (16 + r.uniform(0, 9)), y, at(hf, cx(y) + sd * 18, y) - .3), r.uniform(7, 10), i) for i, (y, sd) in enumerate((y + r.uniform(-3, 3), sd) for y in range(-30, 150, 11) for sd in (-1, 1))]; town(((-34, -21), (14, 60)), 16, 3, hf, size=(3.4, 5), h=(3, 4.5)); town(((22, 36), (60, 110)), 16, 5, hf, size=(3.4, 5), h=(3, 4.5)); B = [(boat((0, 0, 0), k, c, i, R(78)), x, y) for i, (x, y, k, c) in enumerate(((0, 0, 1.7, (.92, .88, .76)), (-5.5, 19, 1.35, (.86, .78, .62)), (5.5, 34, 1.35, (.92, .88, .76))))]; sunball((-30, 232, 40), 10, (1, .62, .28), 7); bi = bird_flock(12, 4, .7); p = person("civil", (0, 0, 0), UP, 1)
    def up(t, u):
        s(t); v = 5.0 * t
        for i, (b, x, y) in enumerate(B): yy = y + v; b.location = (cx(yy) + x, yy, .55 + .08 * math.sin(t * 1.6 + i)); b.rotation_euler.x = .05 * math.sin(t * 1.2 + i)
        b = B[0][0]; p.location = (b.location.x + .1, b.location.y - 1.2, b.location.z + .55); bi(t, lambda i, t: ((-10 + 2.2 * (i % 5) + 1.2 * t, 14 + v * 1.3 + 2.5 * (i % 3), 10 + .5 * i), (.2, 1, 0))); cam(u, (7, v - 13, 4.5), (-7, v - 21, 15), (1, v + 2, 2.6), (0, v + 24, 1), (24, 25), (.07, -.05), t=t)
    return up


@shot
def l05h(D):
    mood("noon", dens=.0045, rot=(46, 0, 36), sun=5.5); hf = lambda x, y: 10 * np.clip((np.abs(x) - 17) / 9, 0, 1) ** .6 * (.7 + .6 * fbm(x, y, 3, 4, .08, True)) - 1.5 + 3.4 * np.clip((y - 16 - 2 * np.sin(x * .5)) / 5, 0, 1) + 2.8 * np.clip((y - 34 - 2 * np.sin(x * .4)) / 5, 0, 1)  # noqa: E731
    terrain(hf, (-60, 60), (-24, 110), (170, 170), mat("rkn", (.66, .42, .28), (.40, .25, .18), .95, 0, .12, .9), True); wl = lambda x, y: -.6 + 3.4 * smooth(y, 17, 22) + 2.8 * smooth(y, 35, 40)  # noqa: E731
    wf = lambda x, y: -.45 + 3.4 * np.clip((y - 15.5 - 2 * np.sin(x * .5)) / 4, 0, 1) + 2.8 * np.clip((y - 33.5 - 2 * np.sin(x * .4)) / 4, 0, 1) + .12 * np.sin(x * 1.7 + y)  # noqa: E731
    terrain(wf, (-24, 24), (-10, 108), (110, 190), water((.06, .32, .38)), True, "wtr"); rb = mat("blk", (.13, .11, .12), (.05, .045, .05), .45, 0, .8, .9); r = random.Random(6); RK = []
    for i in range(64): x, y = r.uniform(-17, 17), r.uniform(4, 52); q = r.uniform(.8, 2.6); RK.append((x, y, q)); o = obj(K._M("rk%d" % (i % 5), lambda i=i: lathe([(.02, -1), (.9, -.7), (1.05, 0), (.75, .6), (.03, .85)], 9, "rk%d" % (i % 5), .28, i)), rb, (x, y, wl(x, y) + .1 * q), (r.uniform(-.2, .2), r.uniform(-.2, .2), r.random() * 6), (q * 1.25, q, q * .85))
    fm = Swarm(110, "smoke", lambda q: (lambda k: (k[0] + q.uniform(-1.2, 1.2), k[1] - k[2] * .9, wl(k[0], k[1] - k[2]) + .25))(q.choice(RK)), 1.0, .55, .35, .25, 3, color=(.95, .98, 1), vel=lambda q: (q.uniform(-.4, .4), q.uniform(-2.2, -1), q.uniform(.1, .8))); f2 = Swarm(70, "smoke", lambda q: (q.uniform(-16, 16), q.choice((16, 34)) + q.uniform(-1, 1), q.uniform(.2, .8)), 1.1, .9, .5, .3, 5, color=(.96, .98, 1)); ld = obj(ball(1, 12, "ld", .45), rock(), (.4, -3.2, .0), scale=(2.6, 1.9, 1.9)); ld.data.polygons.foreach_set("use_smooth", [False] * len(ld.data.polygons)); p = person("civil", (.4, -3.0, .78), UP, 1); sc = scroll(None, (.75, -2.75, 1.7), (0, .6, .3), .7); bi = bird_flock(8, 5, .6); light("AREA", (-4, -8, 7), 340, (1, .86, .64), 2, target=(0, 0, 1))
    def up(t, u):
        fm.update(t + 3); f2.update(t + 3); q = smooth(u, .62, .78); sc.location = (.75 + .1 * q, -2.75, lerp(1.7, .95, q * q)); sc.rotation_euler = (q * 2, .6 + q, .3); p.rotation_euler.x = -.10 * q if 0 else 0; bi(t, lambda i, t: ((-12 + 3 * t + 1.9 * (i % 4), 40, 16 + .8 * i), (1, .2, 0))); cam(u, (-.7, -6.2, 2.1), (2.4, -11.5, 5.8), (.3, 2, 1.9), (0, 16, 2.6), (24, 23), (-.05, .03), .01, t)
    return up


@shot
def l05i(D):
    mood("room", dens=.022); ground(mat("pol", (.30, .24, .20), (.18, .14, .12), .22, 0, .8, .25), 90, 90, 0); st = stone()
    for s in (-1, 1): [obj(K._M("cl", lambda: lathe([(.62, 0), (.62, .3), (.44, .42), (.40, 5.0), (.60, 5.4), (.66, 5.8)], 20, "cl")), st, (s * 2.6, 2.8 * i, 0)) for i in range(10)]; obj(boxes([((s * 4.4, 13, 3.6), (.4, 32, 7.4))], 0), MWL()); obj(boxes([((s * 2.6, 13, 6.1), (1.4, 32, .7))], .05), st)
    obj(boxes([((0, 13, 7.3), (9, 32, .4))], 0), wood()); arch_wall(9, 7.3, 2.4, 4.2, .8, 27.5, .8, .45, 4); obj(boxes([((0, 29, 2.2), (4, .1, 5))], 0), glow("frd", (1, .74, .38), 4)); light("AREA", (0, 27, 2.6), 1500, (1, .72, .38), 2.4, target=(0, 0, .3)); W_ = [light("AREA", (-3.9, 1.4 + 5.6 * i, 5.0), 170, (.55, .68, 1), .6, target=(.6, 1.4 + 5.6 * i, 0)) for i in range(4)]; sh = [shaft((-3.9, 1.4 + 5.6 * i, 5.2), (1.0, 1.4 + 5.6 * i, .1), .35, .8, (.55, .70, 1), .6, .10) for i in range(4)]; p = person("civil", (0, 1.6, 0), UP, 1); G = [person("soldier", (s * 1.75, 2.8 * i, 0), 0 if s < 0 else math.pi, i) for i in (1, 3, 5, 7) for s in (-1, 1)]; mo = motes(((-2, 2), (-1, 12), (.3, 5)), 100, .012); tr = None; light("AREA", (0, -4, 4), 110, (1, .74, .48), 1, target=(0, 2, 1))
    def up(t, u): mo.update(t); p.location = (0, 1.2 + .85 * t, .03 * abs(math.sin(t * 4))); p.rotation_euler.x = 0; cam(u, (.8, -2.2, 1.2), (-.4, -3.4, 3.3), (0, 6, 2.0), (0, 14, 2.4), (22, 24), (.03, -.02), .004, t)
    return up


def MWL(): return mat("mwl", (.46, .36, .27), (.32, .24, .18), 1, 0, 1, .5)


@shot
def l05j(D):
    mood("room", dens=.016); room(9, 9, 6.5, None); ground(mat("pol", (.28, .22, .19), (.16, .12, .10), .3, 0, .8, .25), 30, 60, 0.0) if 0 else None; th = empty("thr", None, (0, 2.7, 0)); obj(boxes([((0, -.3, .10), (3.6, 2.6, .2)), ((0, -.1, .30), (2.8, 2.0, .2))], .03), stone(), parent=th); obj(boxes([((0, 0, .85), (1.3, 1.1, .9)), ((0, .5, 2.2), (1.5, .22, 2.9)), ((-.66, -.1, 1.45), (.18, 1.1, .35)), ((.66, -.1, 1.45), (.18, 1.1, .35))], .04), wood(), parent=th); obj(boxes([((0, -.05, 1.36), (1.1, .95, .14))], .06), cloth((.10, .30, .18), "csh"), parent=th); obj(boxes([((0, .37, 2.3), (1.1, .06, 2.2))], .03), cloth((.10, .30, .18), "csh"), parent=th); [obj(ball(.15, 16, "kn"), gold(), (x, .5, 3.75), parent=th) for x in (-.68, .68)]; cr = crown(th, (0, -.1, 1.45), (0, 0, .2), 1.15); CN = []
    for i in range(8):
        s = -1 if i % 2 else 1; y = 1.9 - 1.05 * (i // 2); x = s * 1.55; obj(K._M("cst", lambda: lathe([(.17, 0), (.15, .04), (.035, .07), (.03, 1.1), (.09, 1.14), (.035, 1.16), (.035, 1.34)], 16, "cst")), brass(), (x, y, 0)); CN.append((candle("c%d" % i), light("POINT", (x * .96, y, 1.55), 34, (1, .55, .2), .06), x, y, i))
    bl = light("AREA", (0, 4.2, 4.6), 60, (.9, .16, .06), 1.5, target=(0, 1, .5)); rm = light("AREA", (2.6, 3.4, 3.6), 130, (.42, .55, 1), .8, target=(0, 2.6, 1.6)); gr = obj(boxes([((0, 0, 0), (1, 1, 1))], 0) if 0 else ball(.01, 6), iron()); mo = motes(((-2, 2), (-2, 3), (.3, 4)), 70, .007); sm = [Swarm(6, "smoke", lambda r, x=x, y=y: (x, y, 1.45), 1.6, .05, .5, .05, i, color=(.55, .55, .58)) for _, _, x, y, i in CN]
    def up(t, u):
        mo.update(t)
        for (f, l, x, y, i), m in zip(CN, sm): a = .10 + .095 * (7 - i); k = 1 - smooth(u, a, a + .04); f(t, (x, y, 1.33), .25 * wob(t, i, 7), max(.001, k), .14 * max(.01, k)); l.data.energy = 34 * k * (1 + .15 * wob(t, i, 7)); m.update(t, 1 if 0 < u - a < .25 else 0)
        bl.data.energy = 40 + 420 * smooth(u, .3, 1); cam(u, (.5, -3.4, .8), (-.1, -1.7, .55), (0, 2.6, 1.9), (0, 2.7, 2.1), (23, 21), (-.03, .06), .003 + .012 * smooth(u, .6, 1), t)
    return up


@shot
def l05k(D):
    mood("noon", dens=.004, rot=(36, 0, 30), sun=5.6); ground(mat("pvd", (.64, .49, .33), (.47, .35, .24), 1, 0, .8, .6), 160, 120, .05); town(((-40, 40), (11, 60)), 70, 5, size=(5, 8), h=(5, 10), domes=4); [town(((s * 24 - 12, s * 24 + 12), (-12, 10)), 7, 6 + s, size=(5, 8), h=(5, 9)) for s in (-1, 1)]; p = person("civil", (0, 0, 0), UP, 1); P = papers(70, 4, 1.25); B = [(book(None, c=BOOKC[i % len(BOOKC)], k=1.1), i) for i in range(10)]; C_ = []
    for i in range(26): a = R(-28) + R(236) * i / 25; q = 4.5 + .7 * (i % 2); C_.append((person("civil", (q * math.cos(a), q * math.sin(a), 0), a + math.pi, i + 2), a, q, i))
    du = dust(16, lambda r: (r.uniform(-.8, .8), r.uniform(-.8, .8), .05), life=1.3, size=.45, rise=.5, spread=.9); light("AREA", (-3, -4, 5), 380, (1, .86, .62), 2, target=(0, 0, 1)); st = obj(boxes([((0, 0, .9), (.05, .05, 1.8))], .01), wood())
    def up(t, u):
        w = smooth(u, 0, .22); p.rotation_euler = (.13 * math.sin(t * 4.4), .13 * math.cos(t * 4.4), UP + 5.0 * t); p.location = (.16 * math.cos(t * 4), .16 * math.sin(t * 4), .10 * abs(math.sin(t * 7))); du.update(t)
        for o, i, q in P: a = i * 2.4 + t * (3.0 + q[0]); h = ((i * .0737 + t * .24) % 1); d = (.45 + 1.5 * h + .25 * q[1]) * (.5 + .5 * w); o.location = (d * math.cos(a), d * math.sin(a), .2 + 4.6 * h); o.rotation_euler = (q[3] + t * 2.4 * q[4], q[5] + t * 2, a)
        for o, i in B: a = i * 1.3 + t * 2.6; h = .5 + .9 * (i % 3); d = 1.1 + .3 * (i % 3); o.location = (d * math.cos(a), d * math.sin(a), h + .2 * math.sin(t * 3 + i)); o.rotation_euler = (t * 2 + i, t * 1.4, a)
        for o, a, q, i in C_: k = smooth(u, .10 + .01 * (i % 5), .34); o.location = ((q + .8 * k) * math.cos(a), (q + .8 * k) * math.sin(a), .05 * abs(math.sin(t * 7 + i)) * (1 - k)); o.rotation_euler.x = 0
        st.location = (-.9 + .0 * t, -1.3, .0); st.rotation_euler = (UP * clamp(smooth(u, 0, .1)), 0, .4); st.location.z = .05; cam(u, (-1.7, -3.7, 1.0), (1.9, -5.0, 3.4), (0, 0, 1.5), (0, .6, 1.5), (22, 23), (-.13, .12), .012, t)
    return up


@shot
def l05l(D):
    mood("room", dens=.028); study(5.6, 6, 4.4, None, False); arch_wall(5.6, 4.4, 1.5, 2.8, .5, 2.9, .62, .34, 4); g, op = arch_door(1.5, 2.75); g.location = (0, 2.7, 0); ln = chain(13, .075); l2 = chain(13, .075); lk = obj(boxes([((0, 0, 0), (.30, .12, .34))], .04), iron(), (0, 2.42, 1.42)); obj(torus(.11, .026, 24, 8, "shk"), iron(), (0, 2.42, 1.62), (UP, 0, 0)); set_chain(ln, Vector((-.85, 2.45, 1.95)), Vector((.0, 2.44, 1.5)), .05); set_chain(l2, Vector((.85, 2.45, 1.95)), Vector((.0, 2.44, 1.5)), .05); obj(boxes([((0, 2.62, .02), (1.4, .05, .03))], 0), glow("slt", (1, .78, .42), 8)); obj(boxes([((0, 2.66, 1.4), (.022, .03, 2.7))], 0), glow("slt", (1, .78, .42), 8)); sl = light("AREA", (0, 2.50, .08), 30, (1, .74, .36), .9, target=(0, 0, .0)); bm = mesh_from([(-.02, 2.6, .012), (.02, 2.6, .012), (.16, -3, .012), (-.16, -3, .012)], [(0, 1, 2, 3)], "fbm"); fb = obj(bm, glow("fbm", (1, .74, .38), 1.8, .55)); sh = shaft((0, 2.6, 2.3), (.1, -1.0, .1), .02, .28, (1, .78, .42), 1.0, .14); p = person("civil", (-.62, .5, 0), UP - .15, 1); light("AREA", (-2.2, -2.2, 3.6), 75, (.42, .58, 1), .8, target=(-.3, 1, 1)); light("AREA", (2, -1.5, 3), 34, (1, .7, .42), .6, target=(0, 2, 1.4)); [book(None, (1.15 + .05 * (i % 2), .9, .06 + .125 * i), (0, 0, .2 * i), 1.1, BOOKC[i % len(BOOKC)]) for i in range(7)]; mo = motes(((-1, 1), (-1, 2.5), (.1, 2.8)), 110, .007); tk = [obj(boxes([((-2.2 + .11 * (i % 20) + .05, 2.58, 1.1 + .42 * (i // 20)), (.022, .02, .27))], 0), glow("tly", (.78, .74, .66), .5)) for i in range(46)]
    def up(t, u):
        mo.update(t); k = 1 + .25 * math.sin(t * .8); fb.scale.x = k; sl.data.energy = 30 * k
        for i, o in enumerate(tk): o.hide_render = u < .10 + .0115 * i
        cam(u, (.2, -2.6, 1.1), (-.55, -1.55, 1.85), (-.1, 2, 1.45), (-.35, 2.4, 1.5), (21, 23), (.03, -.03), .003, t)
    return up


@shot
def l05m(D):
    mood("room", dens=.018); study(5.6, 6, 4.4, None, False); arch_wall(5.6, 4.4, 1.5, 2.8, .5, 2.9, .62, .34, 4); g, op = arch_door(1.5, 2.75); g.location = (0, 2.7, 0); ln = chain(20, .085); ds = dust(18, lambda r: (r.uniform(-.6, .6), 2.2, .04), start=D * .22, life=1.1, size=.25, rise=.5, spread=1.0, once=True, c=(.8, .66, .5)); gl = light("AREA", (0, 2.62, 1.6), 0, (1, .82, .52), 1.25, target=(0, -1.0, .2)); sk = obj(boxes([((0, 2.96, 1.5), (1.9, .04, 3.1))], 0), glow("mns", (1, .80, .48), 2.6)); sh = [shaft((x, 2.7, 2.5), (x * 1.3, -1.2, .1), .25, .7, (1, .82, .5), .9, .12) for x in (-.4, .4)]; p = person("civil", (-.05, .7, 0), UP, 1); light("AREA", (-2, -2.2, 3.4), 90, (.5, .64, 1), .8, target=(0, 1, 1)); BK = [(book(None, (0, 0, 0), (0, 0, 0), 1.15, BOOKC[i % len(BOOKC)]), i) for i in range(14)]; mo = motes(((-1.3, 1.3), (-1, 4), (.1, 2.9)), 140, .008); P = papers(18, 5, 1.0); T = .20
    def up(t, u):
        mo.update(t); ds.update(t); e = clamp(u / T); z = lerp(1.5, .07, e * e); set_chain(ln, Vector((-.75, 2.35 - .25 * e, max(.07, z + .35 * (1 - e)))), Vector((.75, 2.35 - .15 * e, max(.07, z + .30 * (1 - e)))), .30 * (1 - e) + .01); k = smooth(u, .26, .58); op(1.75 * k); gl.data.energy = 420 * k; sk.hide_render = k < .01; [setattr(s, "hide_render", k < .25) for s in sh]
        for o, i in BK:       # الكتب تعود إليه: تنهض من الأرض وتصطف كومتين
            q = smooth(u, .58 + .018 * i, .78 + .018 * i); s = -1 if i % 2 else 1; a = Vector((s * (1.3 + .2 * math.sin(i * 2)), .2 + .3 * math.sin(i * 5), .05)); b = Vector((s * .95, 1.5, .07 + .145 * (i // 2))); o.location = a.lerp(b, q) + Vector((0, 0, .8 * math.sin(q * math.pi))); o.rotation_euler = (q * TAU, 0, .12 * ((i * 7) % 5 - 2) + 1.5 * (1 - q))
        for o, i, q in P: w = k; a = i * 2.4 + t; o.location = (1.1 * math.cos(a) * (1 + .3 * q[0]), .6 + 1.0 * math.sin(a), .1 + w * (1.2 + .9 * q[1])); o.rotation_euler = (q[3] + t * q[4], q[5] + t, a)
        sj = math.exp(-(u - T) * D * 8) if u > T else 0; cam(u, (.5, -2.0, .8), (-.35, -2.9, 1.75), (0, 2, 1.3), (0, 2.2, 1.45), (22, 22), (.04, -.03), .003 + .035 * sj, t)
    return up


@shot
def l05n(D):
    mood("room", dens=.022); study(7, 7, 4.6, None, False); gm = glass(); L_ = obj(ball(.36, 40, "ln"), gm, (0, 0, 1.55)); obj(lathe([(.30, 0), (.28, .05), (.06, .1), (.05, 1.02), (.15, 1.1), (.17, 1.15)], 26, "lst"), brass(), (0, 0, .08)); obj(torus(.375, .022, 48, 8, "lrg"), brass(), (0, 0, 1.55), (UP, 0, 0)); g = inverted(2.15, 3.0, 3.05, seed=4); hl = light("POINT", (0, 2.5, 2.1), 70, (1, .66, .3), .5); sb = shaft((0, -3.2, 1.75), (0, -.3, 1.56), .05, .28, (1, .88, .62), 1.5, .20); HC = [(1, .18, .08), (1, .52, .08), (1, .88, .18), (.25, .9, .25), (.16, .55, 1), (.50, .26, 1)]; F = []
    for i, c in enumerate(HC): a = (i - 2.5) * .15; F.append((shaft((0, .32, 1.55), (3.2 * math.sin(a) * 1.35, 3.25, 1.6 + .10 * i), .05, .26, c, 1.4, .22), i))
    fg = [light("POINT", (3.0 * math.sin((i - 2.5) * .15) * 1.3, 2.9, .5), 0, c, .3) for i, c in enumerate(HC)]; light("AREA", (-2.4, -2, 3.6), 70, (.45, .6, 1), .8, target=(0, 0, 1.2)); mo = motes(((-2, 2), (-2, 3), (.5, 3.6)), 150, .008); p = person("civil", (-1.35, .9, 0), R(40), 1)
    def up(t, u):
        mo.update(t); k = smooth(u, .26, .52); g.rotation_euler.y = math.pi * (1 - k); g.location.z = lerp(2.15, 2.25, k); hl.data.energy = 70 + 40 * k
        for (s, i), l in zip(F, fg): q = u > .50 + .03 * i; s.hide_render = not q; l.data.energy = 16 if q else 0
        L_.rotation_euler.z = t; cam(u, (.95, -2.6, 1.55), (-.55, -2.9, 1.9), (0, .9, 1.75), (0, 1.4, 1.85), (25, 22), (.05, -.04), .003, t)
    return up


@shot
def l05o(D):
    mood("night", dens=.018, sun=.35); study(6.6, 7, 4.6, None, False) if 0 else None; W_, H_ = 7.0, 7.4; ground(mat("pave", (.34, .30, .28), (.20, .18, .18), .45, 0, .8, .5), 60, 90, .0); [obj(boxes([((s * 3.7, .5, 3.6), (.5, 9, 7.6))], 0), MWL()) for s in (-1, 1)]; r = random.Random(5); BR = []
    for k in range(17):
        z = .22 + .44 * k; n = 9; o = .42 * (k % 2)
        for j in range(n): x = -3.5 + .84 * j + o - .1; d = math.hypot(x, z - 2.7); BR.append((obj(K._M("brk%d" % (j % 3), lambda j=j: boxes([((0, 0, 0), (.80, .5, .41))], .05, "brk%d" % (j % 3))), stone(), (x, 3.2, z), (0, 0, r.uniform(-.02, .02))), d, x, z, r.random()))
    sk = obj(boxes([((0, 16, 4), (30, .1, 26))], 0), glow("dwn", (1, .66, .34), 1.7)); sb = sunball((0, 14, 3.0), 2.3, (1, .88, .58), 8); cl = [obj(ball(1, 12, "dcl", .3), glow("dcl", (1, .80, .62), 1.5), (x, 14.8, z), scale=(q, .2, q * .5)) for x, z, q in ((-4, 5.6, 2.0), (3.6, 6.4, 1.7), (-2.4, 7.4, 1.4), (5, 4.6, 1.2))]; gl = light("AREA", (0, 9, 3.4), 0, (1, .78, .44), 4, target=(0, 0, .9)); p = person("civil", (0, .9, 0), UP, 1); light("AREA", (-2.8, -3, 4), 90, (.42, .58, 1), 1, target=(0, 2, 1.5)); sh = [shaft((.45 * math.cos(a), 6, 2.9 + .45 * math.sin(a)), (1.5 * math.cos(a), -1.4, 1.5 + 1.2 * math.sin(a)), .10, .5, (1, .80, .48), 1, .11) for a in np.arange(0, 6.2, 1.05)]; mo = motes(((-2.5, 2.5), (-1, 3), (.3, 4.5)), 160, .010); bi = bird_flock(9, 4, .32, (.25, .13, .08))
    def up(t, u):
        q = .12 + 3.1 * smooth(u, .26, .88) ** 1.5; n = 0
        for o, d, x, z, a in BR: k = clamp((q - d + .25) / .75); o.hide_render = k >= .97; o.location = (x * (1 + .25 * k), 3.2 + 2.6 * k * k, z + .5 * k * a); o.rotation_euler = (k * 2.5 * a, k * 2 * (a - .5), 0); o.scale = (1 - .55 * k,) * 3
        sb.location.z = lerp(2.4, 3.3, u); gl.data.energy = 40 + 1500 * smooth(u, .2, .9); mo.update(t); bi(t, lambda i, t: ((-5 + 1.4 * t + .9 * (i % 4), 11, 4.2 + .33 * i), (1, .2, 0))); [setattr(s, "scale", (1, 1, 1)) for s in sh]; cam(u, (-.5, -2.6, 1.0), (.1, -3.5, 2.0), (0, 3, 2.2), (0, 3, 2.5), (22, 21), (.03, 0), .004, t)
    return up


if __name__ == "__main__":
    FPS.update(l05k=25)
    lcli()
