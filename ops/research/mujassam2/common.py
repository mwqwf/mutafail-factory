# -*- coding: utf-8 -*-
"""أدوات مشتركة للقطات mujassam2 فوق tools/kit3d.py: صخور وجبال ومعدن متوهج وسماء بغيوم وقارئ لقطات."""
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

SHOTS = {}
R = math.radians


def shot(f):
    SHOTS[f.__name__] = f
    return f


def iron(): return mat("iron", (.21, .20, .20), (.09, .08, .08), .42, .85, 5, .5)
def wood(): return mat("wood", (.38, .23, .12), (.18, .10, .05), .8, 0, 3, .5, (1, 7, 7), rand=.25)
def sand(): return mat("sand", (.52, .36, .21), (.32, .21, .12), 1, 0, 1.1, .9, detail=15)
def stone(): return mat("stone", (.62, .50, .36), (.36, .28, .20), .95, 0, 2.2, .5)
def rock(): return mat("rock", (.17, .15, .16), (.07, .065, .075), .95, 0, .12, .8)


def tube(points, r=.05, n=8, name="tube"):
    """أنبوب لا يلتوي عند المنعطفات: إطاره يُنقل مع الاتجاه بدل أن يُحسب من جديد (أنبوب العدة ينقبض عند انقلاب الاتجاه)."""
    P = [Vector(p) for p in points]; v, f, side = [], [], None
    for k, p in enumerate(P):
        d = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        if side is None:
            side = d.cross(Vector((1, 0, 0)) if abs(d.x) < .8 else Vector((0, 1, 0))).normalized()
        side = (side - d * side.dot(d)).normalized(); up = d.cross(side); rr = r[k] if isinstance(r, (list, tuple)) else r
        v += [p + rr * (side * math.cos(TAU * i / n) + up * math.sin(TAU * i / n)) for i in range(n)]
    for k in range(len(P) - 1):
        for i in range(n):
            j = (i + 1) % n; f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    f += [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]
    return mesh_from(v, f, name, True)


def fbm(x, y, seed=0, octaves=5, freq=.05, ridged=False):
    """ضجيج كسوري على مصفوفات numpy بين 0 و1 تقريباً."""
    rs = np.random.RandomState(seed)
    out, amp, tot = 0, 1.0, 0
    for o in range(octaves):
        L = rs.rand(64, 64)
        u, v = x * freq * 2 ** o + 500, y * freq * 2 ** o + 500
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        g = lambda p, q: L[p % 64, q % 64]  # noqa: E731,B023
        n = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
        out = out + amp * (1 - abs(2 * n - 1) if ridged else n); tot += amp; amp *= .5
    return out / tot


def terrain(f, x=(-120, 120), y=(-120, 120), n=(160, 160), material=None, shade=False, name="terrain"):
    """أرض من دالة ارتفاع على مصفوفات. shade=False وجوه مسطحة صخرية."""
    X, Y = np.meshgrid(np.linspace(*x, n[0]), np.linspace(*y, n[1]), indexing="ij")
    Z = f(X, Y)
    idx = np.arange(n[0] * n[1]).reshape(n)
    q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    return obj(mesh_from(np.stack([X, Y, Z], -1).reshape(-1, 3), q, name, shade), material or rock(), name=name)


def hot(name, color=(.21, .20, .20), color2=(.09, .08, .08), scale=.5, glowc=(1, .20, .02), metal=.7, rough=.45):
    """حديد يُحمى: قيمة heat من 0 إلى 1 تُغيَّر بين الإطارات، والوهج متفاوت لا لون مصمت."""
    m = mat(name, color, color2, rough, metal, 4, .5)
    n, l = m.node_tree.nodes, m.node_tree.links
    if "heat" in n:
        return m
    v = n.new("ShaderNodeValue"); v.name = "heat"; v.outputs[0].default_value = 0
    tc, nz, rp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 3
    e = rp.color_ramp.elements
    e[0].position, e[0].color = .30, (glowc[0] * .35, glowc[1] * .10, 0, 1)
    e[1].position, e[1].color = .72, (1, .50, .12, 1)
    k = e.new(.52); k.color = (*glowc, 1)
    l.new(tc.outputs["Object"], nz.inputs["Vector"]); l.new(nz.outputs["Fac"], rp.inputs[0])
    l.new(rp.outputs[0], n["P"].inputs["Emission Color"]); l.new(v.outputs[0], n["P"].inputs["Emission Strength"])
    return m


def heat(name, k):
    bpy.data.materials[name].node_tree.nodes["heat"].outputs[0].default_value = k


def molten(name="molten", scale=(1.2, 1.2, .22), power=1.9):
    """معدن مذاب يجري: حرّكه بـflow(name, إزاحة)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    tc, mp, nz, rp, em, o = (n.new("ShaderNode" + x) for x in ("TexCoord", "Mapping", "TexNoise", "ValToRGB", "Emission", "OutputMaterial"))
    mp.name = "flow"; mp.inputs["Scale"].default_value = scale
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 1.4, 3, .8
    e = rp.color_ramp.elements
    e[0].position, e[0].color = .34, (.55, .06, .0, 1); e[1].position, e[1].color = .74, (1, .74, .16, 1)
    k = e.new(.54); k.color = (1, .33, .012, 1)
    em.name = "E"; em.inputs[1].default_value = power
    l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs["Vector"]); l.new(nz.outputs["Fac"], rp.inputs[0])
    l.new(rp.outputs[0], em.inputs[0]); l.new(em.outputs[0], o.inputs[0])
    return m


def flow(name, z):
    bpy.data.materials[name].node_tree.nodes["flow"].inputs["Location"].default_value[2] = z


def clouds(n, area, size=(6, 14), seed=0, color=(.95, .95, .98), squash=.38, alpha=.75):
    """غيوم متراكمة من كرات ناعمة. تعيد دالة انسياب (t, سرعة)."""
    r = random.Random(seed); L = []
    for _ in range(n):
        c = [r.uniform(*a) for a in area]; s = r.uniform(*size)
        for _ in range(5):
            o = obj(K._M("cloudb", lambda: ball(1, 16, "cloudb")), mat("cloudm", (.97, .96, .95), (.86, .88, .93), 1, 0, .25, .5, emit=color, power=.30), (c[0] + r.uniform(-1, 1) * s, c[1] + r.uniform(-.5, .5) * s, c[2] + r.uniform(0, .25) * s), scale=(s * r.uniform(.5, .9), s * r.uniform(.5, .9), s * squash * r.uniform(.6, 1)))
            L.append((o, o.location.x))
    def up(t, v=1.0):
        for o, x in L:
            o.location.x = x + t * v
    return up


def rings(n=5, color=(1, .75, .35), name="wave", thick=.02):
    """حلقات نداء تتسع. up(t, مركز، اتجاه، أقصى قطر، سرعة، قوة)."""
    L = [obj(K._M("ringw%.3f" % thick, lambda: torus(1, thick, 48, 6, "ringw%.3f" % thick)), glow(name, color, 2.4, .8, by_object=True), scale=.001) for _ in range(n)]
    def up(t, c, to=(0, 0, 1), rmax=4, speed=.5, k=1.0, rise=0.0):
        q = Vector(to).to_track_quat("Z", "Y").to_euler()
        for i, o in enumerate(L):
            a = (t * speed + i / n) % 1.0
            o.location = Vector(c) + Vector(to).normalized() * rise * a; o.rotation_euler = q
            s = max(.001, rmax * a); o.scale = (s, s, s * .6 + .2); o.color = (*color, max(0, (1 - a) ** 1.3 * min(1, a * 6) * k)); o.hide_render = k <= .01
    return up


def bird_flock(n, seed=0, size=.5, color=(.93, .92, .90)):
    """طيور بجناحين يرفّان. place(i, t) دالة الموضع والاتجاه."""
    wing = mesh_from([(0, -.25, 0), (1.0, -.30, .12), (1.75, -.60, .05), (1.0, .18, .12), (0, .28, 0)], [(0, 1, 3, 4), (1, 2, 3)], "bw")
    wingl = mesh_from([(0, -.25, 0), (-1.0, -.30, .12), (-1.75, -.60, .05), (-1.0, .18, .12), (0, .28, 0)], [(0, 4, 3, 1), (1, 3, 2)], "bwl")
    body = lathe([(.01, -.8), (.14, -.45), (.19, 0), (.13, .45), (.09, .65), (.01, .85)], 10, "bb")
    tail = mesh_from([(-.07, -.6, 0), (.07, -.6, 0), (.26, -1.15, 0), (-.26, -1.15, 0)], [(0, 1, 2, 3)], "bt")
    ma = mat("bird%.2f" % color[0], color, tuple(c * .75 for c in color), .8, 0, 6, .1)
    r = random.Random(seed); L = []
    for i in range(n):
        g = empty("bird"); g.scale = (size * r.uniform(.8, 1.2),) * 3
        obj(body, ma, rot=(-math.pi / 2, 0, 0), parent=g); obj(tail, ma, parent=g)
        a, b = obj(wing, ma, parent=g), obj(wingl, ma, parent=g)
        L.append((g, a, b, r.random() * 6, r.uniform(7, 10)))
    def up(t, place):
        for i, (g, a, b, ph, f) in enumerate(L):
            p, d = place(i, t)
            g.location = p; d = Vector(d); g.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
            w = .15 + .6 * math.sin(t * f + ph); a.rotation_euler.y = -w; b.rotation_euler.y = w
    return up


def grass(area, n=300, h=(.3, .8), seed=0, color=(.20, .30, .08), avoid=None, width=.035, name="grass"):
    r = random.Random(seed); v, f = [], []
    for _ in range(n):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        if avoid and avoid(x, y):
            continue
        a, H, lean = r.random() * TAU, r.uniform(*h), r.uniform(.1, .5)
        dx, dy = math.cos(a), math.sin(a); w = width * r.uniform(.7, 1.4) * (H / h[1] + .3); b = len(v)
        for k in range(5):
            s = k / 4; q = lean * H * s * s; ww = w * (1 - s * .96)
            v += [(x + dx * q - dy * ww, y + dy * q + dx * ww, H * (s - .18 * s * s)), (x + dx * q + dy * ww, y + dy * q - dx * ww, H * (s - .18 * s * s))]
        f += [(b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2) for k in range(4)]
    return obj(mesh_from(v, f, name, True), mat(name, color, tuple(c * .5 for c in color), .7, 0, 2, 0, rand=.4), name=name)


def cli(here=HERE):
    sec = json.loads((here / "seconds.json").read_text())
    p = argparse.ArgumentParser()
    p.add_argument("work"); p.add_argument("shots", nargs="+"); p.add_argument("--preview", type=int, default=0)
    p.add_argument("--size", default="486x864"); p.add_argument("--samples", type=int, default=4); p.add_argument("--fps", type=float, default=12.5); p.add_argument("--threads", type=int, default=0)
    a = p.parse_args()
    w, h = map(int, a.size.split("x"))
    for s in a.shots:
        D = sec[s]; reset(w, h, a.samples, a.threads)
        up = SHOTS[s](D)
        out = Path(a.work) / ("preview" if a.preview else "frames") / s
        out.mkdir(parents=True, exist_ok=True)
        fps = max(a.fps, FPS.get(s, 0)); n = round(D * fps)
        fr = [round((n - 1) * (k + .5) / a.preview) for k in range(a.preview)] if a.preview else None
        if a.preview:
            [f.unlink() for f in out.glob("*.png")]
        render(up, D, str(out), fps, fr)
        print("✅", s, n, flush=True)


FPS = {}        # لقطات الحركة السريعة بعدد إطارات كامل، فلا إطار مولّد


def candle(name="candle"):
    """لهب سراج واحد من طبقتين. up(t, موضع، ميل، قوة)."""
    from kit3d import _flame_mesh
    a = obj(K._M("cflame", _flame_mesh), glow(name + "o", (1, .30, .03), 2.2, .75, soft=True)); b = obj(K._M("cflame", _flame_mesh), glow(name + "i", (1, .66, .20), 4))
    def up(t, p, lean=0, k=1.0, size=.3):
        for o, q in ((a, 1.0), (b, .58)):
            o.location = p; o.scale = (size * q * .8, size * q * .8, size * q * k * (1 + .10 * wob(t, 1, 9))); o.rotation_euler = (.06 * wob(t, 3, 5), lean + .08 * wob(t, 2, 6), 0)
    return up
