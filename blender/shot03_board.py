import bpy
from common import *
def build():
 s,cam,look,grey,glass,green=setup('shot03',1,240,50)
 boardmat=mat('BOARD',(.035,.045,.06),rough=.5); cube('Board',(0,0,0),(6,4,.12),boardmat); cube('Chip',(0,0,.135),(1.2,1.2,.15),grey)
 em=mat('TRAIL',(.7,.75,.82),emission=2)
 for i,(nm,end,st) in enumerate([('Trail_3D',(-3,1.4),20),('Trail_Video',(3,1.4),35),('Trail_Audio',(3,-1.4),50),('Trail_Controller',(-3,-1.4),65)]):
  o=curve_obj(nm,[(0,0,.08),(0,end[1],.08),(end[0],end[1],.08)],.03,em); o.data.bevel_factor_end=0; o.data.keyframe_insert('bevel_factor_end',frame=st); o.data.bevel_factor_end=1; o.data.keyframe_insert('bevel_factor_end',frame=st+90)
 for nm,x in [('Node_Software',-4),('Node_PCMakers',0),('Node_Buyers',4)]:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.5,location=(x,5,.5)); bpy.context.object.name=nm; bpy.context.object.data.materials.append(grey)
 key(look,1,(0,0,.1)); key(look,120,(0,0,.1)); key(look,240,(0,3,.2))
 key(cam,1,(0,-3,3.2)); key(cam,120,(0,-2.4,2.6)); key(cam,240,(0,-12,9)); return s
