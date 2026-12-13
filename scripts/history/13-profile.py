"""Digitize profile landmarks from the two generated orthographic guides.
Coordinates in each 724 px panel. Registration uses the original front model units.
"""
import numpy as np,json
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import cv2 as cv
P=Path.cwd();folder=P/'source/doubao/multiview-v13'
# Nose-left, nose-right and posterior panels. Front is locked to the supplied avatar.
a=cv.imread(str(folder/'orthographic.png'));c=cv.imread(str(folder/'angles.png'))
assert a.shape==c.shape==(724,2172,3)
A=a[:,724:1448];B=c[:,1448:];rear=a[:,1448:]
# Manually trace the visible skin where a lock occludes the white background.
profileA=[[218,177],[260,171],[291,174],[328,177],[349,176],[359,173],[368,166],[375,157],[381,145],[385,142],[390,144],[397,151],[403,157],[413,158],[419,155],[423,153],[428,154],[435,160],[441,158],[446,157],[452,160],[457,166],[464,169],[477,169],[490,172],[500,180],[505,190],[508,203]]
# Second side can be measured against white.
def edge(im,y,right):
    z=im[y].astype(float)
    ids=np.flatnonzero((z[:,0]<237)&(z[:,1]<247))
    return int(ids[-1 if right else 0])
profileB=[[y,edge(B,y,True)] for y in range(227,516,2)]
profileB.append([516,516])
a0=np.array(profileA);b0=np.array(profileB)
def curve(y,x,cy,chin,tip,sign):
    scale=(chin-cy)/229
    return PchipInterpolator((y-cy)/scale,270+sign*(x-tip)/scale)
fa=curve(*a0.T,331,508,142,-1)
fb=curve(*b0.T,338,517,594,1)
levels=np.arange(-109,230)
target=.54*fa(levels)+.46*fb(np.minimum(levels,225))
target=gaussian_filter1d(target,2.25)
side=[[y,edge(A,y,True),edge(B,y,False)] for y in range(130,509,6)]
back=[[y,edge(rear,y,True)-edge(rear,y,False)] for y in range(24,520,7)]
r={'station':'y downward at the eye line, d toward viewer, 255 units per Blender unit','scale_anchor':'The original frontal face and lower jaw set the scale. Depth registration places both nose tips at d=270.','sources':['orthographic.png','angles.png'],'guide_a_xy':profileA,'guide_b_xy':profileB,'sample_order':'panel y then x','both_side_hair_limits':side,'back_width':back,'depth':np.c_[levels,target].round(2).tolist()}
Path('records/reference-sections-v13.json').write_text(json.dumps(r,indent=1))
print('Front',[(i,round(t,1)) for i,t in zip(levels,target) if i%10==0])
print('Rear radius',side[::8])
