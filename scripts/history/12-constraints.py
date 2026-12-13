"""Measure cross-sections in the reference view and record sparse cage controls in layout units."""
from contour import *
from scipy.ndimage import median_filter
from scipy.spatial import ConvexHull
from scipy.interpolate import interp1d
r=json.load(open('records/face-curves-v12.json'))
im=load('outputs/doubao-v11-portrait.png')
print('Deriving independent profile sections')
fields={}
def put(label,sigma,pos,change):
    fields.setdefault(label,[]).extend([[*q,*v,sigma] for q,v in zip(pos,change)])
for k,label,sigma in [('jaw','head',25),('cheek','head',18),('crown','bang',24),('fringe','bang',17)]:
    p,n,d,strong=trace(im,k)
    t=np.array(r[k])
    if k=='jaw':
        d[:11]=np.interp(np.arange(11),[0,10],[6.5,d[10]])
    if k=='fringe':
        stable=((p[:,1]<350)|(p[:,1]>379)|(p[:,0]>400))&((p[:,1]<396)|(p[:,1]>420)|(p[:,0]>400))
        d=np.interp(np.arange(len(p)),np.flatnonzero(stable),d[stable])
    old=gaussian_filter1d(median_filter(d,size=5),2.3)
    q=p+n*old[:,None];v=t-q
    v=gaussian_filter1d(v,6.1 if k in ('fringe','crown') else 3.4,axis=0)
    if k=='fringe':
        v[-9:]=[2.75,1.75]
    put(label,sigma,q[::6],v[::6])
# Manual cage points for partially hidden locks, ear and soft textile boundaries.
def ctrl(name,sigma,knots):
    x=np.array(knots,float)
    put(name,sigma,x[:,:2],x[:,2:])
ctrl('bang',17,[(216,615,-1.4,1.0),(219,630,-3.6,10.8),(228,643,-6,9.7),(243,648,-3,10.4),(264,654,0,8.5),(288,659,1,7.7),(312,663,2,8.3),(329,665,4,9.7),(337,656,3.3,5.2),(339,633,-.2,1.4),(340,597,-3,0),(340,570,-2.5,0),(767,492,1.0,7.1),(770,494,-.45,7.3),(773,483,1.8,2.7)])
ctrl('head',24,[(328,535,5,-2),(321,504,4,-1),(772,489,-.9,.3),(773,470,.4,0)])
# Compute the exposed ear as a convex outline from the evaluated mesh.
ear=np.load(W/'prior.npz')['Ear | tucked side'][:,:2]
h=ear[ConvexHull(ear).vertices];cx=np.array([752.,528.])
def polar(z):return np.arctan2(z[:,1],z[:,0]),np.linalg.norm(z,axis=1)
a,e=polar(h-cx)
T=np.array(r['ear']);ang,dist=polar(T-cx)
l=np.interp(ang,a,e,period=2*np.pi)
u=np.c_[np.cos(ang),np.sin(ang)]
put('ear',22,(cx+u*l[:,None])[::6],(u*gaussian_filter1d(dist-l,3.8)[:,None])[::6])
Path('records/volume-fits-v12.json').write_text(json.dumps({k:np.round(v,4).tolist() for k,v in fields.items()}))
