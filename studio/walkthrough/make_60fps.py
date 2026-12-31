import json,numpy as np
from scipy.interpolate import CubicSpline
D='/tmp/claude-0/s/923475749370/scratchpad/cp/'
N=np.array(json.load(open(D+'cam6.json')));t=np.arange(len(N));q=np.arange(0,len(N)-1,.4);json.dump(CubicSpline(t,N)(q).tolist(),open(D+'cam60.json','w'));print(len(q))
s=open(D+'m6.py').read()
s=s.replace("cp/cam48.json","cp/cam60.json").replace("(i/2-92)","(i*.4-92)").replace("PANE.hide_render=i>400","PANE.hide_render=i>500")
i=s.index("S.render.engine='CYCLES'")
s=s[:i]+'''S.render.engine='BLENDER_WORKBENCH'; S.view_settings.view_transform='Standard'
for m in bpy.data.materials:
    b=m.node_tree.nodes['Principled BSDF']; c=list(b.inputs['Base Color'].default_value); m.diffuse_color=(*c[:3],b.inputs['Alpha'].default_value); m.roughness=.9
GL.diffuse_color=(1,.8,.5,1)
w.color=(.80,.87,.95); h=S.display; h.render_aa='8'; h.light_direction=(-.45,-.35,.82); h.shadow_shift=.1; g=h.shading
g.light='STUDIO'; g.color_type='MATERIAL'; g.show_shadows=False; g.show_cavity=True; g.cavity_type='WORLD'; g.cavity_ridge_factor=0; g.cavity_valley_factor=1.3; h.matcap_ssao_distance=2.5; h.matcap_ssao_samples=24; g.show_specular_highlight=False
S.render.resolution_x=int(ARG[2]); S.render.resolution_y=int(ARG[2])*9//16; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
import os,time; t0=time.time(); n=0
for f in eval(ARG[1]):
    p=f'{out}/{f:04d}.jpg'
    if os.path.exists(p): continue
    frame(f); S.render.filepath=p; bpy.ops.render.render(write_still=True); n+=1
print('TIME',n,round(time.time()-t0,1),flush=True)
'''
open(D+'m7.py','w').write(s)
