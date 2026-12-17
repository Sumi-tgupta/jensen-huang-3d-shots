import bpy,sys,os,argparse,importlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
p=argparse.ArgumentParser(); p.add_argument('--shot',required=True); p.add_argument('--percent',type=int,default=100); p.add_argument('--samples',type=int,default=64); p.add_argument('--frames',default=''); a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
mods={'01':'shot01_workshift','01b':'shot01b_workshift_exit','02':'shot02_curve_triangle','03':'shot03_board','04':'shot04_oneshot','05':'shot05_chain','06':'shot06_pipeline'}
s=importlib.import_module(mods[a.shot]).build(); s.render.resolution_percentage=a.percent; s.eevee.taa_render_samples=a.samples
name=mods[a.shot].replace('shot','').replace('_','-'); out=os.path.join('render',name); os.makedirs(out,exist_ok=True); s.render.filepath=os.path.join(out,'frame_')
frames=[int(x) for x in a.frames.split(',') if x.strip()] if a.frames else list(range(s.frame_start,s.frame_end+1))
for f in frames: s.frame_set(f); s.render.filepath=os.path.join(out,f'frame_{f:04d}'); bpy.ops.render.render(write_still=True)
