import bpy,math
from common import *
def build():
 s,cam,look,grey,glass,green=setup('shot02',1,300,50)
 for side,name in [(-2.2,'Vase_Curved'),(2.2,'Vase_Tri')]:
  cu=bpy.data.curves.new(name+'_Profile','CURVE'); cu.dimensions='3D'; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(5)
  for i,b in enumerate(sp.bezier_points):
   z=i*.48; r=.12+.48*math.sin(math.pi*i/5)**1.3; b.co=(r,0,z); b.handle_left_type='AUTO'; b.handle_right_type='AUTO'
  ob=bpy.data.objects.new(name+'_Profile',cu); bpy.context.collection.objects.link(ob); ob.location.x=side
  screw=ob.modifiers.new('Screw','SCREW'); screw.axis='Z'; screw.steps=64; screw.render_steps=64
  if name=='Vase_Tri':
   tr=ob.modifiers.new('Triangulate','TRIANGULATE'); wf=ob.modifiers.new('Wireframe','WIREFRAME'); wf.thickness=.01
   for f,v in [(1,6),(60,10),(120,18),(180,32),(240,64)]: screw.steps=v; screw.keyframe_insert('steps',frame=f)
  ob.data.materials.append(grey)
  for j in range(8):
   pts=[] 
   for k in range(40):
    z=2.4*k/39; r=.12+.48*math.sin(math.pi*k/39)**1.3; a=2*math.pi*j/8; pts.append((side+r*math.cos(a),r*math.sin(a),z))
   curve_obj(name+'_Meridian_'+str(j+1),pts,.008,grey)
 bpy.ops.object.empty_add(location=(0,0,1.2)); orbit=bpy.context.object; orbit.name='Orbit'
 cam.parent=orbit; cam.location=(0,-9,2.5); key(orbit,1,rot=(0,0,math.radians(-20)),interp='LINEAR'); key(orbit,300,rot=(0,0,math.radians(20)),interp='LINEAR'); return s
