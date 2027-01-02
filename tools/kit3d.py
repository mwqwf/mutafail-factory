# -*- coding: utf-8 -*-
"""عدّة المشاهد ثلاثية الأبعاد للريلز: مجسمات تُبنى بالشيفرة وتُصيَّر بـBlender (Cycles على المعالج)، مجاناً وبلا أصول خارجية.

    pip install bpy        # نحو 370 م.ب، ويلزمه بايثون 3.13
يستعملها scenes.py في مجلد الحلقة: كل لقطة دالة تبني مشهدها وتعيد update(t, u) تُستدعى قبل كل إطار (t بالثواني، u من 0 إلى 1).
الأسلوب مجسّم مصغّر، فلا وجه لإنسان: الناس قطع بثياب واسعة وعمائم من الخلف. ولا نبي ولا صحابي يُجسَّد بحال.
"""
from __future__ import annotations

import math
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

TAU = math.tau
lerp = lambda a, b, u: a + (b - a) * u  # noqa: E731
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))  # noqa: E731


def smooth(u, a=0.0, b=1.0):
    """تدرّج ناعم من 0 إلى 1 بين a وb."""
    x = clamp((u - a) / (b - a)) if b != a else float(u >= b)
    return x * x * (3 - 2 * x)


def pop(u, a=0.0, b=1.0):
    """وصول بارتداد خفيف: للقطع التي تتركب."""
    x = clamp((u - a) / (b - a))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.0


def wob(t, k=0, f=1.0):
    """اهتزاز ناعم عشوائي المظهر بين -1 و1."""
    return (math.sin(t * f * 1.7 + k * 12.9) + math.sin(t * f * 2.9 + k * 4.1) + math.sin(t * f * 0.83 + k * 7.7)) / 3


# ───────── المشهد والمواد ─────────
def reset(w=540, h=960, samples=20, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r = s.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format = "PNG"
    r.image_settings.compression = 20
    r.use_persistent_data = True
    if threads:
        r.threads_mode, r.threads = "FIXED", threads
    c = s.cycles
    c.device, c.samples, c.use_denoising = "CPU", samples, True
    c.denoiser, c.denoising_input_passes = "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    c.denoising_quality, c.denoising_prefilter = 'FAST', 'FAST'
    c.use_adaptive_sampling, c.use_light_tree = False, False        # 4 إلى 6 عينات تكفي مع إزالة الضجيج
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.transmission_bounces = 2, 1, 1, 24, 0
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    s.view_settings.view_transform = "Khronos PBR Neutral"      # يحفظ لون النار، وAgX يبيّضه
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.clip_end = 2000
    _MATS.clear()
    fog((.5, .4, .35), 0)
    return s


_MATS: dict = {}


def fog(color, density):
    """ضباب مسافة رخيص داخل كل مادة: يبعد الخلفية ويمنح عمقاً بلا حجم مكلف."""
    g = bpy.data.node_groups.get("Fog")
    if not g:
        g = bpy.data.node_groups.new("Fog", "ShaderNodeTree")
        g.interface.new_socket("S", in_out="INPUT", socket_type="NodeSocketShader")
        g.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader")
        n, l = g.nodes, g.links
        i, o = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
        d, lp = n.new("ShaderNodeCameraData"), n.new("ShaderNodeLightPath")
        k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.name = "k"
        e = n.new("ShaderNodeMath"); e.operation = "EXPONENT"
        m = n.new("ShaderNodeMath"); m.operation = "SUBTRACT"; m.inputs[0].default_value = 1
        c = n.new("ShaderNodeMath"); c.operation = "MULTIPLY"
        em = n.new("ShaderNodeEmission"); em.name = "em"
        mx = n.new("ShaderNodeMixShader")
        l.new(d.outputs["View Distance"], k.inputs[0]); l.new(k.outputs[0], e.inputs[0]); l.new(e.outputs[0], m.inputs[1])
        l.new(m.outputs[0], c.inputs[0]); l.new(lp.outputs["Is Camera Ray"], c.inputs[1])
        l.new(c.outputs[0], mx.inputs[0]); l.new(i.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])
    g.nodes["k"].inputs[1].default_value = -density
    g.nodes["em"].inputs[0].default_value = (*color, 1)


def mat(name, color=(.5, .5, .5), color2=None, rough=.8, metal=0.0, scale=3.0, bump=.3, stretch=(1, 1, 1), emit=None, power=0.0, detail=6, rand=.15):
    """مادة إجرائية: لونان يخلطهما ضجيج، ونتوء، وتفاوت بين القطع. emit لون مضيء."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, p = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    p.name = "P"
    f = n.new("ShaderNodeGroup"); f.node_tree = bpy.data.node_groups["Fog"]
    l.new(p.outputs[0], f.inputs[0]); l.new(f.outputs[0], out.inputs[0])
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    tc, mp, nz = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
    mp.inputs["Scale"].default_value = stretch
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, min(3, detail)
    l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs["Vector"])
    c2 = color2 or tuple(x * .55 for x in color)
    rp = n.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .32, .68
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*c2, 1), (*color, 1)
    l.new(nz.outputs["Fac"], rp.inputs[0])
    geo, hsv = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeHueSaturation")
    mr = n.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - rand, 1 + rand
    l.new(geo.outputs["Random Per Island"], mr.inputs["Value"]); l.new(mr.outputs[0], hsv.inputs["Value"])
    l.new(rp.outputs[0], hsv.inputs["Color"]); l.new(hsv.outputs[0], p.inputs["Base Color"])
    if bump:
        b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .05
        l.new(nz.outputs["Fac"], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
    if emit:
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*emit, 1), power
    _MATS[name] = m
    return m


def glow(name, color, power=5.0, alpha=1.0, by_object=False, soft=False):
    """مادة مضيئة خالصة. by_object: اللون وقوته من لون الكائن نفسه (أربعته: لون وشفافية). soft: تتلاشى عند الحواف."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, e, tr, mx = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
    e.name, mx.name = "E", "MX"
    e.inputs[0].default_value, e.inputs[1].default_value = (*color, 1), power
    mx.inputs[0].default_value = alpha
    l.new(tr.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    fac = None
    if by_object:
        oi = n.new("ShaderNodeObjectInfo")
        l.new(oi.outputs["Color"], e.inputs[0]); fac = oi.outputs["Alpha"]
    if soft:
        lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35
        inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
        pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
        mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = alpha
        l.new(lw.outputs["Facing"], inv.inputs[1]); l.new(inv.outputs[0], pw.inputs[0]); l.new(pw.outputs[0], mu.inputs[0])
        if fac:
            m2 = n.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
            l.new(mu.outputs[0], m2.inputs[0]); l.new(fac, m2.inputs[1]); fac = m2.outputs[0]
        else:
            fac = mu.outputs[0]
    if fac:
        l.new(fac, mx.inputs[0])
    _MATS[name] = m
    return m


def puff_mat(name="puff", color=(.5, .45, .4)):
    """دخان أو غبار مصمت ناعم الحواف، لونه وشفافيته من لون الكائن."""
    if name in _MATS:
        return _MATS[name]
    m = glow(name, color, 1.0, .9, by_object=True, soft=True)
    n, l = m.node_tree.nodes, m.node_tree.links
    d = n.new("ShaderNodeBsdfDiffuse")
    add = n.new("ShaderNodeMixShader"); add.inputs[0].default_value = .45      # نصفه يستقبل ضوء المشهد ونصفه مضيء بلونه
    l.new(next(x for x in n if x.type == "OBJECT_INFO").outputs["Color"], d.inputs[0])
    l.new(d.outputs[0], add.inputs[1]); l.new(n["E"].outputs[0], add.inputs[2]); l.new(add.outputs[0], n["MX"].inputs[2])
    n["E"].inputs[1].default_value = .5
    return m


def sky(top, horizon, ground=None, power=1.0, stars=0.0):
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    out, bg, tc, sep, rp = (n.new("ShaderNode" + x) for x in ("OutputWorld", "Background", "TexCoord", "SeparateXYZ", "ValToRGB"))
    l.new(tc.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs[2], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*horizon, 1)
    e[1].position, e[1].color = .55, (*top, 1)
    col = rp.outputs[0]
    if stars:
        v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 90
        lt = n.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .055
        mu = n.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "ADD"; mu.inputs[0].default_value = 1
        cb = n.new("ShaderNodeCombineColor"); ml = n.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = stars
        l.new(tc.outputs["Generated"], v.inputs["Vector"]); l.new(v.outputs["Distance"], lt.inputs[0]); l.new(lt.outputs[0], ml.inputs[0])
        for i in range(3):
            l.new(ml.outputs[0], cb.inputs[i])
        l.new(col, mu.inputs[6]); l.new(cb.outputs[0], mu.inputs[7]); col = mu.outputs[2]
    bg.inputs[1].default_value = power
    l.new(col, bg.inputs[0]); l.new(bg.outputs[0], out.inputs[0])
    return dict(ramp=rp.color_ramp, bg=bg)


# ───────── كائنات ─────────
def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(name="e", parent=None, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None), parent)
    o.location = loc
    return o


def obj(mesh, material, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, parent=None, name="o"):
    o = link(bpy.data.objects.new(name, mesh), parent)
    o.location, o.rotation_euler = loc, rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if material and not mesh.materials:
        mesh.materials.append(material)
    elif material and mesh.materials[0] != material:
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = material
    return o


def mesh_from(v, f, name="m", shade=False):
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f])
    m.update()
    if shade:
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    return m


_BV = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
_BF = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


def boxes(items, bevel=.03, name="boxes"):
    """شبكة واحدة من صناديق كثيرة: (المركز، الحجم، الدوران اختياري)."""
    v, f = [], []
    for i, it in enumerate(items):
        p = _BV * np.array(it[1])
        if len(it) > 2:
            p = p @ np.array(Euler(it[2]).to_matrix()).T
        v.append(p + np.array(it[0])); f.append(_BF + 8 * i)
    m = mesh_from(np.concatenate(v), np.concatenate(f), name)
    if bevel:
        import bmesh
        b = bmesh.new(); b.from_mesh(m)
        bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        b.to_mesh(m); b.free()
    return m


def lathe(profile, n=24, name="lathe", jitter=0.0, seed=0, cap=True, shade=True):
    """جسم دوّار من مقطع [(نصف القطر، الارتفاع)…]."""
    rnd = random.Random(seed)
    v, f = [], []
    for r, z in profile:
        for i in range(n):
            a = TAU * i / n
            q = r * (1 + jitter * rnd.uniform(-1, 1))
            v.append((q * math.cos(a), q * math.sin(a), z))
    for k in range(len(profile) - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if cap:
        f.append(tuple(range(n))[::-1]); f.append(tuple(range((len(profile) - 1) * n, len(profile) * n)))
    return mesh_from(v, f, name, shade)


def ball(r=1.0, seg=20, name="ball", squash=1.0):
    k = seg // 2
    return lathe([(max(1e-3, r * math.sin(math.pi * i / k)), -r * squash * math.cos(math.pi * i / k)) for i in range(k + 1)], seg, name)


def tube(points, r=.05, n=8, name="tube"):
    """أنبوب يمر بنقاط: حبل أو عارضة منحنية."""
    pts = [Vector(p) for p in points]
    v, f = [], []
    for k, p in enumerate(pts):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        q = d.to_track_quat("Z", "Y")
        rr = r[k] if isinstance(r, (list, tuple)) else r
        for i in range(n):
            v.append(p + q @ Vector((rr * math.cos(TAU * i / n), rr * math.sin(TAU * i / n), 0)))
    for k in range(len(pts) - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    f += [tuple(range(n))[::-1], tuple(range((len(pts) - 1) * n, len(pts) * n))]
    return mesh_from(v, f, name, True)


def torus(R=1.0, r=.1, N=32, n=10, name="torus"):
    v, f = [], []
    for i in range(N):
        a = TAU * i / N
        for j in range(n):
            b = TAU * j / n
            v.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            f.append((i * n + j, ((i + 1) % N) * n + j, ((i + 1) % N) * n + (j + 1) % n, i * n + (j + 1) % n))
    return mesh_from(v, f, name, True)


def ground(material, size=400, n=160, amp=.12, near=30, seed=1, height=None):
    """أرض بتموّج خفيف؛ أدقّ قرب المركز."""
    rs = np.random.RandomState(seed)
    ax = np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** 2.2 * size / 2
    X, Y = np.meshgrid(ax, ax, indexing="ij")
    Z = sum(amp / (k + 1) * np.sin(X * rs.uniform(.2, 1.1) * (k + 1) * .6 + rs.uniform(0, 6)) * np.cos(Y * rs.uniform(.2, 1.1) * (k + 1) * .6 + rs.uniform(0, 6)) for k in range(5))
    if height:
        Z = Z + np.vectorize(height)(X, Y)
    idx = np.arange(n * n).reshape(n, n)
    f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    return obj(mesh_from(np.stack([X, Y, Z], -1).reshape(-1, 3), f, "ground", True), material, name="ground")


def light(kind, loc, power, color=(1, 1, 1), size=1.0, rot=None, target=None, spot=None):
    d = bpy.data.lights.new("l", kind)
    d.energy, d.color = power, color
    if kind == "SUN":
        d.angle = size
    elif kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    if spot:
        d.spot_size, d.spot_blend = math.radians(spot), .6
    o = link(bpy.data.objects.new("l", d))
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    elif rot:
        o.rotation_euler = rot
    return o


def look(loc, target, lens=35, roll=0.0, focus=None, fstop=None, shake=0.0, t=0.0):
    c = bpy.context.scene.camera
    loc, target = Vector(loc), Vector(target)
    if shake:
        loc = loc + Vector((wob(t, 1, 9), wob(t, 2, 11), wob(t, 3, 10))) * shake
    q = (target - loc).to_track_quat("-Z", "Y")
    c.location = loc
    c.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, "Z")).to_euler()
    c.data.lens = lens
    c.data.dof.use_dof = bool(fstop)
    if fstop:
        c.data.dof.aperture_fstop = fstop
        c.data.dof.focus_distance = (Vector(focus if focus is not None else target) - loc).length


def screen(p, w=1080, h=1920):
    """موضع نقطة على الشاشة ببكسلات الفيديو."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene
    bpy.context.view_layer.update()
    c = world_to_camera_view(s, s.camera, Vector(p))
    return round(c.x * w, 1), round((1 - c.y) * h, 1)


# ───────── جسيمات محسوبة: نار ودخان وغبار وشرر ─────────
def _flame_mesh():
    return lathe([(.02, 0), (.32, .18), (.42, .42), (.34, .75), (.18, 1.15), (.06, 1.5), (.004, 1.75)], 9, "flame")


class Swarm:
    """جسيمات تُحسب من الزمن وحده، فكل إطار مستقل. spawn(rnd) يعيد موضع الميلاد."""

    def __init__(self, n, kind, spawn, life=1.2, size=1.0, rise=3.0, spread=.4, seed=0, color=None, gravity=0.0, vel=None, start=0.0, once=False, wind=(0, 0, 0)):
        self.kind, self.start, self.once, self.wind, self.gravity, self.rise = kind, start, once, Vector(wind), gravity, rise
        me = {"flame": _flame_mesh, "smoke": lambda: ball(1, 14, "puff"), "spark": lambda: ball(1, 6, "spark"), "chunk": lambda: boxes([((0, 0, 0), (1, .8, .7))], .08, "chunk"),
              "drop": lambda: ball(1, 8, "drop", 1.6)}[kind]()
        ma = {"flame": lambda: glow("flame", (1, .4, .05), 1.5, 1, True, True), "smoke": puff_mat, "spark": lambda: glow("spark", (1, .45, .10), 4),
              "chunk": lambda: mat("stone"), "drop": lambda: mat("water", (.55, .75, .9), (.3, .5, .7), .05, 0, bump=0, emit=(.4, .6, .8), power=.25)}[kind]()
        if isinstance(color, bpy.types.Material):
            ma, color = color, None
        self.color = color or {"flame": None, "smoke": (.10, .09, .09)}.get(kind)
        self.p = []
        for i in range(n):
            r = random.Random(seed * 9973 + i)
            o = obj(me, ma, name=kind)
            v = Vector(vel(r)) if vel else Vector((r.uniform(-1, 1) * spread, r.uniform(-1, 1) * spread, r.uniform(.7, 1.3) * rise))
            self.p.append((o, spawn(r), v, life * r.uniform(.6, 1.3), r.random(), size * r.uniform(.6, 1.35), r))

    def update(self, t, power=1.0, at=(0, 0, 0)):
        at = Vector(at)
        for o, src, v, life, ph, size, _ in self.p:
            a = (t - self.start) / life - (ph * .25 if self.once else -ph - 5)
            if a < 0 or power <= 0.01 or (self.once and a > 1):
                o.scale = (0, 0, 0); o.hide_render = True; continue
            o.hide_render = False
            cyc, a = (0, a) if self.once else (int(a), a % 1.0)
            s = a * life
            jit = Vector((wob(cyc + ph * 9, 1), wob(cyc + ph * 9, 2), 0)) * .3
            o.location = Vector(src) + at + jit + v * s + self.wind * s * s * .5 + Vector((0, 0, -self.gravity * s * s / 2))
            if self.kind == "flame":
                k = min(1, a * 5) * (1 - a) ** .8 * size * power
                o.scale = (k * .8, k * .8, k * (1.2 + a))
                o.rotation_euler = (wob(t, ph * 40, 5) * .35, wob(t, ph * 70, 5) * .35, ph * 6)
                o.color = (1, lerp(.62, .10, a ** .7), lerp(.18, .01, a), lerp(.95, .55, a))
            elif self.kind == "smoke":
                k = size * (.35 + 1.5 * a) * power
                o.scale = (k, k, k * .9)
                o.color = (*self.color, min(1, a * 6) * (1 - a) ** 1.3)
            elif self.kind == "chunk":
                o.scale = (size,) * 3
                o.rotation_euler = (ph * 9 + s * 5, ph * 5 + s * 4, ph * 7)
                if o.location.z < size * .3:
                    o.location.z = size * .3
            else:
                k = size * ((1 - a) if self.kind == "spark" else 1)
                o.scale = (k,) * 3


def shaft(a, b, r0=.3, r1=1.2, color=(1, .8, .5), power=1.2, alpha=.10, name="shaft"):
    """عمود ضوء مرئي من a إلى b."""
    a, b = Vector(a), Vector(b)
    m = lathe([(r0, 0), (r1, (b - a).length)], 20, "shaft", cap=False)
    return obj(m, glow(name, color, power, alpha * .4, soft=True), a, (b - a).to_track_quat("Z", "Y").to_euler())


# ───────── بناء ─────────
def stone_wall(length, height, thick=1.6, bw=1.1, bh=.55, seed=0, merlons=True, gate=None, skip=(), parent=None, material=None, name="wall"):
    """سور على محور y وجهه نحو -x. gate=(مركز y، عرض، ارتفاع) فتحة بعقد. يعيد (الكائن، قائمة الأحجار)."""
    r = random.Random(seed)
    items = []
    rows = int(height / bh)
    for k in range(rows):
        y = -length / 2 + (bw / 2 if k % 2 else 0)
        while y < length / 2:
            w = bw * r.uniform(.8, 1.2)
            z = (k + .5) * bh
            lo, hi, parts = y, y + w, []
            if gate:                                        # الحجر يُقصّ عند الفتحة فلا يتعرّج العقد
                g, gw, gh = gate
                half = gw / 2 if z < gh - gw / 2 else math.sqrt(max(0, (gw / 2) ** 2 - (z - gh + gw / 2) ** 2))
                parts = [(lo, min(hi, g - half)), (max(lo, g + half), hi)] if half > .05 else [(lo, hi)]
            else:
                parts = [(lo, hi)]
            for p0, p1 in parts:
                if p1 - p0 > .12:
                    items.append(((r.uniform(-.05, .05), (p0 + p1) / 2, z), (thick, p1 - p0 - .035, bh - .035)))
            y += w
    top = rows * bh
    if gate:
        g, gw, gh = gate
        n = 15
        for i in range(n):
            a = math.pi * (i + .5) / n
            q = gw / 2 + .30
            items.append(((-.10, g + q * math.cos(a), gh - gw / 2 + q * math.sin(a)), (thick + .22, .62, math.pi * q / n - .03), (a, 0, 0)))
        for s in (-1, 1):
            for i in range(int((gh - gw / 2) / .62)):
                items.append(((-.10, g + s * (gw / 2 + .30), .31 + i * .62), (thick + .22, .62 + .16 * (i % 2), .59)))
    if merlons:
        y = -length / 2 + .5
        while y < length / 2:
            if any(p <= y <= q for p, q in skip):
                y += 1.75; continue
            items.append(((-thick * .32, y, top + .5), (thick * .36, 1.0, 1.0))); y += 1.75
        items.append(((0, 0, top - .02), (thick * 1.1, length, .16)))
    o = obj(boxes(items, .05, name), material or mat("stone", (.62, .50, .36), (.36, .28, .20), .95, 0, 2.2, .5), parent=parent, name=name)
    return o, items


def pebbles(area, n=140, seed=8, size=(.05, .28), avoid=None):
    r = random.Random(seed)
    it = []
    for _ in range(n):
        x, y, s = r.uniform(*area[0]), r.uniform(*area[1]), r.uniform(*size) * r.random() ** .6
        if not (avoid and avoid(x, y)):
            it.append(((x, y, s * .2), (s, s * r.uniform(.6, 1), s * .7), (r.random(), r.random(), r.random() * 6)))
    return obj(boxes(it, .03, "peb"), mat("peb", (.42, .32, .22), (.25, .18, .12), .95, 0, 3, .4, rand=.35))


def tower(loc, r=2.6, h=9, seed=0, parent=None):
    rr = random.Random(seed)
    items = []
    n = 16
    for k in range(int(h / .6)):
        for i in range(n):
            a = TAU * (i + .5 * (k % 2)) / n
            items.append(((r * math.cos(a), r * math.sin(a), (k + .5) * .6), (.7, TAU * r / n - .04, .565), (0, 0, a)))
    for i in range(10):
        a = TAU * i / 10
        items.append((((r + .15) * math.cos(a), (r + .15) * math.sin(a), h + .45), (.5, .9, 1.0), (0, 0, a)))
    o = obj(boxes(items, .05, "tower"), mat("stone", (.62, .50, .36), (.36, .28, .20), .95, 0, 2.2, .5), loc, parent=parent)
    obj(lathe([(r * 1.02, h - .2), (r * 1.02, h)], 24, "cap"), mat("stone"), loc, parent=parent)
    return o


def man(loc, facing=0.0, robe=(.55, .45, .32), wrap=(.8, .74, .62), h=1.75, lean=0.0, parent=None, seed=0):
    """إنسان مصغّر بثوب واسع وعمامة، بلا وجه ولا ملامح."""
    g = empty("man", parent, loc)
    g.rotation_euler = (0, lean, facing)
    k = h / 1.75
    rm = mat("robe%.2f%.2f" % robe[:2], robe, tuple(x * .6 for x in robe), .95, 0, 6, .2)
    obj(_M("robe", lambda: lathe([(.33, 0), (.31, .25), (.25, .8), (.235, 1.1), (.26, 1.28), (.235, 1.38), (.12, 1.46), (.07, 1.5)], 22, "robe", .035, 3)), rm, (0, 0, 0), (0, 0, seed), k, g)
    cm = mat("cloak%.2f%.2f" % robe[:2], tuple(x * .72 for x in robe), tuple(x * .4 for x in robe), .95, 0, 6, .2)
    obj(_M("cloak", lambda: lathe([(.37, .22), (.33, .6), (.30, 1.0), (.315, 1.26), (.27, 1.39), (.13, 1.48)], 22, "cloak", .045, 5, cap=False)), cm, (-.045, 0, 0), (0, 0, seed + 1), k, g)
    for s in (-1, 1):                                        # كمّان واسعان
        obj(_M("arm%d" % s, lambda: tube([(0, s * .25, 1.33), (.06, s * .34, 1.12), (.20, s * .31, .96), (.36, s * .20, 1.0)], [.085, .09, .10, .085], 10, "arm%d" % s)), rm, (0, 0, 0), (0, 0, 0), k, g)
    wm = mat("wrap%.2f%.2f" % wrap[:2], wrap, tuple(x * .7 for x in wrap), .9, 0, 9, .2)
    obj(_M("neck", lambda: lathe([(.075, 1.42), (.08, 1.55), (.105, 1.62)], 12, "neck")), mat("skin", (.42, .25, .15), (.34, .19, .11), .7, 0, 3, 0), (0, 0, 0), (0, 0, 0), k, g)
    obj(_M("head", lambda: ball(.135, 16, "head", 1.05)), wm, (0, 0, 1.70 * k), (0, 0, 0), k, g)
    for i in range(3):                                       # لفّات العمامة
        obj(_M("turban", lambda: torus(.125, .055, 20, 8, "turban")), wm, (0, 0, (1.66 + .055 * i) * k), (.22 * (i - 1), .16 * (1 - i), seed + i), k * (1.04 - .07 * i), g)
    return g


def _M(name, make):
    return bpy.data.meshes.get(name) or make()


def chain(n, r=.12, parent=None, material=None):
    """سلسلة من n حلقة تُوضع بـset_chain على أي منحنى."""
    ma = material or mat("iron", (.20, .19, .19), (.09, .08, .08), .45, .85, 5, .5)
    me = lathe([(0, 0)], 3) if False else torus(1, .27, 14, 7, "ring")
    return [obj(me, ma, scale=(r * 1.5, r, r), parent=parent, name="link") for _ in range(n)]


def set_chain(links, a, b, sag=0.0, upto=1.0):
    a, b = Vector(a), Vector(b)
    n = len(links)
    pt = lambda u: a.lerp(b, u) + Vector((0, 0, -4 * sag * u * (1 - u)))  # noqa: E731
    for i, o in enumerate(links):
        u = (i + .5) / n
        o.hide_render = u > upto
        d = pt(min(1, u + .01)) - pt(max(0, u - .01))
        o.location = pt(u)
        o.rotation_euler = (d.to_track_quat("X", "Z").to_matrix() @ Matrix.Rotation(math.pi / 2 * (i % 2), 3, "X")).to_euler()


# ───────── التصيير ─────────
def render(update, seconds, out, fps=25, frames=None):
    """يستدعي update(t, u) قبل كل إطار. frames: أرقام بعينها للمعاينة."""
    s = bpy.context.scene
    n = round(seconds * fps)
    import os
    for i in (frames if frames is not None else range(n)):
        path = f"{out}/{i:04d}.png"
        if os.path.exists(path):                             # يُستأنف من حيث وقف، والإطار المبتور يُعاد
            try:
                from PIL import Image
                Image.open(path).load(); continue
            except OSError:
                pass
        update(i / fps, i / max(1, n - 1))
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)
    return n
