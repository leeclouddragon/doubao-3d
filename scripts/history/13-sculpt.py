from pathlib import Path
from math import pi
import json,sys,math
C=Path.cwd()/'scripts/volume13'
def run(f):
    exec(compile((C/f).read_text(),f,'exec'),globals())
run('look.py')
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
U=255.
base=obj['Head | sculpted nose, cheeks and chin']
fringe=obj['Parted bob | swept fringe']
guide=json.loads((P/'records/reference-sections-v13.json').read_text())
def g(v,w):return np.exp(-(v/w)**2)
def smooth(v):
    a=np.clip(v,0,1)
    return a*a*(3-2*a)
def pts(a):
    q=np.zeros(len(a)*3,'f');a.foreach_get('co',q)
    return q.reshape(-1,3).astype(float)
def store(a,v):
    assert np.isfinite(v).all()
    a.foreach_set('co',np.asarray(v,dtype='f').ravel())
def xyz(o):
    q=pts(o.data.vertices)*U
    return np.c_[q[:,0],-q[:,2],-q[:,1]]
def world(q):
    q=np.asarray(q)
    return np.stack([q[...,0],-q[...,2],-q[...,1]],axis=-1)/U
def bake(o,fn):
    m=o.data
    v=xyz(o)
    t=world(np.stack(fn(*v.T.copy()),axis=-1)-v)
    if m.shape_keys:
        for a in m.shape_keys.key_blocks:store(a.data,pts(a.data)+t)
    store(m.vertices,pts(m.vertices)+t);m.update()
def attr(o,key='Paint'):
    a=o.data.color_attributes[key];c=np.empty(4*len(a.data),'f')
    a.data.foreach_get('color',c);return (c.reshape(-1,4)[:,:3].clip(.0002,1)**(1/2.4)*1.055-.055)*255
def paint(o,rgb,key='Paint'):
    a=o.data.color_attributes.get(key) or o.data.color_attributes.new(name=key,type='FLOAT_COLOR',domain='POINT')
    c=np.c_[((rgb.clip(1,255)/255+.055)/1.055)**2.4,np.ones(len(rgb))]
    a.data.foreach_set('color',c.astype('f').ravel())
def tone(w,r,g,b):return w[...,None]*np.array([r,g,b])
def smoothseries(a,n):
    x=np.arange(-4*n,4*n+1);w=np.exp(-.5*(x/n)**2)
    return np.convolve(np.pad(a,len(x)//2,mode='edge'),w/w.sum(),'valid')
def profilefit():
    y0,target=np.asarray(guide['depth']).T
    # Match the foremost surface, including the attached lip meshes.
    stations=np.vstack([xyz(obj[o]) for o in [base.name,'Lower lip','Upper lip | cupid bow','Mouth | fine separation']])
    x,y,d=stations.T
    ix=(abs(x-10)<10)&(d>90)
    front=np.full(600,-999.)
    np.maximum.at(front,np.int32(np.rint(y[ix])+350),d[ix])
    ii=np.flatnonzero(front>-900)
    orig=np.interp(y0,ii-350,front[ii])
    offset=smoothseries(target-orig,4)
    floatpart=smoothseries(offset,13)
    diff=offset-floatpart
    # Keep the reference view fixed. Limit the offset where the chin turns underneath.
    offset=np.clip(offset,-11,46)
    def shape(x,y,d):
        z=np.interp(y,y0,floatpart)
        w=smooth((y-96)/47)
        z+=np.interp(y,y0,diff)*g(x-11,27+21*w)
        z+=2.3*g(x-13,26)*g(y-150,11)
        z*=.89*smooth((y+164)/70)
        z*=np.exp(-((x-9)/(88+53*smooth((y-115)/83)))**2)
        z*=smooth((d-43)/94)
        z-=3.4*g(y-75,27)*g(x-12,21)
        # Recess the globe and upper lid into the cheek without displacing the lid margins.
        z-=19.5*g(abs(x)-115,69)*g(y+5,58)*smooth((d-64)/78)
        z-=4*g(x-128,70)*g(y+65,50)*smooth((d-92)/57)
        return x,y,d+z
    for o in S.objects:
        if o.parent==h and o.type=='MESH' and o.name.startswith(('Head | sculpted','Brow |','Sclera |','Iris |','Pupil |','Catchlight |','Upper lash |','Lower lid |','Closed lash |','Mouth |','Lower lip','Upper lip')):
            bake(o,shape)
    if args[0]=='save':
        (P/'records/face-offsets-v13.json').write_text(json.dumps(np.c_[y0,orig,target,offset].round(3).tolist()))
profilefit()
# Local relief of the visible ear. The inner fold is cut into the mesh.
ear=obj['Ear | tucked side']
def cup(x,y,d):
    z=(d+44)*1.22-29+4*((y-40)/63)
    z+=9*g(y-41,44)*g(d+47,36)
    radius=np.hypot((z+27)/52,(y-39)/51)
    mask=smooth((x-212)/36)
    fold=(-7*g(radius,.48)+2*g(radius-.82,.22)+2*g(z-4,12)*g(y-41,17))*mask*smooth((274-x)/22)
    return x+fold,y,z
bake(ear,cup)
def pigmentear():
    x,y,d=xyz(ear).T;rgb=attr(ear)
    r=np.hypot((d+27)/51,(y-39)/50)
    w=smooth((x-212)/47)
    val=np.tile([249.,202.,183.],(len(x),1))
    val+=tone(g(r,.56),-30,-48,-45)+tone(g(r-.85,.26),3,8,5)
    val+=tone(g(d-3,14)*g(y-47,13),28,39,35)
    val+=tone(g(d+20,30)*g(y-24,14),-22,-24,-22)
    val+=tone(g(d+40,21)*g(y-60,15),7,12,12)
    val+=tone(g(y-89,14),-20,-31,-27)
    paint(ear,rgb+(val-rgb)*w[:,None])
pigmentear()
obj['Ear | hidden'].hide_render=True;obj['Ear | hidden'].hide_viewport=True
run('bob.py')
if args[0]=="probe":run("metrics.py");sys.exit(0)
if (C/'polish.py').exists():run('polish.py')
if args[0]=='save':run('save.py')
else:render_views(args[0],list(map(int,args[2:])),int(args[1]),5)
