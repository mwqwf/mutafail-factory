# -*- coding: utf-8 -*-
"""لقطات l04: قضية سمرقند. لا يُجسّد الخليفة ولا يظهر: رسالته وختمه وضوؤه. والقاضي من الخلف.
العمارة طين ولبن: لا قباب زرقاء ولا مآذن متأخرة، فالواقعة نحو سنة مئة للهجرة."""
from kit import *  # noqa: F403
from izz import UP, gatewall  # noqa: E402

MW = lambda: mat("mudw", (.72, .53, .34), (.54, .38, .24), 1, 0, 1.2, .7, rand=.15)  # noqa: E731
CL = [(.84, .80, .70), (.10, .12, .13), (.58, .10, .07)]


def pave(c=(.60, .46, .31)): return ground(mat("pvd", c, tuple(v * .72 for v in c), .98, 0, .8, .6), 200, 120, .05)


def city(area, n=120, seed=4, hf=None, lit=0, avoid=None): return town(area, n, seed, hf, avoid, (4, 7.5), (3, 6.5), None, MW(), 0, lit)


def mwall(L, h, x, y, seed=0, gate=None, rz=UP):
    o, _ = stone_wall(L, h, 2.2, 1.6, .62, seed, True, gate, material=MW()); o.rotation_euler = (0, 0, rz); o.location = (x, y, 0); return o


@shot
def l04a(D):
    mood("dawn", dens=.0035, rot=(60, 0, 50), sun=5.5); pave(); mwall(60, 8, 0, 34, 3, (0, 5, 5.6)); [tower((x, 34, 0), 3.2, 11, i) for i, x in enumerate((-7.5, 7.5))]; obj(boxes([((0, 0, .18), (4.4, 2.6, .36)), ((0, 0, .46), (3.2, 1.8, .22))], .04), wood()); obj(boxes([((0, 0, .60), (2.9, 1.6, .08))], .03, "rug"), cloth((.56, .10, .07)), (0, 0, 0)); j = person("sheikh", (0, .05, .28), UP, 0, .82); book(None, (.72, .15, .68), (0, 0, .4), .9); r = random.Random(3); P = [(-7.2 + 1.2 * (i % 13), 6.2 + 1.5 * (i // 13)) for i in range(91)]; L, mv = crowd("soldier", P, -UP, 3, 9, .05); sp_ = [spear(None, (x + .36, y, 0), (0, 0, 0), 2.7) for x, y in P[:39]]; H = [beast("horse", (x, y, 0), -UP, c, ("emir", i), i) for i, (x, y, c) in enumerate(((-4.2, 19, (.28, .15, .08)), (0, 18.4, (.84, .81, .76)), (4.2, 19, (.12, .08, .06))))]; bn = [banner((x, y, 0), CL[i % 3], 6, 2.2, 1.3, i) for i, (x, y) in enumerate(((-5.6, 17), (5.6, 17), (-2.2, 20), (2.4, 20)))]; light("AREA", (-3, -3, 5), 420, (1, .84, .6), 2, target=(0, 1, 1)); du = dust(10, lambda r: (r.uniform(-7, 7), 5.4, .1), life=2.5, size=.7, rise=.3)
    def up(t, u):
        k = smooth(u, .52, .80)          # يتراجع الصف الأول نصف خطوة عند الحكم
        for o, p in zip(L, P): o.location.y = p[1] + 1.2 * k; o.rotation_euler.x = .03 * math.sin(t * 2 + p[0])
        for s, p in zip(sp_, P): s.location.y = p[1] + 1.2 * k; s.rotation_euler.x = -.10 * k
        [b(t) for b in bn]; [ga(t, .15, .08) for _, ga in H]; du.update(t, k); j.rotation_euler.x = 0; cam(u, (1.1, -2.9, 2.0), (-.8, -5.0, 3.5), (0, 5, 1.9), (0, 12, 2.7), (24, 25), (.05, -.03), .008, t)
    return up


@shot
def l04b(D):
    mood("dusk", dens=.0035, rot=(64, 0, -52), sun=4.6); pave(); city(((-44, 44), (26, 70)), 80, 5, lit=.1); city(((-44, -15), (-8, 24)), 14, 6); city(((15, 44), (-8, 24)), 14, 7); r = random.Random(5); P = [(x, y) for x, y in grid(12, 17, 1.35, 1.9, 0, 9, 3, .10)]; L, mv = crowd("soldier", P, UP, 3, 10, .05); sp_ = [spear(None, (x + .36, y, 0), (0, 0, 0), 2.8) for x, y in P[::3]]; bn = [banner((x, y, 0), CL[i % 3], 6.4, 2.6, 1.5, i) for i, (x, y) in enumerate(((-6, 4), (5.4, 9), (-3, 16), (3, 22), (7, 1), (-7.4, 24)))]; H = [beast("horse", (x, y, 0), UP, c, ("emir", i), i) for i, (x, y, c) in enumerate(((-1.7, -9.6, (.28, .15, .08)), (1.7, -9.9, (.80, .76, .70))))]; du = dust(20, lambda r: (r.uniform(-9, 9), r.uniform(0, 24), .1), life=3, size=1.0, rise=.5, c=(.9, .64, .42)); sunball((-24, 190, 24), 9, (1, .60, .26), 7)
    def up(t, u): [b(t) for b in bn]; [ga(t, .15, .08) for _, ga in H]; du.update(t); [setattr(o, "rotation_euler", (0, .03 * math.sin(t * 2.2 + o.location.x), UP)) for o in L]; cam(u, (2.6, -14.5, 2.3), (-2.4, -18, 11), (0, 0, 2.2), (0, 14, 2.0), 25, (-.05, .03), .008, t)
    return up


@shot
def l04c(D):
    mood("dawn", dens=.0015, rot=(62, 0, -62), sun=5.5); hf = lambda x, y: np.clip((y - 150) / 70, 0, 1) ** .8 * 74 * (.35 + fbm(x, y, 5, 5, .022, True)) - 2.2 * np.exp(-((x - 62 - 8 * np.sin(y * .03)) / 8) ** 2) + 1.0 * fbm(x, y, 3, 3, .04)  # noqa: E731
    o = terrain(hf, (-240, 240), (-120, 330), (200, 190), None, True, "land"); me = o if hasattr(o, "data") else bpy.context.scene.objects[-1]; me.data.materials.clear(); me.data.materials.append(mat("plain", (.58, .50, .28), (.34, .40, .16), 1, 0, .04, .4, detail=8)); me.data.materials.append(mat("snow", (.94, .95, .99), (.74, .79, .88), .7, 0, .08, .3))
    for p in me.data.polygons: p.material_index = 1 if p.center.z + 6 * math.sin(p.center.x * .11) > 42 else 0
    wr = mat("wat", (.12, .34, .44), (.08, .25, .34), .12, .2, .15, .2); obj(mesh_from([(30, -120, -.6), (96, -120, -.6), (96, 160, -.6), (30, 160, -.6)], [(0, 1, 2, 3)], "riv"), wr); city(((-46, 46), (-14, 92)), 250, 6, hf, .03, lambda x, y: math.hypot(x, (y - 39) * .86) > 46); n = 20
    for i in range(n): a, b = TAU * i / n, TAU * (i + 1) / n; x0, y0, x1, y1 = 50 * math.cos(a), 39 + 58 * math.sin(a), 50 * math.cos(b), 39 + 58 * math.sin(b); L = math.hypot(x1 - x0, y1 - y0); o = mwall(L, 7.5, (x0 + x1) / 2, (y0 + y1) / 2, i, None, math.atan2(y1 - y0, x1 - x0) + UP); tower((x0, y0, 0), 2.8, 9.5, i)
    mwall(34, 15, 0, 44, 30, None); obj(boxes([((0, 52, 7), (32, 16, 14)), ((0, 54, 16), (18, 10, 8))], .2), MW()); r = random.Random(4); [palm((0, 0, -50), 7, 0)]; tm = mat("poplar", (.22, .38, .14), (.12, .24, .08), 1, 0, 1, .8); [obj(K._M("pop", lambda: lathe([(.05, 0), (.5, .8), (.62, 2.2), (.4, 4.2), (.02, 5.8)], 9, "pop", .08, 2)), tm, (x, y, at(hf, x, y)), (0, 0, r.random() * 6), r.uniform(.8, 1.4)) for x, y in ((52 + 7 * math.sin(k * .2) + r.uniform(-4, 4) + (20 if k % 2 else 0), -90 + 2.6 * k) for k in range(84))]; cl = clouds(9, ((-140, 140), (190, 260), (74, 104)), (10, 20), 5, (1, .90, .82)); bi = bird_flock(10, 4, .8)
    def up(t, u): cl(t, 2); bi(t, lambda i, t: ((-20 + 4 * t + 2.2 * (i % 5), -30 + 3 * (i % 4) + 4 * t, 30 + .8 * i), (.7, 1, 0))); cam(u, (-34, -76, 46), (4, -50, 26), (4, 30, 4), (0, 60, 15), 25, (-.06, .02), t=t)
    return up


@shot
def l04d(D):
    mood("night", dens=.010, sun=2.4, rot=(40, 0, 30)); ground(mat("wet", (.26, .22, .19), (.14, .12, .12), .28, 0, .6, .7), 160, 120, .05); mwall(46, 9, 0, 13, 3, (0, 4.6, 5.6)); [tower((x, 13, 0), 3.0, 12, i) for i, x in enumerate((-6.6, 6.6))]; g, op = arch_door(4.4, 5.4); g.location = (0, 12.3, 0); op(.5); tr = torches([(-3.5, 11.2, 0), (3.5, 11.2, 0)], 2.8, 480, .45); P = [(-1.7, 3.1), (.1, 2.6), (1.7, 3.3), (-.8, 4.6), (.95, 4.8), (-2.6, 5.0), (2.7, 5.1)]; W = [person("civil", (x, y, 0), UP + .1 * (i % 3 - 1), i) for i, (x, y) in enumerate(P)]; light("AREA", (-4, -4, 7), 420, (.55, .70, 1), 2, target=(0, 4, 1)); G = [person("soldier", (x, 11.3, 0), -UP, i) for i, x in enumerate((-2.1, 2.1))]; rm = glow("rain", (.62, .74, .95), .8, .32); r = random.Random(5); rn = [(obj(K._M("rdrop", lambda: tube([(0, 0, 0), (.012, 0, .42)], .004, 4, "rdrop")), rm), r.uniform(-4.2, 4.2), r.uniform(-2.4, 9), r.random(), r.uniform(.9, 1.2)) for _ in range(260)]; sp_ = Swarm(60, "drop", lambda q: (q.uniform(-3.6, 3.6), q.uniform(.5, 9), .05), .3, .016, 0, 0, 4, gravity=6, vel=lambda q: (q.uniform(-.3, .3), q.uniform(-.3, .3), q.uniform(.5, 1.2)))
    def up(t, u):
        tr(t); sp_.update(t)
        for o, x, y, a, v in rn: o.location = (x, y, 7.5 - 7.5 * ((t * 1.35 * v + a) % 1))
        cam(u, (.9, -2.2, 1.3), (-.6, -3.6, 2.6), (0, 6, 2.1), (0, 9, 2.6), 24, (.04, -.03), .006, t)
    return up


@shot
def l04e(D):
    mood("night", dens=.0022, sun=2.6, rot=(50, 0, -40)); hf = lambda x, y: 3.4 * np.clip(fbm(x, y, 4, 5, .045, True) - .38, 0, 1) * 3 - 3.2 * np.exp(-((x + 30 + .2 * y) / 9) ** 2 - ((y - 30) / 26) ** 2) + np.clip((y - 48) / 30, 0, 1) * 9 * fbm(x, y, 8, 4, .05, True)  # noqa: E731
    terrain(hf, (-90, 90), (-40, 110), (200, 170), mat("mapr", (.46, .36, .24), (.28, .27, .16), 1, 0, .06, .7, detail=9), True); obj(mesh_from([(-90, -40, -.5), (90, -40, -.5), (90, 110, -.5), (-90, 110, -.5)], [(0, 1, 2, 3)], "msea"), water()); r = random.Random(6); C_ = []; gm = glow("cty", (1, .66, .22), 5)
    for i in range(44):
        x, y = -44 + 92 * (i / 43) + r.uniform(-4, 4), 20 + 14 * math.sin(i * 1.7) + 10 * i / 43 + r.uniform(-5, 5); z = max(-.4, at(hf, x, y)); g = empty("ct", None, (x, y, z)); g.scale = (2.5,) * 3; obj(K._M("ctb%d" % (i % 4), lambda i=i: boxes([((random.Random(i * 9 + j).uniform(-1, 1), random.Random(i * 7 + j).uniform(-1, 1), .3), (.5, .5, random.Random(j + i).uniform(.5, 1.1))) for j in range(9)], .04, "ctb%d" % (i % 4))), MW(), parent=g); b = obj(K._M("ctg%d" % (i % 4), lambda i=i: boxes([((random.Random(i * 9 + j).uniform(-1, 1), random.Random(i * 7 + j).uniform(-1, 1) - .26, .4), (.18, .06, .22)) for j in range(9)], 0, "ctg%d" % (i % 4))), gm, parent=g); C_.append((b, x, light("POINT", (x, y - 2.2, z + 3.4), 0, (1, .62, .24), .4) if i % 4 == 0 else None))
    wv = light("POINT", (0, 0, 12), 9000, (1, .72, .32), 2); hl = obj(ball(1, 20, "hl"), glow("hl", (1, .70, .28), 1.5, .45, soft=True), scale=6)
    def up(t, u):
        fx = lerp(-50, 56, smooth(u, .05, .88)); wv.location = (fx, 24, 13); wv.data.energy = 15000; hl.location = (fx, 25, 7); hl.hide_render = True
        for b, x, l in C_: k = pop(fx - x, 0, 5); b.scale = (max(.001, k * 1.25),) * 3; (setattr(l.data, "energy", 2600 * clamp(k)) if l else 0)
        cam(u, (-34, -14, 17), (26, -8, 15), (-28, 22, 2), (30, 24, 2), 24, (-.10, .07), t=t)
    return up


@shot
def l04f(D):
    mood("dusk", dens=.0030, rot=(74, 0, -74), sun=5); hf = lambda x, y: 4.6 * np.abs(np.sin(x * .035 + .5 * np.sin(y * .03))) ** .8 * np.clip((np.abs(x) - 2) / 14, 0, 1) + 1.1 * np.sin(y * .045) + 2.2 * np.clip((y - 50) / 60, 0, 1) * fbm(x, y, 3, 3, .03) * 6  # noqa: E731
    terrain(hf, (-130, 130), (-50, 190), (190, 190), mat("dune", (.80, .54, .30), (.66, .41, .21), 1, 0, .5, .25), True); hm = mat("snw", (.92, .93, .98), (.50, .44, .46), .8, 0, .05, .4); terrain(lambda x, y: np.clip((y - 188) / 40, 0, 1) * 62 * fbm(x, y, 5, 5, .02, True) + 2, (-170, 170), (180, 270), (110, 50), hm, True, "far"); C_ = [(beast("camel", (0, 0, 0), UP, rider=("civil", i), load=None, i=i), (0, .7, -.5)[i], (4, -2.4, -8.2)[i]) for i in range(3)]; w = banner((0, 0, 0), (.95, .92, .84), 2.8, 1.2, .8, 3, facing=-UP); du = [dust(9, lambda r: (r.uniform(-.5, .5), r.uniform(-.8, .8), .1), life=1.6, size=.5, rise=.4, c=(.95, .68, .42), seed=i) for i in range(3)]; sunball((-62, 175, 26), 9, (1, .62, .28), 8); foot = mat("ftm", (.52, .32, .17), (.42, .26, .14), 1); [obj(K._M("ft", lambda: ball(.16, 8, "ft", .25)), foot, (.28 * (1 if i % 2 else -1), -30 + .62 * i, at(hf, 0, -30 + .62 * i) + .02)) for i in range(70)]
    def up(t, u):
        v = 1.9 * t
        for i, ((g, ga), x, y) in enumerate(C_): z = at(hf, x, y + v); g.location = (x, y + v, z); g.rotation_euler.x = 0; ga(t, .95); du[i].update(t, 1, (x, y + v, z))
        g = C_[0][0][0]; w(t, (g.location.x + .5, g.location.y, g.location.z + 1.9)); cam(u, (-5.5, v - 6.5, 1.5), (3.4, v - 18, 6.4), (0, v + 1, 2.2), (0, v + 12, 2.6), (23, 26), (.06, -.04), .008, t)
    return up


@shot
def l04g(D):
    mood("room", dens=.01); obj(boxes([((0, 0, -.06), (5, 4, .12))], .02), wood()); pg = obj(boxes([((0, 0, .008), (1.50, 2.0, .016))], .004), paper(), (0, .15, 0), (0, 0, .05)); ink = mat("ink", (.07, .04, .03), (.05, .03, .02), .35); r = random.Random(7); ST = []
    for l in range(7):          # خطوط مداد زخرفية غير مقروءة عمداً، فلا نص يُنسب إلى الرسالة
        x = .58
        while x > -.56: w = r.uniform(.05, .15); pts = [(x - w * j / 5, .88 - .20 * l + .022 * math.sin(j * r.uniform(1.0, 2.4) + l), .021) for j in range(6)]; ST.append(obj(tube(pts, .0085, 5, "st"), ink, rot=(0, 0, .05))); x -= w + .035
    qg = empty("quill"); obj(tube([(0, 0, 0), (.03, 0, .20), (.10, 0, .9)], .014, 8, "qs"), paper(), parent=qg); v = []; f_ = []
    for i in range(15): q = i / 14; z = .32 + .66 * q; x = .03 + .08 * q; w = .11 * math.sin(math.pi * min(1, q * 1.02)) ** .6; v += [(x, -w, z), (x + .03, 0, z + .05), (x, w, z)]
    for i in range(14): f_ += [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1), (3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2)]
    obj(mesh_from(v, f_, "fea", True), cloth((.90, .88, .84), "fea"), parent=qg); obj(lathe([(.02, 0), (.13, .01), (.15, .10), (.09, .17), (.08, .20), (.10, .21)], 20, "inkp"), brass(), (1.0, .7, 0)); obj(lathe([(.16, 0), (.15, .03), (.03, .05), (.025, .25), (.08, .27), (.05, .30)], 20, "lmp"), brass(), (-1.05, 1.0, 0)); fl = candle(); L = light("POINT", (-1.0, .85, .65), 26, (1, .56, .22), .06); light("AREA", (-1.6, -1.4, 2.8), 60, (1, .80, .54), .8, target=(0, .1, 0)); light("AREA", (1.8, 1.6, 2), 40, (.5, .66, 1), .8, target=(0, 0, 0)); sw = obj(lathe([(.01, 0), (.155, 0), (.175, .018), (.15, .035), (.11, .030), (.01, .028)], 26, "wax", .05, 3), mat("wax", (.62, .05, .04), (.45, .03, .03), .28, 0, 5, .2), (.30, -.62, .016), scale=.001); sl = empty("stamp"); obj(lathe([(.01, 0), (.105, 0), (.11, .05), (.05, .09), (.04, .22), (.075, .28), (.06, .36), (.01, .39)], 24, "stm"), brass(), parent=sl); mo = motes(((-1.5, 1.5), (-1, 1.5), (.1, 1.5)), 60, .006); [scroll(None, (1.2, -.5 + .2 * i, .07), (0, 0, .2 * i + .3), .9) for i in range(2)]; n = len(ST)
    def up(t, u):
        k = smooth(u, .03, .66) * n; i = min(n - 1, int(k)); [setattr(o, "hide_render", j > k) for j, o in enumerate(ST)]; co = ST[i].data.vertices[int((k % 1) * (len(ST[i].data.vertices) - 1))].co; a = smooth(u, .66, .74); qg.location = (co.x + 1.2 * a, co.y + .2 * a, .02 + .6 * a); qg.rotation_euler = (.25, .35 + .06 * math.sin(t * 17) * (1 - a), -.5)
        q = pop(u, .70, .76); sw.scale = (max(.001, q),) * 3; d = clamp((u - .76) / .06); b = smooth(u, .88, .96); sl.location = (.30, -.62, .05 + 1.1 * (1 - d * d) + .7 * b); sl.hide_render = u < .74; [setattr(c, "hide_render", u < .74) for c in sl.children]; fl(t, (-1.05, 1.0, .31), 0, 1, .12); L.data.energy = 26 * (1 + .15 * wob(t, 1, 7)); mo.update(t); sh = math.exp(-(u - .82) * D * 9) if u > .82 else 0; cam(u, (-.7, -1.25, 1.0), (.55, -1.75, 1.5), (0, .45, 0), (.12, -.25, 0), (30, 32), (-.05, .04), .002 + .012 * sh, t)
    return up


@shot
def l04h(D):
    mood("room", dens=.014); gr = ground(mat("pave", (.48, .38, .28), (.34, .26, .19), .7, 0, .8, .5), 60, 90, .0); arch_wall(12, 9, 3.4, 6, 1.0, 12, .9, .5, 5, MW()); m = MW()
    for s in (-1, 1): obj(boxes([((s * 5.4, 4, 4.5), (.6, 18, 9))], 0), m); [obj(lathe([(.55, 0), (.55, .25), (.38, .35), (.34, 4.6), (.52, 5.0), (.55, 5.3)], 20, "colm"), stone(), (s * 3.9, y, 0)) for y in (-1, 3.5, 8)]; [obj(boxes([((s * 3.9, 4, 5.6), (.9, 14, .6))], .05), wood())]
    gl = light("AREA", (0, 14, 5), 3200, (1, .82, .54), 3, target=(0, 2, .5)); light("AREA", (0, -6, 6), 800, (1, .78, .52), 2, target=(0, 4, .5)); obj(boxes([((0, 15, 4), (7, .1, 9))], 0), glow("hsky", (1, .80, .52), 1.5)); obj(boxes([((0, 9, .2), (4.2, 2.6, .4)), ((0, 9.2, .55), (2.6, 1.6, .3))], .05), stone()); sc, pn, tip = scales(None, (0, 6.4, 0), 1.5); j = person("sheikh", (0, 9.2, .45), UP, 0, .86)
    A_ = [person("civil", (-2.3 - .75 * (i % 2) + .1, .6 + 1.15 * (i // 2) + .2 * (i % 2), 0), UP - .25, i) for i in range(8)]; B = [person("soldier", (2.3 + .75 * (i % 2) - .1, .6 + 1.15 * (i // 2) + .2 * (i % 2), 0), UP + .25, i) for i in range(8)]; sh = [shaft((x, 13, 7.5), (x * .6, 3, .2), .5, 1.6, (1, .82, .52), .7, .08) for x in (-1.2, 1.2)]; mo = motes(((-3, 3), (0, 10), (.3, 5)), 90, .014)
    def up(t, u):
        tip(.10 * math.sin(t * 1.6) * (1 - .5 * u)); mo.update(t)
        for i, o in enumerate(A_ + B): k = pop(u, .22 + .012 * (i % 8) + (.25 if i > 7 else 0), .36 + .012 * (i % 8) + (.25 if i > 7 else 0)); o.location.z = .0; o.location.x = ((-1) if i < 8 else 1) * (1.15 + .7 * (i % 2) + 2.6 * (1 - clamp(k)))
        cam(u, (0, -5.4, 1.5), (0, -3.6, 3.3), (0, 6, 2.2), (0, 7.0, 1.9), (21, 22), (.02, -.01), .004, t)
    return up


@shot
def l04i(D):
    mood("dusk", dens=.005, rot=(68, 0, 146), sun=4.6); pave(); gatewall(0, 7, 7.5); city(((-46, 46), (-70, -6)), 90, 3, lit=.1); g, op = arch_door(6.2, 7.0); g.location = (0, -1.2, 0); P = [((i % 4 - 1.5) * 1.25, 4 - 1.5 * (i // 4)) for i in range(112)]; L, mv = crowd("soldier", P, UP, 4, 9, .05); sp_ = [spear(None, (0, 0, 0), (0, 0, 0), 2.8) for _ in range(28)]; H = [(beast("horse", (0, 0, 0), UP, c, ("emir", i), i), x, y) for i, (x, y, c) in enumerate(((-1.1, 8.6, (.28, .15, .08)), (1.1, 8.4, (.80, .76, .70))))]; bn = [banner((0, 0, 0), CL[i], 5.4, 2, 1.2, i, facing=-UP) for i in range(3)]; du = dust(9, lambda r: (r.uniform(-3, 3), r.uniform(-4, 6), .1), life=2.6, size=.8, rise=.4, c=(.9, .64, .42)); T = .30
    def up(t, u):
        op(1.7 * smooth(u, .0, .3)); v = 2.0 * max(0, t - .12 * D)
        for o, p in zip(L, P): y = p[1] - 5 + v; o.location = (p[0], y, .05 * abs(math.sin(t * 6 + p[1]))); o.hide_render = False
        for s, p in zip(sp_, P[::4]): s.location = (p[0] + .36, p[1] - 5 + v, 0)
        for (q, ga), x, y in H: q.location = (x, y - 5 + v, 0); ga(t, 1.1)
        for b, (x, y) in zip(bn, ((-2.4, 2), (2.4, -2), (0, -8))): b(t, (x, y - 5 + v, .2))
        du.update(t, smooth(u, .1, .4), (0, v - 6, 0)); cam(u, (1.0, 14.5, 1.5), (5.0, 21.5, 7.6), (0, 0, 2.9), (0, 6, 1.6), (23, 25), (-.03, .05), .010, t)
    return up


@shot
def l04j(D):
    sky((.03, .025, .03), (.11, .07, .05), power=.7); fog((.03, .02, .02), 0); ground(mat("dkfl", (.20, .14, .10), (.12, .08, .06), .5, 0, 2, .4), 40, 60, 0); sc, pn, tip = scales(None, (0, 0, 0), 1.0); light("AREA", (-2.4, -2.6, 3.6), 240, (1, .80, .5), .8, target=(0, 0, 1.2)); light("AREA", (2.6, 2.0, 2.4), 260, (.45, .62, 1), 1, target=(0, 0, 1.2)); saber(pn[0], .80, (.02, 0, .14), (0, R(82), .5)); shield(pn[0], (-.05, .05, .16), (.2, .1, 0), .30, (.52, .09, .06)); sp = obj(lathe([(.02, 0), (.15, .04), (.15, .16), (.08, .27), (.01, .33)], 20, "helm"), steel(), (.02, -.14, .08), parent=pn[0]); s = scroll(pn[1], (0, 0, .11), (0, 0, .5), .55); mo = motes(((-1.5, 1.5), (-1, 1.5), (.2, 2.8)), 90, .007); gl = light("POINT", (1, -.2, 1.6), 0, (1, .70, .3), .1); rg = obj(torus(.5, .012, 48, 6, "hr"), glow("hr", (1, .74, .28), 3, .8, soft=False), parent=pn[1], loc=(0, 0, .06), scale=.001)
    def up(t, u):
        k = smooth(u, .30, .58); osc = .07 * math.exp(-max(0, u - .58) * D * 1.6) * math.sin(max(0, u - .58) * D * 7); tip(lerp(-.34, .38, k) + osc); q = pop(u, .56, .7); rg.scale = (max(.001, q * (1 + .05 * math.sin(t * 5))),) * 3; gl.data.energy = 22 * clamp(q); gl.location = (1.0, -.3, 1.35); mo.update(t); cam(u, (-1.5, -5.4, 1.45), (1.3, -4.7, 1.2), (0, 0, 1.2), (.12, 0, 1.1), (29, 30), (-.05, .05), .003, t)
    return up


@shot
def l04k(D):
    mood("dusk", dens=.0035, rot=(76, 0, 166), sun=4.2); W_ = water((.06, .18, .24)); W_ and obj(mesh_from([(-60, -12, 0), (60, -12, 0), (60, 200, 0), (-60, 200, 0)], [(0, 1, 2, 3)], "pool"), W_); sunball((4, 180, 17), 13, (1, .60, .26), 7); cl = clouds(8, ((-90, 90), (150, 190), (26, 60)), (8, 15), 3, (1, .62, .40)); g = saber(None, 1.7); sc, pn, tip = scales(None, (.0, 4.2, -4.6), 1.75); book(pn[0], (0, 0, .06), (0, 0, .3), .5); scroll(pn[1], (0, 0, .1), (0, 0, .4), .5); R1 = rings(5, (1, .78, .45)) if 0 else None; rg = [obj(torus(1, .014, 48, 5, "rpl"), glow("rpl", (1, .70, .42), 1.6, .5), scale=.001) for _ in range(5)]; light("AREA", (-3, -3, 4), 340, (1, .80, .54), 1.5, target=(0, 2, 1.5)); light("AREA", (4, 1, 3), 200, (.5, .66, 1), 1.5, target=(0, 3, 1.5)); T = .40; sp = Swarm(50, "drop", lambda r: (-.6, 1.4, .1), 1.0, .03, 0, 0, 3, gravity=6, start=D * T, once=True, vel=lambda r: (r.uniform(-1.4, 1.4), r.uniform(-1.4, 1.4), r.uniform(1.5, 4))); bi = bird_flock(8, 5, .5)
    def up(t, u):
        k = clamp(u / T); g.location = (-.6, 1.4, 1.75 - .25 * math.sin(k * 3.1) * (k < 1) * 0 + (1.1 * (1 - k ** 3) if k < 1 else -1.9 * smooth(u, T, T + .22))); g.rotation_euler = (math.pi, 0, .4 + .15 * t); z = smooth(u, .50, .84); sc.location.z = lerp(-4.8, -.12, z); tip(.05 * math.sin(t * 2) * z)
        for i, o in enumerate(rg): e = (t - D * T) * .9 - .28 * i; e2 = (t - D * .52) * .8 - .3 * i; w = e if e2 < 0 else e2; o.location = ((-.6, 1.4, .02) if e2 < 0 else (0, 4.2, .02)); o.scale = (max(.001, w * 1.3) if 0 < w < 2.2 else .001,) * 2 + (1 if 0 < w < 2.2 else .001,)
        sp.update(t); cl(t, 2); bi(t, lambda i, t: ((-14 + 3 * t + 1.9 * (i % 4), 60 + 2 * (i % 3), 16 + .9 * i), (1, .2, 0))); cam(u, (-1.4, -3.6, 1.5), (.6, -4.4, 1.9), (-.4, 2.5, 1.6), (0, 4.2, 1.9), (25, 25), (.04, -.02), .004, t)
    return up


@shot
def l04l(D):
    mood("dawn", dens=.0045, rot=(64, 0, -50), sun=5); pave(); city(((-46, -8), (0, 80)), 46, 5); city(((8, 46), (0, 80)), 46, 6); mwall(40, 8, 0, 64, 3, (0, 5, 5.6)); P = [(-4.4 + .98 * i + .1 * (i % 3), 4.2 + .5 * (i % 2)) for i in range(10)]; C1 = [person("civil", (x, y, 0), UP + .06 * (i % 3 - 1), i) for i, (x, y) in enumerate(P)]; A_ = [((i % 7 - 3) * 1.3, 15 + 1.7 * (i // 7)) for i in range(70)]; L, mv = crowd("soldier", A_, -UP, 3, 9, .05); H = [(beast("horse", (0, 0, 0), -UP, c, ("emir", i), i), x, 12.6) for i, (x, c) in enumerate(((-1.5, (.28, .15, .08)), (1.5, (.80, .76, .70))))]; bn = [banner((x, 16, 0), CL[i], 5.6, 2, 1.2, i) for i, x in enumerate((-4.6, 0, 4.6))]; sp_ = [spear(None, (x + .36, y, 0), (0, 0, 0), 2.8) for x, y in A_[:28]]; du = dust(14, lambda r: (r.uniform(-4.5, 4.5), r.uniform(10, 14), .1), life=2, size=.9, rise=.4); light("AREA", (-4, -3, 5), 420, (1, .84, .6), 2, target=(0, 5, 1)); ol = obj(tube([(0, 0, 0), (.03, 0, .5), (.1, 0, .95)], .018, 6, "brn"), wood()); lf = mat("olv", (.34, .50, .20), (.22, .36, .13), .8); ob = [obj(K._M("olf", lambda: mesh_from([(0, 0, 0), (.09, .035, .02), (.24, 0, 0), (.09, -.035, .02)], [(0, 1, 2, 3)], "olf")), lf, (.03 + .1 * (j / 9), 0, .42 + .055 * j), (0, -.6, 2.4 * j), parent=ol) for j in range(10)]
    def up(t, u):
        k = 1 - smooth(u, 0, .42); d = 7.5 * k; [setattr(o.location, "y", p[1] + d) for o, p in zip(L, A_)]; [setattr(s.location, "y", p[1] + d) for s, p in zip(sp_, A_)]
        for (q, ga), x, y in H: q.location = (x, y + d, 0); ga(t, 1.1 * (k > .03), .5 if k > .03 else .1)
        for b, x in zip(bn, (-4.6, 0, 4.6)): b(t, (x, 16 + d, 0))
        for i, o in enumerate(C1): o.location.y = P[i][1] + 1.0 * smooth(u, .5, .75) * (1 if i in (4, 5) else .25)
        e = pop(u, .58, .70); x, y = P[5][0], C1[5].location.y; ol.location = (x + .42, y + .2, lerp(.6, 1.35, clamp(e))); ol.rotation_euler = (0, .15, -.4); ol.scale = (1.9,) * 3; [setattr(o, "hide_render", u < .56) for o in [ol] + ob]; du.update(t, k + .1, (0, d, 0)); cam(u, (1.3, -.6, 1.3), (-.9, -2.6, 3.0), (0, 8, 2.0), (.3, 9, 1.8), (23, 24), (.05, -.03), .008, t)
    return up


@shot
def l04m(D):
    mood("night", dens=.007, sun=1.6); pave((.44, .34, .25)); r = random.Random(6); AW = [(.62, .12, .08), (.86, .62, .20), (.14, .36, .40), (.80, .74, .62)]; ln = []
    for s in (-1, 1):
        obj(boxes([((s * 6.4, 2 + 6.4 * i, 2.7 + .5 * (i % 2)), (4.2, 6.2, 5.6 + (i % 2))) for i in range(7)], .1), MW())
        for i in range(8):
            y = 1 + 4.2 * i; obj(mesh_from([(s * 4.35, y - 1.5, 3.0), (s * 4.35, y + 1.5, 3.0), (s * 2.7, y + 1.5, 2.45), (s * 2.7, y - 1.5, 2.45)], [(0, 1, 2, 3)], "awn"), cloth(AW[(i + (s > 0)) % 4])); obj(boxes([((s * 3.5, y, .45), (1.2, 2.5, .9))], .04), wood()); [obj(boxes([((s * 2.75, y + q, 1.2), (.07, .07, 2.5))], .01), wood()) for q in (-1.4, 1.4)]; [fruit(r.choice(("pear", "peach")), None, (s * 3.3 + r.uniform(-.35, .35), y + r.uniform(-1, 1), .96), k=1.4) for _ in range(7)]
            if i < 6: ln.append((obj(K._M("lan", lambda: lathe([(.04, 0), (.13, .05), (.16, .18), (.12, .32), (.03, .38)], 10, "lan")), glow("lan", (1, .58, .18), 4.5), (s * 2.5, y, 2.1)), light("POINT", (s * 2.2, y, 2.1), 130, (1, .58, .24), .2) if i % 2 == 0 else None, i + 9 * (s > 0)))
    P = [(person("soldier" if i % 2 else "civil", (0, 0, 0), UP, i), (-1.5, -.5, .6, 1.6)[i % 4] + r.uniform(-.1, .1), 3.4 + 2.5 * (i // 4) + .7 * (i % 2)) for i in range(20)]; Q = [(person("civil" if i % 2 else "soldier", (s * 2.2, 3.4 + 4.2 * i, 0), 0 if s > 0 else math.pi, i + 3)) for i, s in enumerate((1, -1, 1, -1))]; light("AREA", (0, -3, 5), 300, (1, .78, .5), 2, target=(0, 4, 1)); st = obj(boxes([((0, 40, 4), (30, 1, 9))], .1), MW())
    def up(t, u):
        v = 1.15 * t
        for i, (o, x, y) in enumerate(P): o.location = (x, y + v, .05 * abs(math.sin(t * 5.5 + i))); o.rotation_euler = (.04 * math.sin(t * 5.5 + i), 0, UP + .25 * math.sin(t * .9 + (i // 2) * 2) * (1 if i % 2 else -1))
        for o, l, i in ln: o.rotation_euler.x = .12 * math.sin(t * 1.8 + i); (setattr(l.data, "energy", 130 * (1 + .12 * wob(t, i, 6))) if l else 0)
        cam(u, (.8, -1.6, 1.3), (-.5, v - 1.6, 2.9), (0, 6, 1.9), (0, 12 + v, 1.6), (23, 24), (.04, -.03), .008, t)
    return up


@shot
def l04n(D):
    mood("dusk", dens=.0045, rot=(72, 0, 150), sun=4); pave(); gatewall(0, 7, 7.5); city(((-46, 46), (6, 80)), 90, 3, lit=.45); r = random.Random(3); wd = [spear(None, (-5.6 - .42 * i, -1.75 - .25 * (i % 2), 0), (-.20, .03 * (i % 3 - 1), 0), 3.0) for i in range(9)]; [shield(None, (-5.9 - .9 * i, -2.3, .42), (R(68), 0, 0), .42, CL[(i + 2) % 3]) for i in range(4)]; fr = [(spear(None, (3.75 + .30 * i, -1.9, 0), (0, 0, 0), 3.0), .06 + .07 * i, 3.75 + .30 * i) for i in range(7)]; fs = [(shield(None, (3.9 + .95 * i, -2.4, .44), (R(68), 0, 0), .44, CL[i % 3]), .30 + .08 * i) for i in range(3)]; gl = light("AREA", (0, 12, 6), 4500, (1, .72, .38), 4, target=(0, -2, .5)); P = [(person("soldier" if i % 2 else "civil", (0, 0, 0), UP, i), (-1.4, -.5, .5, 1.5)[i % 4], -6.4 + 1.5 * (i // 4) + .4 * (i % 2)) for i in range(16)]; W = [person("civil", (s * 2.9, .4, 0), -UP, i) for i, s in enumerate((-1, 1))]; bn = [banner((s * 5.4, 0, 9.3), (.86, .82, .72), 4, 2, 1.2, i) for i, s in enumerate((-1, 1))]; tr = torches([(-4.1, -2.2, 0), (4.1, -2.2, 0)], 2.8, 340, .42); light("AREA", (-3, -12, 6), 500, (1, .78, .5), 2, target=(0, -3, 1)); bi = bird_flock(8, 4, .55)
    def up(t, u):
        tr(t); [b(t) for b in bn]; v = 1.2 * t
        for i, (o, x, y) in enumerate(P): o.location = (x, y + v, .05 * abs(math.sin(t * 5.5 + i)))
        for s, a, x in fr: k = smooth(u, a, a + .10); s.location = (x, lerp(-3.4, -1.75, k), 0); s.rotation_euler = (lerp(.25, -.20, k), 0, 0)
        for s, a in fs: k = clamp((u - a) / .07); s.location.z = .44 + 1.4 * (1 - k * k); s.hide_render = k <= 0; [setattr(c, "hide_render", k <= 0) for c in s.children_recursive]
        bi(t, lambda i, t: ((-10 + 3 * t + 1.7 * (i % 4), 6, 15 + .8 * i), (1, .1, 0))); cam(u, (2.6, -7.6, 1.4), (-.3, -13.4, 3.2), (3.1, 0, 1.7), (.7, 1, 3.0), (23, 23), (.04, -.02), .005, t)
    return up


@shot
def l04o(D):
    mood("night", dens=.007, sun=.9); ground(mat("pave", (.36, .33, .33), (.22, .20, .22), .5, 0, .8, .6), 120, 90, .03); arch_wall(16, 15, 5.6, 9.6, 1.6, 9, .95, .55, 5, MW()); g, op = arch_door(5.6, 9.4); g.location = (0, 8.7, 0); hf = lambda x, y: -np.clip((y - 12) / 8, 0, 1) * 2 + np.clip((y - 24) / 80, 0, 1) * 24  # noqa: E731
    terrain(hf, (-80, 80), (11, 150), (80, 80), MW(), False); town(((-34, 34), (30, 110)), 150, 6, hf, None, (4, 7), (3, 7), None, MW(), 0, .75); [light("POINT", (x, y, 8 + .28 * (y - 24)), 3600, (1, .60, .24), 1) for x, y in ((-8, 36), (9, 44), (0, 62), (-14, 70), (14, 80))]; gl = light("AREA", (0, 15, 5), 0, (1, .76, .42), 4, target=(0, 0, .8)); sunball((-6, 146, 50), 9, (1, .84, .58), 4); sc, pn, tip = scales(None, (0, 5.2, .36), 1.25); obj(boxes([((0, 5.2, .09), (2.6, 1.8, .18)), ((0, 5.2, .27), (1.8, 1.2, .18))], .03), stone()); light("AREA", (-3, 0, 5), 190, (1, .80, .52), 1, target=(0, 5.2, 1.6)); sh = [shaft((x, 15, 8), (x * .5, 1, .2), .6, 2.0, (1, .76, .42), .8, .09) for x in (-1.5, 1.5)]; mo = motes(((-3, 3), (0, 9), (.3, 6)), 120, .016); fl = [(obj(K._M("lan2", lambda: lathe([(.04, 0), (.13, .05), (.16, .18), (.12, .32), (.03, .38)], 10, "lan2")), glow("lan2", (1, .62, .22), 5)), random.Random(i).uniform(-12, 12), random.Random(i + 50).uniform(24, 60), random.Random(i + 99).uniform(0, 9)) for i in range(26)]
    def up(t, u):
        k = smooth(u, .08, .55); op(1.75 * k); gl.data.energy = 2600 * k + 40; [setattr(s, "hide_render", k < .2) for s in sh]; mo.update(t); tip(.12 * math.cos(t * 1.7) * (1 - .6 * u))
        for o, x, y, z in fl: o.location = (x, y, -2 + z + 1.5 * t); o.scale = (2.2,) * 3
        cam(u, (-.9, -3.0, 1.5), (.2, -1.6, 2.7), (0, 8, 3.4), (0, 10, 3.0), (22, 23), (.03, 0), .004, t)
    return up


if __name__ == "__main__":
    lcli()
