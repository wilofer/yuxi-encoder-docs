import sys, time; sys.path.insert(0,'.')
from yxr import *; import scene as S
G=S.asm_groups()
names=[k for k in G if not k.startswith('wire')]
I=S.insts(G,names)
t=time.time()
I2,caps=clip_insts(I,(0,0,0),(0,-1,0))
print('clip',round(time.time()-t,1))
cam=Camera(az=-62, el=22)
f=Figure('_test_cut', I2, cam, scale=0.28); f.caps=caps
f.render(); f.write_tex(); print('render', round(time.time()-t,1))
