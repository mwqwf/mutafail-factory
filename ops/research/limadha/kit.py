# -*- coding: utf-8 -*-
"""عدة مشاهد «لماذا فعلها؟» فوق mujassam2/common.py: أشخاص من الخلف مدمجون في مجسم واحد، ودواب، ورايات، وسيوف، ومدن، وأثاث."""
import sys
from pathlib import Path

LHERE = Path(__file__).resolve().parent
sys.path.insert(0, str(LHERE.parent / "mujassam2"))
from common import *  # noqa: E402,F403
import common as C  # noqa: E402
import kit3d as K  # noqa: E402

MIL = lambda: mat("mail", (.34, .35, .37), (.13, .135, .15), .38, .85, 26, .9)  # noqa: E731
def brass(): return mat("brass", (.90, .58, .20), (.66, .38, .11), .28, .9, 3, .2)
def gold(): return mat("gold", (1.0, .66, .18), (.80, .44, .08), .25, .9, 3, .2)
def steel(): return mat("steel", (.80, .84, .90), (.56, .60, .66), .18, .95, 2, .05, (1, 1, .1), rand=.04)
def mud(): return mat("mud", (.66, .49, .32), (.46, .32, .20), 1, 0, 1.5, .6)
def plaster(): return mat("plaster", (.78, .62, .44), (.60, .45, .30), 1, 0, .7, .4)
def leather(): return mat("leather", (.36, .19, .10), (.20, .10, .05), .7, 0, 5, .4)
def paper(): return mat("paper", (.92, .82, .62), (.78, .64, .42), .95, 0, 2, .15)
def cloth(c, name=None): return mat(name or "cl%.2f%.2f%.2f" % c, c, tuple(x * .6 for x in c), .9, 0, 5, .25)
def turf(): return mat("turf", (.34, .38, .15), (.50, .42, .22), 1, 0, .35, .8)
def earthm(): return mat("earthm", (.36, .23, .13), (.20, .12, .07), 1, 0, 1.3, .9)
def water(c=(.05, .22, .30)): return mat("water", c, tuple(x * .6 for x in c), .10, .15, .9, .5)


def cam(u, a, b, ta, tb, lens=26, roll=(0, 0), shake=0, t=0, e=(0, 1), **k):
    c = smooth(u, *e)
    look([lerp(x, y, c) for x, y in zip(a, b)], [lerp(x, y, c) for x, y in zip(ta, tb)], lens if not isinstance(lens, tuple) else lerp(*lens, c), lerp(*roll, c), shake=shake, t=t, **k)


LIGHTS = {  # سماء علوية، أفق، قوة، ضباب، كثافة، شمس، لون، دوران، نجوم
 "dawn": ((.14, .28, .56), (1.0, .62, .34), .85, (.86, .58, .38), .006, 5.0, (1, .72, .46), (64, 0, -30), 0),
 "noon": ((.10, .30, .66), (.80, .74, .62), .95, (.74, .70, .62), .004, 5.2, (1, .88, .70), (42, 0, -38), 0),
 "dusk": ((.09, .13, .32), (1.0, .42, .15), .70, (.62, .28, .14), .007, 5.0, (1, .58, .28), (70, 0, 35), .3),
 "night": ((.010, .022, .060), (.05, .08, .16), .9, (.03, .05, .10), .010, 1.6, (.50, .64, 1), (48, 0, -30), 1.4),
 "room": ((.02, .03, .05), (.05, .05, .07), .55, (.06, .045, .035), .012, 0, (1, 1, 1), (0, 0, 0), 0),
}


def mood(name, dens=None, rot=None, sun=None, power=None):
    top, hor, p, fc, d, s, col, r, st = LIGHTS[name]
    sky(top, hor, power=power or p, stars=st); fog(fc, d if dens is None else dens); s = s if sun is None else sun
    return light("SUN", (0, 0, 60), s, col, .02, tuple(R(a) for a in (rot or r))) if s else None


# ───────── أشخاص ─────────
def bake(root):
    """يدمج مجموعة قطع في مجسم واحد بموادها، فيُكرَّر الحشد بلا ثقل."""
    bpy.context.view_layer.update(); inv = root.matrix_world.inverted(); V, F, MI, M, n = [], [], [], [], 0; L = [o for o in root.children_recursive if o.type == "MESH"]
    for o in L:
        me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); A = np.array(inv @ o.matrix_world); v = v.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]; V.append(v)
        m = o.material_slots[0].material; M.append(m) if m not in M else None; i = M.index(m)
        for p in me.polygons:
            F.append([x + n for x in p.vertices]); MI.append(i)
        n += len(v)
    me = bpy.data.meshes.new("baked"); me.from_pydata(np.concatenate(V).tolist(), [], F); [me.materials.append(m) for m in M]
    me.polygons.foreach_set("material_index", MI); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    for o in L + [o for o in root.children_recursive if o.type != "MESH"] + [root]:
        bpy.data.objects.remove(o)
    return me


ROBES = [(.50, .38, .24), (.30, .36, .34), (.62, .52, .38), (.36, .22, .16), (.24, .30, .42), (.46, .44, .40), (.55, .30, .16), (.28, .26, .24)]
RICH = [(.46, .06, .06), (.06, .22, .20), (.10, .12, .36), (.34, .10, .26), (.50, .28, .05), (.12, .26, .10)]
_F = {}


def saber(parent=None, k=1.0, loc=(0, 0, 0), rot=(0, 0, 0)):
    """سيف مقوّس طوله على +z بواقٍ صغير مستدير، فلا يرسم صليباً."""
    g = empty("saber", parent, loc); g.rotation_euler = rot; g.scale = (k,) * 3; v, f = [], []; N = 16
    for i in range(N + 1):
        s = i / N; x = .16 * s * s; w = .034 * (1 - .25 * s) * (1 if s < .86 else max(.02, (1 - s) / .14)); v += [(x - w, 0, s), (x, .009, s), (x + w, 0, s), (x, -.009, s)]
    for i in range(N):
        b = 4 * i; f += [(b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j) for j in range(4)]
    obj(K._M("blade", lambda: mesh_from(v, f, "blade")), steel(), parent=g); obj(K._M("guard", lambda: ball(.06, 14, "guard", .35)), gold(), (0, 0, -.01), parent=g)
    obj(K._M("grip", lambda: lathe([(.020, -.20), (.026, -.12), (.020, -.02)], 10, "grip")), leather(), parent=g); obj(K._M("pommel", lambda: ball(.034, 10, "pommel")), gold(), (0, 0, -.21), parent=g)
    return g


def spear(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), h=2.6):
    g = empty("spear", parent, loc); g.rotation_euler = rot
    obj(K._M("shaft%.1f" % h, lambda: tube([(0, 0, 0), (0, 0, h)], .018, 6, "shaft%.1f" % h)), wood(), parent=g); obj(K._M("tip", lambda: lathe([(.02, 0), (.055, .08), (.03, .22), (.002, .34)], 6, "tip")), steel(), (0, 0, h), parent=g); return g


def shield(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), r=.36, c=(.40, .10, .06)):
    g = empty("shield", parent, loc); g.rotation_euler = rot
    obj(K._M("shd", lambda: lathe([(.001, .16), (.10, .15), (.28, .09), (.36, .02), (.37, 0)], 28, "shd", cap=False)), cloth(c, "shd%.2f" % c[0]), scale=r / .36, parent=g); obj(K._M("shr", lambda: torus(.36, .018, 28, 8, "shr")), brass(), scale=r / .36, parent=g); obj(K._M("shb", lambda: ball(.06, 12, "shb")), brass(), (0, 0, .15 * r / .36), scale=r / .36, parent=g); return g


def fig(kind, i=0):
    """مجسم شخص مدمج وجهه نحو +x. الأنواع: civil وsheikh وemir وsoldier وfrank وman."""
    key = (kind, i)
    if key in _F and _F[key].name in bpy.data.meshes:
        return _F[key]
    r = random.Random(i * 7 + len(kind)); rb = ROBES[i % 8]; wr = [(.86, .80, .68), (.74, .66, .52), (.90, .88, .84), (.60, .42, .26)][i % 4]
    if kind == "sheikh": rb, wr = (.60, .52, .40), (.96, .94, .90)
    if kind == "emir": rb, wr = RICH[i % 6], (.92, .86, .70)
    if kind == "soldier": rb = [(.44, .36, .24), (.34, .30, .24), (.50, .42, .30)][i % 3]
    if kind == "frank": rb = [(.50, .10, .08), (.42, .40, .38), (.36, .08, .08)][i % 3]
    g = K.man((0, 0, 0), 0, rb, wr, 1.75, 0, None, i * 3)
    if kind in ("emir", "soldier", "frank"):       # خوذة وزرد يستر الرأس كله
        for o in list(g.children):
            if o.name.startswith("o") and o.data.name in ("turban", "head"): bpy.data.objects.remove(o)
        obj(K._M("aven", lambda: lathe([(.30, 1.38), (.235, 1.46), (.175, 1.58), (.165, 1.72)], 20, "aven", .02, 2, cap=False)), MIL(), parent=g)
        h = lathe([(.17, 1.68), (.178, 1.74), (.15, 1.86), (.07, 1.97), (.02, 2.04), (.012, 2.16)], 20, "helm") if kind != "frank" else lathe([(.17, 1.62), (.18, 1.72), (.18, 1.86), (.14, 1.93), (.01, 1.95)], 20, "helmf")
        obj(h, steel() if kind != "emir" else brass(), parent=g); obj(K._M("hband", lambda: torus(.172, .016, 22, 6, "hband")), gold() if kind == "emir" else iron(), (0, 0, 1.73), parent=g)
    if kind == "emir":
        gl = gold(); [obj(K._M("trim%d" % k, lambda: torus(q, .018, 26, 6, "trim%d" % k)), gl, (-.045, 0, z), parent=g) for k, (q, z) in enumerate(((.375, .24), (.30, 1.32)))]; obj(K._M("belt", lambda: torus(.275, .03, 24, 8, "belt")), leather(), (0, 0, .98), parent=g)
        sh = obj(K._M("scab", lambda: tube([(0, 0, 0), (-.25, 0, -.30), (-.62, 0, -.55)], [.035, .035, .02], 8, "scab")), leather(), (-.02, .30, .98), parent=g)
    if kind == "soldier":
        shield(g, (-.33, 0, 1.05), (0, R(-90), 0), .34, [(.40, .10, .06), (.10, .22, .24), (.44, .30, .10)][i % 3])
    _F[key] = bake(g); return _F[key]


def person(kind, loc, facing=0.0, i=0, h=1.0, lean=0.0, parent=None):
    o = link(bpy.data.objects.new("p", fig(kind, i)), parent); o.location = loc; o.rotation_euler = (0, lean, facing); o.scale = (h,) * 3; return o


def crowd(kind, pts, facing=0.0, seed=0, n=8, jitter=.25):
    """pts مواضع. يعيد (الكائنات، up(t, dx, dy, k)) تمشي بهم بتمايل."""
    r = random.Random(seed); L = [(person(kind, (*p[:2], p[2] if len(p) > 2 else 0), facing + r.uniform(-jitter, jitter), r.randrange(n), r.uniform(.94, 1.05)), Vector((*p[:2], p[2] if len(p) > 2 else 0)), r.random() * 6) for p in pts]
    def up(t, dx=0, dy=0, k=1.0, hf=None):
        for o, p, ph in L:
            o.location = (p.x + dx, p.y + dy, (hf(p.x + dx, p.y + dy) if hf else p.z) + .045 * k * abs(math.sin(t * 5 + ph))); o.rotation_euler.x = .035 * k * math.sin(t * 5 + ph)
    return [x[0] for x in L], up


def grid(nx, ny, sx, sy, x0=0, y0=0, seed=0, j=.2):
    r = random.Random(seed); return [(x0 + (i - (nx - 1) / 2) * sx + r.uniform(-j, j), y0 + (k - (ny - 1) / 2) * sy + r.uniform(-j, j)) for i in range(nx) for k in range(ny)]


# ───────── دواب ─────────
def beast(kind="horse", loc=(0, 0, 0), facing=0.0, c=None, rider=None, i=0, load=None):
    """دابة وجهها +x. تعيد (المجموعة، gait(t, سرعة، شدة))."""
    P = dict(horse=(1.0, (.28, .15, .08)), donkey=(.72, (.42, .38, .34)), mule=(.88, (.24, .16, .11)), camel=(1.25, (.62, .44, .26)))[kind]; s, c0 = P; c = c or c0; m = mat("hide%.2f%.2f" % c[:2], c, tuple(x * .55 for x in c), .7, 0, 4, .2); dk = mat("mane%.2f" % c[0], tuple(x * .35 for x in c), tuple(x * .2 for x in c), .9); T = C.tube
    g = empty("beast", None, loc); g.rotation_euler = (0, 0, facing); g.scale = (s,) * 3; b = empty("bb", g); cm = kind == "camel"; k = kind
    obj(K._M("bd" + k, lambda: T([(-.88, 0, 1.18), (-.72, 0, 1.24), (-.45, 0, 1.22), (0, 0, 1.14), (.42, 0, 1.18), (.66, 0, 1.26), (.84, 0, 1.30)], [.10, .31, .37, .36, .37, .30, .12], 16, "bd" + k)), m, parent=b)
    hd = empty("hd", b, (.66, 0, 1.30))
    nk = [(0, 0, -.05), (.25, 0, .22), (.42, 0, .52), (.50, 0, .72)] if k == "horse" else [(0, 0, -.05), (.28, 0, .12), (.48, 0, .30), (.58, 0, .44)] if not cm else [(0, 0, -.18), (.34, 0, -.26), (.60, 0, .0), (.68, 0, .42), (.72, 0, .72)]
    obj(K._M("nk" + k, lambda: T(nk, [.27, .20, .16, .13] if not cm else [.22, .16, .12, .10, .10], 12, "nk" + k)), m, parent=hd); e = Vector(nk[-1])
    obj(K._M("hh" + k, lambda: T([e + Vector(p) for p in ((-.10, 0, .05), (.06, 0, .05), (.26, 0, -.10), (.46, 0, -.26), (.54, 0, -.32))], [.08, .15, .13, .09, .05], 12, "hh" + k)), m, parent=hd); el = dict(horse=.16, donkey=.34, mule=.27, camel=.10)[k]
    [obj(K._M("ear%.2f" % el, lambda: lathe([(.03, 0), (.045, el * .4), (.004, el)], 8, "ear%.2f" % el)), m, e + Vector((-.02, q * .07, .14)), (q * -.25, -.1, 0), 1, hd) for q in (-1, 1)]
    if not cm: obj(K._M("mane" + k, lambda: boxes([((lerp(-.06, .36, j / 8), 0, lerp(.24, .80, j / 8) * (1 if k == "horse" else .62) + .02), (.13, .05, .20), (0, -.9, 0)) for j in range(9)], .02, "mane" + k)), dk, parent=hd)
    else: obj(K._M("hump", lambda: ball(.36, 16, "hump", 1.1)), m, (-.08, 0, 1.46), scale=(1.1, .7, 1), parent=b)
    tl = obj(K._M("tl" + k, lambda: T([(0, 0, 0), (-.14, 0, -.10), (-.20, 0, -.45), (-.18, 0, -.85)], [.05, .05, .07 if k == "horse" else .03, .03], 8, "tl" + k)), dk, (-.88, 0, 1.26), parent=b); legs = []
    for j, (x, y) in enumerate(((.58, .17), (.58, -.17), (-.60, .18), (-.60, -.18))):
        a = empty("lg", b, (x, y, 1.08)); fr = j < 2
        obj(K._M("ul%d" % fr, lambda: T([(0, 0, .08), (.02 if fr else -.02, 0, -.25), (0 if fr else .0, 0, -.54)], [.15, .11 if fr else .13, .065], 10, "ul%d" % fr)), m, parent=a); l = empty("ll", a, (0, 0, -.52)); obj(K._M("ll", lambda: T([(0, 0, .03), (0, 0, -.25), (.01, 0, -.46)], [.068, .045, .055], 9, "ll")), m, parent=l); obj(K._M("hoof", lambda: lathe([(.085, 0), (.06, .09)], 10, "hoof")), dk, (.015, 0, -.56), parent=l); legs.append((a, l, j))
    if rider:
        kd, ri = rider; q = link(bpy.data.objects.new("rd", fig(kd, ri)), b); q.location = (-.05, 0, .72 + (.36 if cm else 0)); q.scale = (.92, .92, .95)
        rb = mat("rbl%d" % ri, ROBES[ri % 8], tuple(x * .6 for x in ROBES[ri % 8]), .9); [obj(K._M("rleg%d" % v, lambda: T([(0, v * .12, 1.52), (.22, v * .36, 1.38), (.18, v * .42, .95), (.28, v * .42, .84)], [.14, .13, .09, .05], 10, "rleg%d" % v)), rb, (0, 0, .36 if cm else 0), parent=b) for v in (-1, 1)]
        obj(K._M("sadd", lambda: lathe([(.40, -.05), (.38, .05), (.30, .12)], 18, "sadd")), cloth((.45, .10, .07), "sadd"), (-.05, 0, 1.45 + (.34 if cm else 0)), scale=(1.1, .9, 1), parent=b)
    if load == "baskets":
        for v in (-1, 1): basket(b, (-.05, v * .52, .95), .62, seed=i + v)
        obj(boxes([((-.05, 0, 1.53), (.55, 1.05, .05))], .02, "pk"), cloth((.45, .12, .08), "sadd"), parent=b)
    if load == "packs":
        [obj(boxes([((0, 0, 0), q)], .10, "pck%d" % z), cloth(cc, "pck%d" % z), p, rr, 1, b) for z, (p, q, rr, cc) in enumerate((((-.1, .46, 1.15), (.75, .34, .52), (.1, 0, 0), (.48, .32, .18)), ((-.1, -.46, 1.15), (.75, .34, .52), (-.1, 0, 0), (.30, .34, .30)), ((-.1, 0, 1.66), (.62, .85, .34), (0, 0, .1), (.56, .44, .28)), ((-.15, .05, 1.92), (.40, .55, .18), (.05, 0, .3), (.40, .12, .08))))]
    def gait(t, v=1.0, k=1.0):
        w = t * 2 * math.pi * v + i * 1.7; gal = v > 1.5
        for a, l, j in legs:
            ph = w + ([0, .5, 2.9, 3.4] if gal else [0, math.pi, math.pi * .5, math.pi * 1.5])[j]; A = (.62 if gal else .34) * k; a.rotation_euler.y = -A * math.sin(ph); l.rotation_euler.y = (1.1 if gal else .6) * k * max(0, math.cos(ph)) * (1 if j < 2 else 1)
        b.location.z = (.11 if gal else .025) * k * math.sin(w * (1 if gal else 2)); b.rotation_euler.y = (.07 if gal else .012) * k * math.sin(w + 1); hd.rotation_euler.y = (.10 if gal else .05) * k * math.sin(w * (1 if gal else 2)) + (.0 if k else .15); tl.rotation_euler.y = -(.9 if gal else .1) * k + .10 * math.sin(t * 2 + i)
    gait(0, 1, 0); return g, gait


# ───────── أشياء ─────────
PEAR = [(.01, -.075), (.06, -.07), (.092, -.02), (.085, .03), (.055, .08), (.040, .115), (.018, .135), (.002, .137)]


def fruit(kind, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0):
    g = empty("fr", parent, loc); g.rotation_euler = rot; g.scale = (k,) * 3; st = mat("stem", (.25, .14, .06), rough=.9)
    if kind == "pear": obj(K._M("pear", lambda: lathe(PEAR, 22, "pear")), mat("pearm", (.72, .74, .16), (.60, .52, .10), .38, 0, 9, .05), parent=g); obj(K._M("stem", lambda: tube([(0, 0, 0), (.008, 0, .05)], .006, 6, "stem")), st, (0, 0, .13), parent=g)
    else: obj(K._M("peach", lambda: ball(.085, 22, "peach", .94)), mat("peachm", (.95, .42, .14), (.82, .12, .07), .55, 0, 7, .05), parent=g); obj(K._M("stem", lambda: tube([(0, 0, 0), (.008, 0, .05)], .006, 6, "stem")), st, (0, 0, .065), scale=.5, parent=g)
    if int(rot[2] * 10) % 2: obj(K._M("lf", lambda: mesh_from([(0, 0, 0), (.05, .03, .015), (.11, 0, 0), (.05, -.03, .015)], [(0, 1, 2, 3)], "lf")), mat("leafm", (.16, .34, .08), (.10, .22, .05), .6), (0, 0, .14 if kind == "pear" else .08), (0, .3, rot[2]), 1, g)
    return g


def icem():
    m = bpy.data.materials.get("icem")
    return m or mat("icem", (.80, .93, 1.0), (.50, .76, .92), .10, 0, 5, .6, emit=(.30, .60, .85), power=.28)


def icecube(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), k=.14):
    return obj(K._M("iceb", lambda: boxes([((0, 0, 0), (1, .9, .8))], .12, "iceb")), icem(), loc, rot, k, parent)


def basket(parent=None, loc=(0, 0, 0), k=1.0, seed=0, full=True, ice=True):
    """سلة خوص بفاكهة وثلج، قطرها متر بمقياس 1."""
    g = empty("basket", parent, loc); g.scale = (k,) * 3; r = random.Random(seed); wv = mat("wicker", (.66, .44, .20), (.36, .21, .08), .85, 0, 22, 1.0, (1, 1, 3))
    def weave():
        v, f = [], []; n, h = 44, 13
        for a in range(h):
            for b in range(n):
                q = lerp(.34, .50, (a / (h - 1)) ** .7) + .016 * (1 if (a + b // 2) % 2 else -1); v.append((q * math.cos(TAU * b / n), q * math.sin(TAU * b / n), a * .035))
        for a in range(h - 1):
            f += [(a * n + b, a * n + (b + 1) % n, (a + 1) * n + (b + 1) % n, (a + 1) * n + b) for b in range(n)]
        return mesh_from(v + [(0, 0, 0)], f + [(len(v), (b + 1) % n, b) for b in range(n)], "weave", True)
    obj(K._M("weave", weave), wv, parent=g); [obj(K._M("brim%d" % z, lambda: torus(.50, .030, 40, 8, "brim%d" % z)), wv, (0, 0, .425 + .03 * z), parent=g) for z in (0, 1)]
    if full:
        for z in range(22):
            a = TAU * z * .382; q = .40 * math.sqrt((z + .5) / 22); h = .44 + .13 * (1 - q / .4)
            if ice and z % 4 == 1: icecube(g, (q * math.cos(a), q * math.sin(a), h), (r.random(), r.random(), r.random() * 6), .17)
            else: fruit("pear" if z % 2 else "peach", g, (q * math.cos(a), q * math.sin(a), h + .02), (r.uniform(-.7, .7), r.uniform(-.7, .7), r.random() * 6), 1.25)
    return g


def coin(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0):
    return obj(K._M("coin", lambda: lathe([(.001, 0), (.040, 0), (.046, .003), (.046, .009), (.040, .012), (.001, .012)], 20, "coin")), gold(), loc, rot, k, parent)


def coin_pile(n=120, r=.5, h=.3, seed=0, parent=None, loc=(0, 0, 0), k=1.0):
    q = random.Random(seed); L = []; g = empty("pile", parent, loc)
    for _ in range(n):
        d = r * math.sqrt(q.random()); a = q.random() * TAU; z = h * (1 - d / r) * q.uniform(.7, 1.05); L.append((coin(g, (d * math.cos(a), d * math.sin(a), z), (q.uniform(-.6, .6), q.uniform(-.6, .6), 0), k), d / r))
    obj(lathe([(r * .95, -.02), (r * .45, h * .30), (.01, h * .62)], 24, "cone%.2f%.2f" % (r, h)), gold(), parent=g); return g


def crown(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0):
    g = empty("crown", parent, loc); g.rotation_euler = rot; g.scale = (k,) * 3; gm = gold(); v, f = [], []; n = 48
    for b in range(n):
        a = TAU * b / n; h = .20 + .10 * abs(math.sin(a * 4)) ** 3; c, s = math.cos(a), math.sin(a); v += [(.20 * c, .20 * s, 0), (.235 * c, .235 * s, h), (.215 * c, .215 * s, h), (.18 * c, .18 * s, 0)]
    for b in range(n):
        p, q = 4 * b, 4 * ((b + 1) % n); f += [(p + j, q + j, q + (j + 1) % 4, p + (j + 1) % 4) for j in range(4)]
    obj(mesh_from(v, f, "crn", True), gm, parent=g); [obj(K._M("cr%d" % z, lambda: torus(q, .014, 40, 8, "cr%d" % z)), gm, (0, 0, h), parent=g) for z, (q, h) in enumerate(((.202, .01), (.212, .09)))]
    for b in range(8):
        a = TAU * (b + .5) / 8; obj(K._M("gem", lambda: ball(.024, 10, "gem")), glow("gem%d" % (b % 2), ((.9, .04, .05), (.05, .25, .9))[b % 2], .9), (.212 * math.cos(a), .212 * math.sin(a), .05), parent=g); obj(K._M("pearl", lambda: ball(.018, 10, "pearl")), mat("pearlm", (.95, .92, .85), rough=.2), (.226 * math.cos(a), .226 * math.sin(a), .305), parent=g)
    return g


def scales(parent=None, loc=(0, 0, 0), k=1.0):
    """ميزان: tip(زاوية) موجبها ينزل كفة +x. يعيد (المجموعة، الكفتان، tip)."""
    g = empty("sc", parent, loc); g.scale = (k,) * 3; b = brass(); obj(lathe([(.42, 0), (.40, .06), (.14, .12), (.06, .22), (.045, 1.0), (.06, 1.05), (.04, 1.1), (.035, 1.9), (.07, 1.95), (.02, 2.04)], 24, "post"), b, parent=g); bm = empty("bm", g, (0, 0, 1.92)); T = C.tube
    obj(T([(-1.0, 0, .02), (-.85, 0, -.05), (-.45, 0, .04), (0, 0, .10), (.45, 0, .04), (.85, 0, -.05), (1.0, 0, .02)], [.02, .03, .038, .05, .038, .03, .02], 10, "beam"), b, parent=bm); P = []
    for s in (-1, 1):
        p = empty("pan", g); obj(K._M("pan", lambda: lathe([(.01, -.10), (.20, -.08), (.36, -.02), (.42, .05), (.43, .05), (.37, -.03), (.20, -.10), (.01, -.12)], 32, "pan", cap=False)), b, parent=p)
        [obj(T([(.41 * math.cos(a), .41 * math.sin(a), .05), (0, 0, 1.02)], .007, 5, "str%.1f" % a), b, parent=p) for a in (R(90), R(210), R(330))]; P.append((p, s))
    def tip(a):
        bm.rotation_euler.y = a
        for p, s in P: p.location = (s * math.cos(a) * 1.0, 0, 1.92 - s * math.sin(a) * 1.0 - 1.0)
    tip(0); return g, [p for p, s in P], tip


def scroll(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0, seal=True):
    g = empty("scr", parent, loc); g.rotation_euler = rot; g.scale = (k,) * 3; obj(K._M("scrl", lambda: lathe([(.03, -.30), (.055, -.30), (.055, .30), (.03, .30)], 20, "scrl")), paper(), rot=(0, math.pi / 2, 0), parent=g)
    if seal: obj(K._M("rib", lambda: torus(.058, .008, 20, 6, "rib")), cloth((.55, .05, .04), "ribm"), rot=(0, math.pi / 2, 0), parent=g); obj(K._M("wax", lambda: lathe([(.001, 0), (.05, 0), (.055, .008), (.045, .018), (.030, .014), (.001, .014)], 18, "wax", .06)), mat("waxm", (.55, .03, .03), (.38, .02, .02), .35), (0, 0, .055), parent=g)
    return g


def book(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0, c=(.40, .10, .06)):
    g = empty("book", parent, loc); g.rotation_euler = rot; g.scale = (k,) * 3; cv = cloth(c, "bk%.2f" % c[0]); obj(K._M("bkc", lambda: boxes([((0, 0, .045), (.30, .22, .014)), ((0, 0, -.045), (.30, .22, .014)), ((0, -.11, 0), (.30, .014, .104))], .005, "bkc")), cv, parent=g); obj(K._M("bkp", lambda: boxes([((0, .003, 0), (.285, .205, .078))], .003, "bkp")), paper(), parent=g); obj(K._M("bkm", lambda: torus(.05, .006, 20, 5, "bkm")), gold(), (0, 0, .053), parent=g); return g


BOOKC = [(.40, .10, .06), (.10, .24, .22), (.14, .16, .36), (.44, .28, .08), (.26, .14, .08)]


def sheet(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0):
    def mk():
        v = [(x * .11, y * .15, .03 * math.sin(x * 1.6 + y)) for x in np.linspace(-1, 1, 5) for y in np.linspace(-1, 1, 6)]; return mesh_from(v, [(i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6) for i in range(4) for j in range(5)], "sheet", True)
    return obj(K._M("sheet", mk), paper(), loc, rot, k, parent)


def banner(loc, c, h=4.0, w=1.3, H=.9, seed=0, facing=0.0, pole=True):
    """راية خالية تخفق. تعيد up(t, إزاحة)."""
    g = empty("bn", None, loc); g.rotation_euler = (0, 0, facing); nx, ny = 12, 4; v = [(w * i / nx, 0, h - H * j / ny) for i in range(nx + 1) for j in range(ny + 1)]; f = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(nx) for j in range(ny)]
    me = mesh_from(v, f, "flag%d" % seed, True); obj(me, cloth(c, "flag%.2f%.2f" % c[:2]), parent=g)
    if pole: obj(K._M("pole%.1f" % h, lambda: tube([(0, 0, 0), (0, 0, h + .15)], .035, 8, "pole%.1f" % h)), wood(), parent=g); obj(K._M("knob", lambda: ball(.07, 10, "knob")), brass(), (0, 0, h + .18), parent=g)
    a = np.array(v); base = np.array(loc, float)
    def up(t, d=(0, 0, 0)):
        x = a[:, 0] / w; q = a.copy(); q[:, 1] = .20 * w * x * np.sin(x * 6 - t * 8 + seed) + .05 * x * np.sin(a[:, 2] * 5 + t * 6); q[:, 2] -= .12 * w * x * x * (1 + .4 * math.sin(t * 2 + seed)); me.vertices.foreach_set("co", q.ravel()); me.update(); g.location = base + np.array(d)
    return up


def tent(loc, c=(.80, .66, .36), r=2.4, h=3.0, seed=0, lit=False):
    g = empty("tent", None, loc); g.rotation_euler = (0, 0, seed * 1.3); m = cloth(c, "tn%.2f%.2f" % c[:2]); c2 = cloth(tuple(x * .55 for x in c), "tr%.2f%.2f" % c[:2])
    def mk():
        v, f = [], []; n = 36; ro = [(1.0, 0), (.97, .42), (1.04, .45), (.62, .66), (.30, .84), (.06, 1.0)]
        for q, z in ro:
            for b in range(n):
                a = TAU * b / n; w = 1 + .035 * math.cos(a * 12); v.append((q * w * math.cos(a), q * w * math.sin(a), z))
        for k in range(len(ro) - 1):
            for b in range(n):
                if k == 0 and b in (0, 1, n - 1, n - 2): continue
                f.append((k * n + b, k * n + (b + 1) % n, (k + 1) * n + (b + 1) % n, (k + 1) * n + b))
        return mesh_from(v, f, "tentm", False)
    obj(K._M("tentm", mk), m, scale=(r, r, h), parent=g); obj(K._M("tband", lambda: torus(1.0, .02, 36, 6, "tband")), c2, (0, 0, h * .44), scale=(r * 1.02, r * 1.02, r), parent=g); obj(K._M("knob", lambda: ball(.07, 10, "knob")), brass(), (0, 0, h * 1.01), scale=2, parent=g)
    if lit: light("POINT", Vector(loc) + Vector((0, 0, h * .35)), 130 * r, (1, .55, .22), .3)
    return g


def town(area, n=200, seed=1, hf=None, avoid=None, size=(4, 7), h=(3, 6), roof=None, wall=None, domes=0, lit=0, dome_c=(.78, .66, .46)):
    """بيوت متراصة: سطوح مستوية أو قرميد، ونوافذ قد تُضاء، وقباب. hf ارتفاع الأرض."""
    r = random.Random(seed); W, T, D, pos, G = [], [], [], [], []; z = lambda x, y: float(hf(np.array([x]), np.array([y]))[0]) if hf else 0  # noqa: E731
    for _ in range(n * 6):
        if len(pos) >= n: break
        x, y, w, d = r.uniform(*area[0]), r.uniform(*area[1]), r.uniform(*size), r.uniform(*size)
        if avoid and avoid(x, y) or any(abs(x - a) < (w + c) / 2 + .5 and abs(y - b) < (d + e) / 2 + .5 for a, b, c, e in pos): continue
        pos.append((x, y, w, d)); q, a = z(x, y), r.uniform(-.1, .1); H = r.uniform(*h); W.append(((x, y, q + H / 2 - .5), (w, d, H + 1), (0, 0, a)))
        if roof: T.append(((x, y, q + H + .2), (w + .4, d + .4, .45), (0, 0, a)))
        else: T += [((x, y + s * d / 2 * .96, q + H + .2), (w, .22, .5), (0, 0, a)) for s in (-1, 1)] + [((x + s * w / 2 * .96, y, q + H + .2), (.22, d, .5), (0, 0, a)) for s in (-1, 1)]
        if r.random() < .25 and not roof: W.append(((x + w * .2, y, q + H + .8), (w * .4, d * .45, 1.8), (0, 0, a)))
        for s in range(int(w / 1.6)): (G if r.random() < lit else D).append(((x - w / 2 + .9 + s * 1.55, y - d / 2 - .04, q + H * r.choice((.45, .68))), (.5, .1, .8)))
        for s in range(int(d / 1.6)): (G if r.random() < lit else D).append(((x + w / 2 + .04, y - d / 2 + .9 + s * 1.55, q + H * r.choice((.45, .68))), (.1, .5, .8)))
    obj(boxes(W, .05, "tw"), wall or plaster()); obj(boxes(T, .05, "tt"), roof or wall or plaster()); D and obj(boxes(D, 0, "td"), mat("dwin", (.10, .08, .07), (.06, .05, .05), .9)); G and obj(boxes(G, 0, "tg"), glow("litwin", (1, .56, .18), 3))
    dm = mat("dome", dome_c, tuple(x * .7 for x in dome_c), .8, 0, 1, .2)
    for a, b, c, e in sorted(pos, key=lambda p: -p[2] * p[3])[:domes]:
        q = min(c, e) * .46; zz = z(a, b) + h[1]; obj(K._M("drum", lambda: lathe([(1, -1.6), (1, .3), (1.04, .32), (1.0, .45), (.97, .7), (.82, 1.05), (.52, 1.36), (.12, 1.52), (.01, 1.56)], 28, "drum")), dm, (a, b, zz), scale=q); obj(K._M("knob", lambda: ball(.07, 10, "knob")), brass(), (a, b, zz + q * 1.62), scale=5)
    return pos


def palm(loc, h=7, seed=0, k=1.0):
    r = random.Random(seed); bx, by = r.uniform(-.9, .9), r.uniform(-.9, .9); g = empty("palm", None, loc); g.scale = (k,) * 3; g.rotation_euler = (0, 0, seed); obj(C.tube([(0, 0, -.3), (bx * .3, by * .3, h * .4), (bx * .7, by * .7, h * .75), (bx, by, h)], [.30, .21, .18, .17], 9, "trk%d" % (seed % 5)) if True else None, mat("trunk", (.42, .29, .17), (.24, .15, .08), .95, 0, 5, .9), parent=g); H = []
    def frond():
        v, f = [], []; P = [(s * 3.0, 0, 1.0 * s - 2.3 * s * s) for s in np.linspace(0, 1, 15)]
        for i, p in enumerate(P):
            for q in (-1, 1):
                w = .95 * math.sin(math.pi * min(1, .15 + i / 15 * .85)) ** .7; b = len(v); v += [(p[0], 0, p[2]), (p[0] + .13, 0, p[2]), (p[0] + .42, q * w, p[2] - .42 * w)]; f.append((b, b + 1, b + 2))
        return mesh_from(v, f, "frond")
    for i in range(15):
        H.append(obj(K._M("frond", frond), mat("palmleaf", (.20, .34, .08), (.12, .22, .05), .6, 0, 3, .1, rand=.3), (bx, by, h), (0, -.15 - .55 * (i % 3) / 2 + .3, TAU * i / 15 * 1.0 + .2 * (i % 2)), 1, g))
    return H


def arch_door(w=2.4, h=3.6, seed=0, parent=None):
    """باب خشب بمصراعين وعقد. يعيد (المجموعة، open(زاوية)). وجهه نحو -y، وفتحته في الأصل."""
    g = empty("door", parent); L = []; r = w / 2
    for s in (-1, 1):
        a = empty("leaf", g, (s * r, 0, 0)); it = []; n = 6
        for k in range(n):
            x = (k + .5) / n * r; top = h - r + math.sqrt(max(0, r * r - (r - x) ** 2)); it.append(((-s * x, 0, top / 2), (r / n - .012, .09, top)))
        obj(boxes(it, .012, "leaf%d" % s), wood(), parent=a); obj(boxes([((-s * r / 2, -.06, z), (r * .96, .03, .14)) for z in (h * .16, h * .42, h * .62)], .01, "strap%d" % s), iron(), parent=a)
        [obj(K._M("stud", lambda: ball(.035, 8, "stud")), brass(), (-s * (x + .5) / 4 * r, -.085, z), parent=a) for x in range(4) for z in (h * .16, h * .42, h * .62)]; obj(K._M("dring", lambda: torus(.09, .016, 20, 7, "dring")), brass(), (-s * r * .84, -.10, h * .36), (math.pi / 2, 0, 0), 1, a); L.append((a, s))
    def op(a):
        for o, s in L: o.rotation_euler.z = s * a
    return g, op


def arch_wall(W, H, w, h, thick=.7, y=0.0, bw=.62, bh=.34, seed=0, m=None):
    """جدار حجر على محور x فيه فتحة بعقد عند الأصل."""
    o, _ = stone_wall(W, H, thick, bw, bh, seed, False, (0, w, h), material=m or stone(), name="aw%d" % seed); o.rotation_euler = (0, 0, R(-90)); o.location = (0, y, 0); return o


def dust(n, spawn, start=0, c=(.72, .56, .38), **k):
    return Swarm(n, "smoke", spawn, color=c, **{**dict(life=2.0, size=.8, rise=.5, spread=.5, start=start), **k})


def motes(area, n=60, size=.010, seed=9): return Swarm(n, "spark", lambda r: tuple(r.uniform(*a) for a in area), 6, size, .04, .10, seed)


def torches(pts, h=2.2, power=160, size=.35, seed=0):
    L = []
    for i, p in enumerate(pts):
        obj(K._M("tpole%.1f" % h, lambda: tube([(0, 0, 0), (0, 0, h)], .05, 7, "tpole%.1f" % h)), wood(), p); q = Vector(p) + Vector((0, 0, h)); L.append((Swarm(5, "flame", lambda r: (r.uniform(-.08, .08), r.uniform(-.08, .08), 0), .6, size, .9, .1, seed + i), light("POINT", q + Vector((0, 0, .5)), power, (1, .48, .15), .15), q, i))
    def up(t, k=1.0):
        for s, l, q, i in L: s.update(t, k, q); l.data.energy = power * k * (1 + .2 * wob(t, i, 8))
    return up


def room(w=7, d=7, h=5, window=None, m=None, floor=None):
    """غرفة جدارها الخلفي عند y=d/2. window=(x, z, عرض، ارتفاع) في الجدار الخلفي."""
    m = m or plaster(); B = []
    if window:
        x, z, a, b = window; B += [((-w / 4 + (x - a / 2) / 2, d / 2, h / 2), (w / 2 + x - a / 2, .3, h)), ((w / 4 + (x + a / 2) / 2, d / 2, h / 2), (w / 2 - x - a / 2, .3, h)), ((x, d / 2, (z - b / 2) / 2), (a, .3, z - b / 2)), ((x, d / 2, (h + z + b / 2) / 2), (a, .3, h - z - b / 2))]
    else: B.append(((0, d / 2, h / 2), (w, .3, h)))
    B += [((s * w / 2, 0, h / 2), (.3, d, h)) for s in (-1, 1)]; obj(boxes(B, .02, "room"), m); obj(boxes([((-w / 2 + .5 + i, 0, h), (.22, d, .28)) for i in range(int(w))] + [((0, 0, h + .2), (w, d, .1))], .02, "ceil"), wood())
    obj(boxes([((x * .8, y * .8, -.05), (.78, .78, .1)) for x in range(int(-w / 1.6), int(w / 1.6) + 1) for y in range(int(-d / 1.6), int(d / 1.6) + 1)], .015, "floor"), floor or mat("tiles", (.55, .40, .26), (.38, .26, .17), .7, 0, 1, .3, rand=.25))


def table(w=2.4, d=1.2, h=.8, loc=(0, 0, 0)):
    return obj(boxes([((0, 0, h - .05), (w, d, .1))] + [((x * (w / 2 - .1), y * (d / 2 - .1), h / 2 - .05), (.11, .11, h)) for x in (-1, 1) for y in (-1, 1)], .02, "table"), wood(), loc)


def sunball(loc, r=4, c=(1, .72, .36), p=9): return obj(ball(1, 28, "sunball"), glow("sunball", c, p), loc, scale=r)


def sea(y0, y1, x=(-200, 200), n=(150, 110), amp=.5, z=0.0, m=None, seed=2):
    """بحر بموج يتحرك. يعيد up(t)."""
    X, Y = np.meshgrid(np.linspace(*x, n[0]), np.linspace(y0, y1, n[1]), indexing="ij"); idx = np.arange(n[0] * n[1]).reshape(n); f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); me = mesh_from(np.stack([X, Y, X * 0 + z], -1).reshape(-1, 3), f, "sea", True); obj(me, m or water()); rs = np.random.RandomState(seed); W = [(rs.uniform(.05, .5), rs.uniform(-.6, .6), rs.uniform(.6, 2), rs.uniform(0, 6)) for _ in range(9)]
    def up(t):
        Z = sum(amp / (1 + 3 * a) * np.sin(Y * a * 1.6 + X * a * b + t * c + p) for a, b, c, p in W) * .5; me.vertices.foreach_set("co", np.stack([X, Y, Z + z], -1).ravel()); me.update()
    return up


def boat(loc, k=1.0, sail=(.90, .84, .70), i=0, facing=0.0):
    """مركب نيلي بشراع مثلث، مقدمه +x."""
    def hull():
        v, f = [], []; N = 15
        for a in range(N):
            s = a / (N - 1) * 2 - 1; w = 1.0 * (1 - abs(s) ** 2.4) + .03; z = .55 + .75 * abs(s) ** 3; v += [(s * 3.6, -w, z), (s * 3.5, -w * .6, .10 + .6 * abs(s) ** 3), (s * 3.4, 0, -.10 + .7 * abs(s) ** 3), (s * 3.5, w * .6, .10 + .6 * abs(s) ** 3), (s * 3.6, w, z), (s * 3.3, w * .86, z - .05), (s * 3.3, 0, .30 + .6 * abs(s) ** 3), (s * 3.3, -w * .86, z - .05)]
        for a in range(N - 1): f += [(a * 8 + j, a * 8 + (j + 1) % 8, (a + 1) * 8 + (j + 1) % 8, (a + 1) * 8 + j) for j in range(8)]
        return mesh_from(v, f, "hull", True)
    g = empty("boat", None, loc); g.scale = (k,) * 3; g.rotation_euler = (0, 0, facing); obj(K._M("hull", hull), wood(), parent=g); obj(K._M("mast", lambda: tube([(0, 0, .2), (.1, 0, 4.2)], [.09, .06], 8, "mast")), wood(), (.5, 0, 0), parent=g); obj(K._M("yard", lambda: tube([(2.6, 0, 1.3), (.55, 0, 4.1), (-1.6, 0, 7.4)], [.04, .07, .03], 8, "yard")), wood(), parent=g)
    def sl():
        A, B, D = Vector((2.5, 0, 1.4)), Vector((-1.5, 0, 7.2)), Vector((-2.9, .5, 1.3)); n = 9; v, f = [], []
        for a in range(n + 1):
            for b in range(n + 1):
                p = A.lerp(B, a / n).lerp(D, b / n); v.append(p + Vector((0, .75 * math.sin(math.pi * b / n) * math.sin(math.pi * (a / n * .9 + .08)), 0)))
        return mesh_from(v, [(a * (n + 1) + b, a * (n + 1) + b + 1, (a + 1) * (n + 1) + b + 1, (a + 1) * (n + 1) + b) for a in range(n) for b in range(n)], "sail", True)
    obj(K._M("sail", sl), cloth(sail, "sail"), parent=g); return g


def gorge(gap=7, seed=3, Y=(-90, 150), H=46, top=True, m=None, valley=0):
    """ممر ضيق بين جبلين على محور y. valley>0: يتسع وادياً مستديراً نصف قطره valley حول y=-valley."""
    def f(x, y):
        n = fbm(x, y, seed, 5, .04, True); e = gap / 2 + 3 * (fbm(x, y, seed + 4, 3, .07) - .5); q = np.abs(x)
        if valley: q = np.where(y < -4, np.minimum(q, np.maximum(0, np.hypot(x, y + valley + 2) - valley + gap / 2 + 1)), q)
        k = np.clip((q - e) / 12, 0, 1); return (k ** .45) * (H + 30 * (n - .5)) + (fbm(x, y, seed + 9, 4, .12) - .5) * (5 * k + .5)
    terrain(f, (-95, 95), Y, (190, 220), m or mat("rockb", (.40, .32, .26), (.22, .17, .14), .95, 0, .14, .9)); return f


def at(f, x, y): return float(np.asarray(f(np.array([float(x)]), np.array([float(y)])))[0])


def lcli():
    C.cli(LHERE)
