import bpy, math, random, os
from mathutils import Vector
DARK=(0.0056,0.0060,0.009,1); GREY=(0.22,0.24,0.28,1); GREEN=(0.118,0.49,0,1)
def mat(name,color,metal=0,rough=.4,emission=0,alpha=1):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color[:3],alpha); m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF'); n.inputs['Base Color'].default_value=(*color[:3],alpha); n.inputs['Metallic'].default_value=metal; n.inputs['Roughness'].default_value=rough
 if emission:
  n.inputs['Emission Color'].default_value=(*color[:3],1); n.inputs['Emission Strength'].default_value=emission
 if alpha<1:
  n.inputs['Alpha'].default_value=alpha
  try:m.surface_render_method='DITHERED'
  except:pass
 return m
def aim(obj,pt): obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def setup(name,start,end,lens=50):
 bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene; s.frame_start=start; s.frame_end=end; s.render.engine='BLENDER_EEVEE_NEXT'; s.eevee.taa_render_samples=64
 s.render.resolution_x=1920; s.render.resolution_y=1080; s.render.resolution_percentage=100; s.render.fps=30
 s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.film_transparent=False
 s.render.use_motion_blur=True; s.render.motion_blur_shutter=0.5
 s.view_settings.view_transform='AgX'
 s.unit_settings.system='METRIC'; s.unit_settings.scale_length=1
 w=bpy.data.worlds.new('World') if not bpy.data.worlds else bpy.data.worlds[0]; s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=DARK; w.node_tree.nodes['Background'].inputs[1].default_value=1
 floor_mat=mat('FLOOR',DARK,rough=.35); cube('Floor',(0,0,-.06),(60,60,.1),floor_mat)
 grey=mat('GREY',(.22,.24,.28),.3,.4); glass=mat('GLASS',(.22,.24,.28),.3,.2,alpha=.25); green=mat('GREEN_WORK',(.118,.49,0),emission=4)
 for nm,loc,power,size,col in [('Key',(5,-8,9),800,6,(1,1,1)),('Rim',(-7,6,5),400,4,(.55,.66,1))]:
  bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.name=nm; o.data.energy=power; o.data.shape='DISK'; o.data.size=size; o.data.color=col; aim(o,(0,0,0))
 bpy.ops.object.empty_add(location=(0,0,1.5)); look=bpy.context.object; look.name='Look'
 bpy.ops.object.camera_add(location=(0,-20,4.5)); cam=bpy.context.object; cam.name='Cam'; cam.data.lens=lens; cam.data.sensor_width=36; cam.data.dof.use_dof=True; cam.data.dof.focus_object=look; cam.data.dof.aperture_fstop=2.8; aim(cam,look.location); s.camera=cam
 s.use_nodes=True; nt=s.node_tree; nt.nodes.clear(); rl=nt.nodes.new('CompositorNodeRLayers'); gl=nt.nodes.new('CompositorNodeGlare'); gl.glare_type='FOG_GLOW'; gl.threshold=1; gl.size=6; comp=nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'],gl.inputs['Image']); nt.links.new(gl.outputs['Image'],comp.inputs['Image'])
 return s,cam,look,grey,glass,green
def cube(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if material:o.data.materials.append(material)
 return o
def key(obj,frame,loc=None,rot=None,scale=None,interp='BEZIER'):
 if loc is not None: obj.location=loc; obj.keyframe_insert('location',frame=frame)
 if rot is not None: obj.rotation_euler=rot; obj.keyframe_insert('rotation_euler',frame=frame)
 if scale is not None: obj.scale=scale; obj.keyframe_insert('scale',frame=frame)
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for kp in fc.keyframe_points: kp.interpolation=interp
def camera_track(cam,look): cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
def curve_obj(name,pts,bevel,material):
 c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=bevel; c.bevel_resolution=3; sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts): p.co=(*co,1)
 o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(material); return o
