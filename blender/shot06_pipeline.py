import bpy,math
from common import *
def build():
 s,cam,look,grey,glass,green=setup('shot06',1,540,35)
 cube('Lane_CPU',(0,1.5,0),(22,2.6,.1),grey); cube('Lane_GPU',(0,-1.5,0),(22,2.6,.1),grey)
 for nm,x,y in [('Station_Transform',-6,1.5),('Station_Lighting',-2,1.5),('Station_Assembly',2,-1.5),('Station_Pixels',6,-1.5)]: cube(nm,(x,y,.7),(1.6,1.6,1.2),grey)
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.5,location=(-9,1.5,.6)); pts=bpy.context.object; pts.name='Pts'; pts.data.materials.append(green); wf=pts.modifiers.new('Wireframe','WIREFRAME'); wf.thickness=.015
 key(pts,20,(-9,1.5,.6)); key(pts,100,(-6,1.5,.6)); key(pts,150,(-2,1.5,.6)); key(pts,190,(2,-1.5,.6)); key(pts,230,(6,-1.5,.6))
 for i in range(3):
  o=cube(f'Idle_{i+1}',(-8+i,1.5,.3),(.3,)*3,grey); o.hide_render=True; o.keyframe_insert('hide_render',frame=329); o.hide_render=False; o.keyframe_insert('hide_render',frame=330)
 for i in range(24*14):
  x=5.2+(i%24)*.07; y=-2+(i//24)*.07; o=cube(f'PixelGrid_{i+1:03d}',(x,y,.2),(.06,)*3,green); o.hide_render=True; o.keyframe_insert('hide_render',frame=229); o.hide_render=False; o.keyframe_insert('hide_render',frame=230)
 key(look,1,(0,0,.5)); key(cam,1,(0,-18,7)); key(cam,240,(0,-16,6.5)); key(cam,450,(0,-16,6.5)); key(cam,540,(0,-22,9)); return s
