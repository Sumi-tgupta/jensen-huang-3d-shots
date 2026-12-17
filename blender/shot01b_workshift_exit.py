import bpy,random
from common import *
def build():
 from shot01_workshift import build as base
 s=base(); s.name='shot01b'; random.seed(7)
 # Continue each work cube from its GPU endpoint off-frame, staggered one frame.
 for i in range(60):
  o=bpy.data.objects.get(f'Work_{i+1:03d}')
  if not o: continue
  q=o.location.copy(); q=(9,0,2); start=300+i
  key(o,start,o.location.copy()); key(o,start+120,q)
 glow=bpy.data.objects.get('GPU_InnerGlow')
 if glow:
  m=glow.data.materials[0]; n=m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']; n.default_value=1; n.keyframe_insert('default_value',frame=420)
 s.frame_end=420; return s
