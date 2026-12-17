"""Shared setup + helpers for the Jensen Huang documentary shots (Blender 4.2 LTS).

Every shot script builds its scene from an EMPTY file with:
    common.reset_scene(); common.setup_scene(frame_end) ...
Everything is deterministic (fixed seeds) and needs no add-ons, assets or network.
"""
import math
import os
import random  # noqa: F401  (re-exported for shot scripts)

import bmesh
import bpy
from mathutils import Vector

FPS = 30
RES_X, RES_Y = 1920, 1080

# palette (sRGB hex) -------------------------------------------------------
BG_HEX = "0B0D10"
GREY_HEX = "8A8F98"
GREEN_HEX = "76B900"
RIM_HEX = "BFD4FF"
SOFT_WHITE_HEX = "E6E9EE"
SEAM_HEX = "C8CCD2"
BOARD_HEX = "2A2E35"


# ---------------------------------------------------------------- colour --
def _s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(h, a=1.0):
    """sRGB hex string -> scene-linear RGBA tuple (what node sockets expect)."""
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_s2l(r), _s2l(g), _s2l(b), a)


# ----------------------------------------------------------------- scene --
def reset_scene():
    """Start from a truly empty file."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def _set_motion_blur(sc):
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5


def apply_engine(sc, engine="BLENDER_EEVEE_NEXT", samples=64):
    """Switch engine + sample count. Compositor glow is engine independent."""
    if engine.upper().startswith("CYCLES"):
        sc.render.engine = "CYCLES"
        cy = sc.cycles
        cy.device = "CPU"
        cy.samples = samples
        cy.use_adaptive_sampling = True
        cy.use_denoising = True
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.max_bounces = 4
        cy.diffuse_bounces = 2
        cy.glossy_bounces = 3
        cy.transmission_bounces = 2
        cy.transparent_max_bounces = 8
        cy.caustics_reflective = False
        cy.caustics_refractive = False
    else:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
        sc.eevee.taa_render_samples = samples
        sc.eevee.taa_samples = min(samples, 16)
    _set_motion_blur(sc)


def setup_scene(frame_end, engine="BLENDER_EEVEE_NEXT", samples=64):
    """COMMON SETUP: units, fps, resolution, engine, AgX, glare, world, floor, lights."""
    sc = bpy.context.scene
    sc.frame_start = 1
    sc.frame_end = int(frame_end)
    sc.frame_current = 1
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = RES_X, RES_Y, 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.film_transparent = False
    apply_engine(sc, engine, samples)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    _setup_compositor(sc)
    _setup_world(sc)
    return sc


def _setup_compositor(sc):
    """Emissive glow: Glare (Fog Glow, threshold 1.0, size 6)."""
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    rl.location = (-300, 0)
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.threshold = 1.0
    gl.size = 6
    gl.quality = "HIGH"
    gl.mix = 0.0
    gl.location = (0, 0)
    comp = nt.nodes.new("CompositorNodeComposite")
    comp.location = (300, 0)
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], comp.inputs["Image"])


def _setup_world(sc):
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = hex_rgba(BG_HEX)
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w


# -------------------------------------------------------------- materials --
def _fix_shadow(mat):
    if hasattr(mat, "use_transparent_shadow"):
        mat.use_transparent_shadow = True


def mat_principled(name, hexcol, metallic=0.0, roughness=0.5, alpha=1.0,
                   emit_hex=None, emit_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_rgba(hexcol)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = hex_rgba(emit_hex or "000000")
    b.inputs["Emission Strength"].default_value = emit_strength
    m.diffuse_color = hex_rgba(hexcol)
    m.surface_render_method = "DITHERED"       # 4.2: replaces blend_method
    _fix_shadow(m)
    return m


def mat_grey(name="GREY"):
    return mat_principled(name, GREY_HEX, 0.3, 0.4)


def mat_glass(name="GLASS"):
    return mat_principled(name, GREY_HEX, 0.3, 0.2, alpha=0.25)


def mat_emission(name, hexcol, strength, fade=False):
    """Pure Emission shader. fade=True adds a Transparent mix whose Fac is the
    animatable alpha (1 = fully visible)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "Emit"
    em.inputs["Color"].default_value = hex_rgba(hexcol)
    em.inputs["Strength"].default_value = strength
    if fade:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.name = "Fade"
        mix.inputs["Fac"].default_value = 1.0
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m.diffuse_color = hex_rgba(hexcol)
    m.surface_render_method = "DITHERED"
    _fix_shadow(m)
    return m


def mat_green_work(name="GREEN_WORK"):
    return mat_emission(name, GREEN_HEX, 4.0)


def emission_strength(mat):
    """Socket to key for emission strength (works for Principled or Emission mats)."""
    nt = mat.node_tree
    if "Emit" in nt.nodes:
        return nt.nodes["Emit"].inputs["Strength"]
    return nt.nodes["Principled BSDF"].inputs["Emission Strength"]


def alpha_socket(mat):
    nt = mat.node_tree
    if "Fade" in nt.nodes:
        return nt.nodes["Fade"].inputs["Fac"]
    return nt.nodes["Principled BSDF"].inputs["Alpha"]


# --------------------------------------------------------------- keyframes --
def key(owner, prop, frame, value, interp="BEZIER", easing=None):
    """Set + keyframe `owner.prop` at `frame` with EXPLICIT interpolation.
    interpolation applies to the segment leaving this key."""
    setattr(owner, prop, value)
    owner.keyframe_insert(data_path=prop, frame=frame)
    path = owner.path_from_id(prop)
    ad = owner.id_data.animation_data
    for fc in ad.action.fcurves:
        if fc.data_path != path:
            continue
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - frame) < 1e-3:
                kp.interpolation = interp
                if easing:
                    kp.easing = easing
        fc.update()


def bake(obj, prop, frames, values, interp="LINEAR"):
    """Write many keys at once. values: list of tuples (vector props) or floats."""
    ad = obj.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(obj.name + "_Action")
    act = ad.action
    vec = not isinstance(values[0], (int, float))
    n_idx = len(values[0]) if vec else 1
    n = len(frames)
    for i in range(n_idx):
        fc = act.fcurves.find(prop, index=i if vec else 0)
        if fc is None:
            fc = act.fcurves.new(prop, index=i if vec else 0)
        else:
            fc.keyframe_points.clear()
        fc.keyframe_points.add(n)
        co = []
        for f, v in zip(frames, values):
            co += [float(f), float(v[i] if vec else v)]
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = interp
        fc.update()


def smoothstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def lerp3(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


# ---------------------------------------------------------------- objects --
def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def box_mesh(name, size, origin="CENTER"):
    sx, sy, sz = size
    hx, hy = sx / 2.0, sy / 2.0
    z0, z1 = (-sz / 2.0, sz / 2.0) if origin == "CENTER" else (0.0, sz)
    v = [(-hx, -hy, z0), (hx, -hy, z0), (hx, hy, z0), (-hx, hy, z0),
         (-hx, -hy, z1), (hx, -hy, z1), (hx, hy, z1), (-hx, hy, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    return me


def make_obj(name, mesh, loc=(0, 0, 0), mat=None, rot=None, scale=None):
    ob = bpy.data.objects.new(name, mesh)
    ob.location = loc
    if rot is not None:
        ob.rotation_euler = rot
    if scale is not None:
        ob.scale = scale
    if mat is not None:
        if isinstance(mat, (list, tuple)):
            for m in mat:
                ob.data.materials.append(m)
        else:
            ob.data.materials.append(mat)
    return link(ob)


def make_box(name, size, loc, mat=None, origin="CENTER", rot=None, scale=None):
    return make_obj(name, box_mesh(name + "_mesh", size, origin), loc, mat, rot, scale)


def make_plane(name, size, loc, mat=None):
    sx, sy = size
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata([(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)],
                   [], [(0, 1, 2, 3)])
    me.update()
    return make_obj(name, me, loc, mat)


def _bm_mesh(name, bm, smooth):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.update()
    return me


def sphere_mesh(name, radius, segs=48, rings=24, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    return _bm_mesh(name, bm, smooth)


def icosphere_mesh(name, radius, subdiv=1, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    return _bm_mesh(name, bm, smooth)


def cylinder_mesh(name, radius, depth, segs=96):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=radius, radius2=radius, depth=depth)
    return _bm_mesh(name, bm, True)


def poly_curve(name, pts, bevel, mat, res=3):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y, z) in zip(sp.points, pts):
        p.co = (x, y, z, 1.0)
    cu.bevel_depth = bevel
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))


def add_empty(name, loc, kind="PLAIN_AXES", size=0.5):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_type = kind
    ob.empty_display_size = size
    ob.location = loc
    return link(ob)


# ---------------------------------------------------- floor, lights, camera --
def add_floor(z=0.0):
    mat = mat_principled("FLOOR", BG_HEX, 0.0, 0.35)
    return make_plane("Floor", (60, 60), (0, 0, z), mat)


def _aim(obj, target):
    d = Vector(target) - Vector(obj.location)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_area(name, loc, size, watts, hexcol):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "SQUARE"
    ld.size = size
    ld.energy = watts
    ld.color = hex_rgba(hexcol)[:3]
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    link(ob)
    _aim(ob, (0, 0, 0))
    return ob


def add_lights():
    key_l = add_area("Key", (5, -8, 9), 6.0, 800, "FFFFFF")
    rim_l = add_area("Rim", (-7, 6, 5), 4.0, 400, RIM_HEX)
    return key_l, rim_l


def add_camera(lens, loc, look_loc, parent=None, track=True):
    """Camera 'Cam' + Empty 'Look' (DOF focus + track target)."""
    look = add_empty("Look", look_loc)
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.sensor_fit = "HORIZONTAL"
    cd.clip_start = 0.1
    cd.clip_end = 300.0
    cd.dof.use_dof = True
    cd.dof.focus_object = look
    cd.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Cam", cd)
    link(cam)
    if parent is not None:
        cam.parent = parent
    cam.location = loc
    if track:
        c = cam.constraints.new("TRACK_TO")
        c.target = look
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, look


def base_scene(frame_end, floor_z=0.0, engine="BLENDER_EEVEE_NEXT", samples=64):
    reset_scene()
    sc = setup_scene(frame_end, engine, samples)
    add_floor(floor_z)
    add_lights()
    return sc
