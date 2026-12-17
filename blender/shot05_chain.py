import bpy,math,random
from common import *
def build():
 s,cam,look,grey,glass,green=setup('shot05',1,450,35)
 nodes=[('N_Design',-9),('N_Foundry',-6),('N_Assembly',-3),('N_PCMakers',4),('N_Buyers',8)]
 for n,x in nodes: cube(n,(x,0,.4),(.8,.8,.8),grey)
 for i,(n,y,h) in enumerate([('Pillar_STB',-3,4),('Pillar_Diamond',-1,2.8),('Pillar_Creative',1,1.2),('Pillar_Other',3,2)]):
  o=cube(n,(.0,y,h/2),(.8,.8,h),grey); o.scale.z=.01; key(o,200+i*15,scale=(1,1,.01)); key(o,240+i*15,scale=(1,1,1))
 em=mat('LINK',(.7,.75,.82),emission=2)
 for i,((a,x1),(b,x2)) in enumerate(zip(nodes,nodes[1:])): curve_obj('Link_'+a+'_'+b,[(x1,0,.4),(x2,0,.4)],.03,em)
 for i in range(30):
  o=cube(f'Packet_{i+1:03d}',(-9,0,.9),(.15,)*3,green)
  for f in range(1,301,10): key(o,f,(-9+(f+i*10)%300/300*17,0,.9)); key(o,min(450,f+10),(-9+((f+i*10+10)%300)/300*17,0,.9))
 key(look,1,(-9,0,.5)); key(look,240,(0,0,1.5)); key(look,450,(0,0,1.8))
 key(cam,1,(-12,-11,4.5)); key(cam,240,(-1,-12,5)); key(cam,450,(0,-9,4)); return s
