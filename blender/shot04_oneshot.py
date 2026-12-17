import bpy,random,math
from common import *
def build():
 s,cam,look,grey,glass,green=setup('shot04',1,360,35)
 for layer,z in enumerate([1.6,1.2,.8,.4,0],1):
  random.seed(layer); empty=bpy.data.objects.new(f'Layer_{layer}',None); bpy.context.collection.objects.link(empty); empty.location.z=z
  for j in range(150):
   o=cube(f'Layer_{layer}_Rect_{j+1:03d}',(random.uniform(-2,2),random.uniform(-2,2),z),(.05,random.uniform(.3,1.2),.012),green); o.parent=empty
  for f,a in [(1,1),(104,0)]: empty.color=(1,1,1,a); empty.keyframe_insert('color',frame=f)
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=3,depth=.08,location=(0,0,-6)); w=bpy.context.object; w.name='Wafer'; w.data.materials.append(grey)
 for i in range(60):
  x=-2.4+(i%10)*.53; y=-1.3+(i//10)*.53
  if x*x+y*y<2.8**2: cube(f'Die_{i+1:03d}',(x,y,-5.945),(.5,.5,.03),grey)
 beam=mat('BEAM',(.118,.49,0),emission=8); b=cube('Beam',(-3.2,0,-5.9),(.1,6,.02),beam); key(b,240,(-3.2,0,-5.9),interp='LINEAR'); key(b,300,(3.2,0,-5.9),interp='LINEAR')
 key(cam,1,(0,0,9)); key(cam,150,(0,0,-4),interp='LINEAR'); key(cam,210,(0,0,-4)); key(cam,330,(7,-9,-2.5)); key(cam,360,(7,-8.5,-2.5)); return s
