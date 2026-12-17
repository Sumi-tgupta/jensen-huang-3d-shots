import bpy,random,math
from common import *
def build():
 s,cam,look,grey,glass,green=setup('shot01',1,420,50)
 cpu=cube('CPU',(-3,0,1.5),(2.4,2.4,2.4),glass); gpu=cube('GPU',(3,0,.3),(2,2,.6),glass)
 glowmat=mat('GPU_GLOW',(.118,.49,0),emission=.2); glow=cube('GPU_InnerGlow',(3,-.01,.3),(1.65,.01,.45),glowmat)
 n=glowmat.node_tree.nodes.get('Principled BSDF'); n.inputs['Emission Strength'].default_value=.2; n.inputs['Emission Strength'].keyframe_insert('default_value',frame=1); n.inputs['Emission Strength'].default_value=3; n.inputs['Emission Strength'].keyframe_insert('default_value',frame=330)
 random.seed(7)
 for i in range(60):
  name=f'Work_{i+1:03d}'; p=(-3.9+random.random()*1.8,-.9+random.random()*1.8,.6+random.random()*1.8); q=(2.3+random.random()*1.4,-.8+random.random()*1.6,.15+random.random()*.35)
  o=cube(name,p,(.15,)*3,green); g=i//10; f=30+45*g+random.randint(0,2); mid=((p[0]+q[0])/2,(p[1]+q[1])/2,(p[2]+q[2])/2+1.5)
  key(o,f,p); key(o,f+30,mid); key(o,f+60,q)
 for fr,loc in [(1,(0,-20,4.5)),(420,(0,-14,3.5))]: key(cam,fr,loc,interp='LINEAR')
 camera_track(cam,look.location); return s
