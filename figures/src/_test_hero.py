import sys, time; sys.path.insert(0,'.')
from yxr import *; import scene as S
G=S.asm_groups()
names=[k for k in G if not k.startswith('h_nut') and not k.startswith('pcb_nut')]
t=time.time()
for az in (-50,-130):
    cam=Camera(az=az, el=28)
    f=Figure('_test_hero_%d'%abs(az), S.insts(G,names), cam, scale=0.28)
    f.render()
    f.write_tex()
    print(az, 'render', round(time.time()-t,1), 's', len(f.segs),'segs', f.W, f.H)
