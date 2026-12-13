"""Build the independent feature model on the approved silhouette and V7 performance."""
import bpy as b, math, json, os, sys, time, random
from mathutils import Matrix,Vector,Euler
from math import sin,cos,pi,exp,sqrt,atan2,acos,radians as D
from pathlib import Path
from bisect import bisect_right
from functools import lru_cache
import numpy as np
P=Path.cwd();W=P/'work/sculpt11'; W.mkdir(exist_ok=True)
S=b.context.scene;C=b.context
head=b.data.objects['Head | turn and tilt'];body=b.data.objects['Shoulders | follow through'];cam=S.camera
face=b.data.objects['Face | cheek, nose, chin, eye domes']
smile=face.data.shape_keys.key_blocks['Lift mouth corners']
# Use the original parametric coordinate frame and surface equations, no image pixels.
lib=(P/'scripts/portrait/sculpt.py').read_text()
exec(lib[lib.index('def color('):lib.index("newgroup('01")])
exec(lib[lib.index('U=255.'):lib.index('im=b.data.images.load')])
exec(lib[lib.index('profile=['):lib.index('# Painted hairline')])
del lib
for o in list(b.data.objects):
    if o.name.startswith('Lash | '):b.data.objects.remove(o,do_unlink=True)
for o in [face,b.data.objects['Ear | tucked side'],b.data.objects['Parted bob | swept fringe']]:
    for layer in list(o.data.uv_layers):o.data.uv_layers.remove(layer)
    for attribute in list(o.data.color_attributes):o.data.color_attributes.remove(attribute)
def lacquer(name,c,light=.75,rough=.6,spec=.075,paint=True):
    m=mat(name,c,rough,spec)
    n=m.node_tree.nodes;l=m.node_tree.links
    bs=n.get('Principled BSDF');bs.location=(5,30)
    out=n.get('Material Output');out.location=(590,30)
    em=n.new('ShaderNodeEmission');em.location=(15,270);em.inputs['Color'].default_value=(*color(c),1)
    if paint:
        vc=n.new('ShaderNodeVertexColor');vc.layer_name='Paint';vc.location=(-340,55)
        l.new(vc.outputs['Color'],em.inputs['Color']);l.new(vc.outputs['Color'],bs.inputs['Base Color'])
    sh=n.new('ShaderNodeMixShader');sh.location=(360,50);sh.inputs[0].default_value=1.-light
    l.new(em.outputs[0],sh.inputs[1]);l.new(bs.outputs[0],sh.inputs[2]);l.new(sh.outputs[0],out.inputs[0])
    return m
def paintmesh(o,m,fn):
    o.data.materials[0]=m
    q=o.data.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    pos=np.empty(3*len(o.data.vertices),dtype='f');o.data.vertices.foreach_get('co',pos)
    values=np.array([(*fn(i,float(x),float(-z),float(-y)),1) for i,(x,y,z) in enumerate(pos.reshape(-1,3)*U)],dtype='f')
    q.data.foreach_set('color',values.ravel())
def sat(x):return max(0.,min(1.,x))
def rgb(r,g,q):return tuple((max(0.,(i/255+.055)/1.055))**2.4 for i in (r,g,q))
def skinshade(x,y):
    a=abs(x)
    rx,cx,fd,back=faceprofile(y);side=sat(abs(x-cx)/max(.01,rx))
    k=side**3.8
    c=mix(color('FCDCD0'),color('D18570'),k*.72+smooth((y-162)/80)*.27)
    c=mix(c,color('944936'),.76*gauss(x,-216,68)*gauss(y,-82,192))
    c=mix(c,color('BC694E'),.17*gauss(x,-141,112)*gauss(y,-196,78))
    c=mix(c,color('D27765'),.475*gauss(a,137,55)*gauss(y,49,28))
    c=mix(c,color('FFAB99'),.15*gauss(a,151,76)*gauss(y,62,63))
    c=mix(c,color('934634'),.33*gauss(a,119,72)*gauss(y,-27,49))
    c=mix(c,color('BA715D'),.15*gauss(a,111,56)*gauss(y,-83,21))
    c=mix(c,color('BE725D'),.37*gauss(x,27+.19*(y-58),10)*gauss(y,62,26))
    c=mix(c,color('FFF1E7'),.64*gauss(x,4+.09*(y-54),9)*gauss(y,51,25))
    c=mix(c,color('C98169'),.49*gauss(x,15,22)*gauss(y,81,6.7))
    c=mix(c,color('BE725E'),.082*gauss(x,15,34)*gauss(y,86,11))
    c=mix(c,color('A64D3F'),.22*gauss(x,13,35)*gauss(y,168,7))
    c=mix(c,color('E16B59'),.27*gauss(x,11,50)*gauss(y,133,24))
    c=mix(c,color('E07969'),.24*gauss(x,11,41)*gauss(y,155,15))
    c=mix(c,color('FFE4DA'),.47*gauss(x,4,55)*gauss(y,188,23))
    c=mix(c,color('9D4C33'),.24*gauss(x,-152,65)*gauss(y,-60,63))
    c=mix(c,color('A25347'),.42*gauss(x,-199,39)*gauss(y,-126,118))
    c=mix(c,color('AE6A59'),.32*gauss(x,-122,82)*gauss(y,-201,52))
    c=mix(c,color('B87061'),.19*gauss(x,198,44)*gauss(y,-51,110))
    c=mix(c,color('8E4631'),.67*gauss(y,234,27))
    c=mix(c,color('B95946'),.22*gauss(x,-4,12)*gauss(y,78,7))
    c=mix(c,color('E2A595'),.26*gauss(x,29,8)*gauss(y,87,9))
    c=mix(c,color('DB7063'),.12*gauss(a,138,32)*gauss(y,53,14))
    c=mix(c,color('B05344'),.15*gauss(a,115,49)*gauss(y,-50,17))
    c=mix(c,color('6E3026'),.57*gauss(x,-146,51)*gauss(y,-126,68))
    c=mix(c,color('B46E58'),.21*gauss(x,-109,57)*gauss(y,-172,52))
    c=mix(c,color('B37465'),.31*gauss(x,-202,27)*gauss(y,103,66))
    c=mix(c,color('BC5542'),.18*gauss(a,129,43)*gauss(y,52,29))
    c=mix(c,color('B2674A'),.24*gauss(a,108,48)*gauss(y,-82,26))
    c=mix(c,color('AD5C4B'),.34*gauss(x,13,25)*gauss(y,81,7))
    c=mix(c,color('F5BCAB'),.18*gauss(x,9,39)*gauss(y,74,28))
    c=mix(c,color('8F4134'),.63*gauss(x,-203,46)*gauss(y,-91,141))
    c=mix(c,color('633020'),.54*gauss(x,-127,77)*gauss(y,-180,58))
    c=mix(c,color('6C2815'),.53*gauss(x,-212,38)*gauss(y,95,66))
    c=mix(c,color('C86E5E'),.34*gauss(x,2,46)*gauss(y,155,12))
    c=mix(c,color('FFEEE0'),.39*gauss(x,13,70)*gauss(y,190,22))
    c=mix(c,color('B8684D'),.42*gauss(abs(x-11),57,8)*gauss(y,129,2.8))
    c=mix(c,color('F9B5A3'),.33*gauss(x,14,32)*gauss(y,76,7))
    c=mix(c,color('FFEEE7'),.57*gauss(x,10,7)*gauss(y,73,3.2))
    return c
# Preserve the original solid bridge and tip. Smooth the mesh below the new lids.
paintmesh(face,lacquer('11 | Porcelain and cheeks','F5C3B1',.71,.64,.071),lambda i,x,y,d:skinshade(x,y))
# Fair the low-frequency jaw profile without moving the bridge or the lip orbits.
for key in face.data.shape_keys.key_blocks:
    pts=np.empty(3*len(key.data),dtype='f')
    key.data.foreach_get('co',pts)
    q=pts.reshape(225,320,3);y=-q[:,:,2]*255;x=q[:,:,0]*255
    m=np.clip((np.abs(x)-74)/58,0,1)*np.clip((y-44)/55,0,1)+np.clip((y-168)/20,0,1)
    m=np.clip(m,0,1)*np.clip((228.95-y)/5,0,1)
    for _ in range(18):
        q[1:-1]+=.235*m[1:-1,:,None]*(q[2:]+q[:-2]-2*q[1:-1])
    # Round the tip and narrow the nasal bridge. Keep a soft line under the alae.
    l=-q[:,:,1]*255
    def g(center,width):return np.exp(-(center/width)**2)
    delta=-5.1*g(x-9,27)*g(y-47,51)+3.35*g(x-14,16)*g(y-75,13)+1.8*g(abs(x-13)-16,9)*g(y-80,7)
    delta-=2.1*g(x-14,28)*g(y-87,6)
    q[:,:,1]-=delta*np.clip((l-135)/39,0,1)/255
    key.data.foreach_set('co',q.ravel())
face.name='Head | sculpted nose, cheeks and chin'
sub=face.modifiers.new('Polished porcelain','SUBSURF');sub.levels=1;sub.render_levels=1
def earcolor(i,x,y,d):
    a=(i%86)/86;v=(i//86)/48
    return mix(color('FEDBCB'),color('B7715C'),sat(.71*gauss(a,.482,.145)*gauss(v,.455,.224)+.43*gauss(v,1,.26)+.46*gauss(a,.46,.094)))
paintmesh(b.data.objects['Ear | tucked side'],lacquer('11 | Shell','FEBFB1',.5),earcolor)
def haircolor(i,x,y,d):
    u,v=(i%177)/176,(i//177)/72
    px,py=img(x,y)
    c=mix(color('2B201D'),color('392D29'),.54*gauss(u,.34,.35)+.24*gauss(u,.93,.1))
    gloss=.54*gauss(v,.43,.081)*gauss(u,.353,.143)+.16*gauss(v,.61,.08)*gauss(u,.7,.12)
    gloss+=.065*gauss(v,.12,.048)
    c=mix(c,color('534844'),gloss)
    c=mix(c,color('1D1211'),.79*gauss(v,.971,.084)+.59*gauss(u,.59,.024))
    c=mix(c,color('69473E'),.185*gauss(v,.906,.037)*gauss(u,.412,.155))
    c=mix(c,color('928C8A'),.11*gauss(v,.145,.065)*gauss(u,.359,.165))
    c=mix(c,color('DCDAD8'),.042*gauss(v,.021,.024)*gauss(u,.373,.143))
    c=mix(c,color('CEBAB1'),.68*gauss(v,.265+.075*sin(u*11),.091)*gauss(u,.253,.114))
    c=mix(c,color('978378'),.12*gauss(v,.285,.07)*gauss(u,.158,.178))
    c=mix(c,color('B49789'),.155*gauss(v,.644+.049*sin(u*15),.049)*gauss(u,.49,.138))
    c=mix(c,color('BD9983'),.27*gauss(v,.33,.034)*gauss(u,.373,.127))
    c=mix(c,color('170C0A'),.62*gauss(u,.589,.016))
    c=mix(c,color('796257'),.36*gauss(v,.48,.083)*gauss(u,.76,.083))
    return c
bang=b.data.objects['Parted bob | swept fringe']
# Slightly round the blunt ends of the bob and ease the temple.
for idx,vtx in enumerate(bang.data.vertices):
    u=(idx%177)/176;v=(idx//177)/72
    if u<.046:
        dx=(7.5*gauss(v,0,.19)-5*gauss(v,1,.039))*gauss(u,0,.019)
        dy=(-7*gauss(v,0,.16)-9*gauss(v,1,.05))*gauss(u,0,.014)
        vtx.co.x+=dx/U;vtx.co.z-=dy/U
bang.data.update()
# Join the front locks and rear hair around the temples with a flush rolled rim.
for vtx in b.data.objects['Crown | continuation'].data.vertices:
    x,y=img(vtx.co.x*U,-vtx.co.z*U)
    if x<277 and y>581:
        w=gauss(x,216,36)*smooth((y-582)/57)
        vtx.co.x+=w*.034;vtx.co.z+=w*.024

paintmesh(bang,lacquer('11 | Chestnut satin','342923',.74,.47,.13),haircolor)
b.data.materials['Edge | dark cocoa'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*color('2D231F'),1.)
light=b.data.lights.new('Porcelain edge','AREA');light.energy=53;light.shape='DISK';light.size=1.95;light.color=(.81,.88,1.)
lamp=b.data.objects.new('Porcelain edge',light);S.collection.objects.link(lamp)
lamp.location=(-2.68,1.10,2.22);lamp.rotation_euler=(Vector((0,0,.4))-lamp.location).to_track_quat('-Z','Y').to_euler()
for vtx in b.data.objects['Crown | lower bevel'].data.vertices:
    x,y=img(vtx.co.x*U,-vtx.co.z*U)
    w=gauss(x,214,55)
    vtx.co.x+=w*.067;vtx.co.z+=w*.050
exec(compile((P/'scripts/sculpt11/strands.py').read_text(),'strands.py','exec'))
hair_detail()
fabric()
for m in list(b.data.materials):
    if m.node_tree and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes):
        assert not m.users, (m.name,m.users)
        b.data.materials.remove(m)
for im in list(b.data.images):
    if im.type not in {'RENDER_RESULT','COMPOSITING'}:b.data.images.remove(im,do_unlink=True)
for text in list(b.data.texts):b.data.texts.remove(text)
# Coordinates in the leveled portrait plane. All feature surfaces are modeled in world depth.
def spline(knots,x):
    j=max(0,min(len(knots)-2,bisect_right([k[0] for k in knots],x)-1))
    a,c,d,e=[knots[max(0,min(len(knots)-1,j+k))] for k in (-1,0,1,2)]
    h=d[0]-c[0];t=sat((x-c[0])/h)
    l=(d[1]-a[1])/(d[0]-a[0]);r=(e[1]-c[1])/(e[0]-c[0])
    return (1-t)**2*((1+2*t)*c[1]+t*h*l)+t*t*((3-2*t)*d[1]-(1-t)*h*r)
def surface(n,nu,nv,fn,m,flip=True,wrap=False,smoothness=0):
    vs=[];fs=[];cols=[];width=nu if wrap else nu+1
    for j in range(nv+1):
        for i in range(width):
            pos,c=fn(i/nu,j/nv);vs.append(pos);cols.append(c)
            if j<nv and i<nu:
                a=j*width+i;q=j*width+(i+1)%width
                poly=(a,q,q+width,a+width)
                fs.append(poly[::-1] if flip else poly)
    return surf(n,vs,fs,m,head,cols,smoothness)
def shaped(o,name,fn):
    if not o.data.shape_keys:o.shape_key_add(name='Basis')
    k=o.shape_key_add(name=name)
    v=np.array([fn(p.co.x*U,-p.co.z*U,-p.co.y*U) for p in o.data.vertices],dtype='f')
    k.data.foreach_set('co',v.ravel())
    return k
newgroup('10    Expression  |  Brows')
browmat=lacquer('11 | Espresso arch','452D27',.42,.62,.15)
for side,which in [(-1,'L'),(1,'R')]:
    if side==-1:
        cen=[(50,-81),(57,-85),(77,-89),(105,-93),(133,-92),(161,-86.4),(185,-78),(197,-73)]
        rad=[(50,.35),(53,7.4),(60,11.6),(81,11),(113,9.2),(147,8),(174,6.3),(190,4),(197,.28)]
    else:
        cen=[(76,-80),(84,-85.8),(110,-92.4),(131,-93.3),(158,-89.6),(177,-82.5),(194,-73.3),(200,-69.3)]
        rad=[(76,.25),(79,7.6),(89,11.2),(121,10.6),(146,9.5),(175,7.6),(191,5.1),(198,3.5),(200,.25)]
    def brow(u,v):
        a=cen[0][0]+(cen[-1][0]-cen[0][0])*(v*v*(3-2*v))
        t=2*pi*u;h=.95*spline(rad,a)
        y=spline(cen,a)+h*cos(t);x=side*a
        d=depth(x,y)+h*.43*sin(t)+.77
        c=mix(color('2B1712'),color('5F3A2D'),sat(.46-.33*cos(t)+.15*gauss(v,.25,.3)))
        return world(x,y,d),c
    bm=lacquer('11 | Brow strokes '+which,'44261E',.65,.64,.084)
    arch=surface('Brow | '+which,40,96,brow,bm,flip=side>0,wrap=True,smoothness=1)
    brows_detail(arch,side)
newgroup('11    Eyes  |  Shell, iris, pupil, reflection')
white=lacquer('11 | Pearl sclera','DADDE2',.87,.32,.11)
iris=lacquer('11 | Chestnut iris','41231C',.91,.35,.03)
pupil=lacquer('11 | Pupil','130C0D',.955,.33,.04)
hot=lacquer('11 | Catchlight','FFFFFF',1.)
kohl=lacquer('11 | Liner','201314',.74,.61,.085)
lidmat=lacquer('11 | Eyelid','F3C1B2',.78,.68,.06)
gazecontrol=[];blinkparts=[];closedparts=[];smiles=[]
eyeset=[]
for side,which in [(-1,'L'),(1,'R')]:
    if side<0:
        top=[(49,14),(51,2),(56,-9),(71,-24.5),(88,-33.5),(112,-39.6),(133,-38.6),(151,-34),(168,-26.5),(178,-18)]
        bottom=[(49,14),(50.5,20),(57,27.6),(76,36.8),(99,39.7),(118,39.7),(144,33.6),(163,23),(174,8),(177,-4),(178,-18)]
        liner=[(49,14),(50,-3),(59,-24),(72,-39),(95,-49.6),(118,-52.3),(140,-50.1),(158,-45.6),(180,-33),(192,-30.8),(203,-31.4)]
        edge=[(49,14),(51,2),(56,-9),(71,-24.5),(88,-33.5),(112,-39.6),(133,-38.6),(151,-34),(168,-26.5),(178,-17.7),(189,-21.3),(198,-26),(203,-31.4)]
        cx=-113.7;cy=.25;rx=39.8;ry=40.8
    else:
        top=[(64,13),(67,4),(74,-10),(93,-26.6),(112,-36),(130,-39.6),(148,-36.3),(164,-29.4),(178,-18)]
        bottom=[(64,13),(65,18.5),(72,26.7),(91,37),(110,40.6),(134,38.4),(153,31.7),(168,18),(176,-1),(178,-18)]
        liner=[(64,13),(66,-4),(80,-27),(96,-40.6),(118,-50.5),(139,-52.6),(157,-48),(173,-41),(186,-32),(198,-29.8)]
        edge=[(64,13),(67,4),(74,-10),(93,-26.6),(112,-36),(130,-39.6),(148,-36.3),(164,-29.4),(178,-17.6),(191,-23),(198,-29.8)]
        cx=114.;cy=.9;rx=37.65;ry=40.55
    inner=top[0][0];outer=top[-1][0]
    # A continuous swept arc at the outer corner.
    edge[-3:] = ([(178,-17.7),(192,-23.6),(203,-31.4)] if side<0 else [(178,-17.6),(191,-23.1),(198,-29.8)])
    cy-=.75
    def shell(x,y):
        t=abs(x);a=spline(top,t);z=spline(bottom,t)
        k=sat((y-a)/max(.01,z-a))
        return depth(x,y)+1.33+4.2*(4*k*(1-k))*sin(pi*sat((t-inner)/(outer-inner)))**.55
    def eye(u,v):
        a=inner+(outer-inner)*(.5-.5*cos(pi*u));u=(a-inner)/(outer-inner);y1=spline(top,a);y2=spline(bottom,a)
        x=side*a;y=y1*(1-v)+y2*v
        c=mix(color('F0F0F2'),color('38251E'),sat(.965*exp(-v*5.4)+.82*u**4+.44*(1-u)**5))
        c=mix(c,color('FFFFFF'),.25*gauss(v,.76,.21)*gauss(u,.30,.19))
        c=mix(c,color('A99A94'),.38*v**18)
        return world(x,y,shell(x,y)),c
    o=surface('Sclera | '+which,106,42,eye,white,side>0);eyeset.append(o)
    def cap(name,xc,yc,radx,rady,h,rise,m,shade,n=104,r=23):
        def fun(u,v):
            theta=2*pi*u;v=max(.0001,v)
            x=xc+radx*cos(theta)*v;y=yc+rady*sin(theta)*v
            d=shell(x,y)+h+rise*(1-v*v)
            return world(x,y,d),shade(theta,v,x,y)
        ob=surface(name+' | '+which,n,r,fun,m,False,True)
        eyeset.append(ob)
        def move(dx):
            def shifted(x,y,d):return world(x+dx,y,d+shell(x+dx,y)-shell(x,y))
            return shifted
        k1=shaped(ob,'Glance R',move(15.))
        k2=shaped(ob,'Glance L',move(-12.))
        gazecontrol.append((k1,k2))
        return ob
    def pigment(a,r,x,y):
        w=sat((y-cy+20)/44)
        phi=a+.009*sin(14*a+r*4)+.005*cos(a*35-2*r)
        ray=.42*sin(79*phi+1.4*r)+.26*cos(126*phi-3*r)+.17*sin(167*phi+.4*r)+.134*sin(271*phi+r*7)
        c=mix(color('100705'),color('60392E'),w*gauss(r,.78,.31))
        c=mix(c,color('BD8066'),(.073+.302*ray+.14*sin(58*a+1.5)*sin(19*a+r)*cos(24*r+6*a))*w*gauss(r,.79,.169))
        c=mix(c,color('271510'),smooth((r-.89)/.11)*.93)
        c=mix(c,color('110A09'),.81*smooth((-y+8)/26))
        c=mix(c,color('523E33'),.22*gauss(x,cx+15,18)*gauss(y,-15,13))
        return c
    cap('Iris | radial fibres',cx,cy,rx,ry,.48,2.21,iris,pigment,464,40)
    def pupilshade(a,r,x,y):
        c=mix(color('0E0807'),color('412822'),.61*smooth((r-.43)/.57)*sat((y+5)/25))
        c=mix(c,color('70615F'),.076*gauss(x,cx-13,17)*gauss(y,-1,12))
        c=mix(c,color('494241'),.47*gauss(x,cx+11,14)*gauss(y,-14,13))
        return c
    cap('Pupil',cx,cy-5.5,rx*.664,ry*.656,2.87,1.24,pupil,pupilshade,140,29)
    cap('Catchlight',cx-(21.5 if side<0 else 15.6),cy-4.65,9.18,9.6,4.52,1.39,hot,lambda a,r,x,y:mix((.998,.997,1.),(.012,.009,.007),smooth((r-.13)/.87)**1.32),72,28)
    def wing(u,v):
        a=inner+(liner[-1][0]-inner)*u;x=side*a
        y1=spline(liner,a);y2=spline(edge,a)
        y=y1*(1-v)+y2*v
        d=depth(x,y)+1.4+sin(pi*v)*2.9+1.9*v
        if a>outer:d-=smooth((a-outer)/(liner[-1][0]-outer))*1.4
        c=mix(color('130B08'),color('2C1D16'),.81*gauss(u,.38,.42)*gauss(v,.26,.48))
        c=mix(c,color('624239'),.115*gauss(v,.126,.062)*gauss(u,.48,.26))
        return world(x,y,d),c
    lash=surface('Upper lash | '+which,129,10,wing,kohl,side>0)
    eyeset.append(lash)
    # Curved lid margin where the sclera meets the lower lid.
    def rim(u,v):
        a=inner+(outer-inner)*u;x=side*a;y2=spline(bottom,a)
        y=y2+(.1+1.2*sin(u*pi)**.65)*(v-.18)
        c=mix(color('EBAE9B'),color('F6D6C7'),.55*(1.-v))
        return world(x,y,depth(x,y)+1.76-.93*v),c
    eyeset.append(surface('Lower lid | '+which,118,6,rim,lidmat,side>0))
    # A pair of solid, curved closed lash rims, exposed only during a full blink.
    def line(u,v):
        a=inner+(outer+4-inner)*u;x=side*a
        y=13-27*u+sin(u*pi)*17+(v-.5)*(.13+6.2*sin(pi*u)**.57)
        return world(x,y,depth(x,y)+1.7+.63*sin(pi*v)),color('2E1A18')
    closedparts.append(surface('Closed lash | '+which,100,7,line,kohl,side>0))
# The lower face follows the smile deformation in the base mesh.
newgroup('12    Mouth  |  Cupid bow and lower lip')
rose=lacquer('11 | Rosewood lip','D07563',.73,.52,.108)
crease=lacquer('11 | Smile crease','7E2D25',.82,.63,.075)
def smilemotion(o):
    def pose(x,y,d):
        w=gauss(abs(x-11),56,28)*gauss(y,134,36)*smooth((d-80)/45)
        return world(x+math.copysign(.017*U*w,x-11),y-.035*U*w-.015*U*gauss(abs(x),125,51)*gauss(y,58,40)*smooth((d-80)/45),d)
    smiles.append(shaped(o,'Smile',pose))
def lipline(x):
    return 134.55-.00129*(x-11)**2+.43*sin((x-10)*.099)
def lip(u,v,lower):
    x=-58+138*u;y0=lipline(x)
    if lower:
        bound=32.3*exp(-((x-13)/44)**4)+.7*gauss(x,43,11)
    else:
        bound=17*gauss(x,13,37)+5.3*gauss(x,24,14)+4.1*gauss(x,1,14)-2.0*gauss(x,11,6)
    fade=sin(pi*u)**.42
    y=y0+(-1 if not lower else 1)*v*bound*fade
    hue=skinshade(x,y)
    if lower:
        c=mix(color('EB9183'),color('CD533E'),.72*gauss(v,.648,.28))
        c=mix(c,color('FFC6AF'),(.46+.072*cos(x*1.99+v*3)+.063*sin(x*3.13-v*1.6)+.21*gauss(x,18,3.7)+.14*gauss(x,8,1.5))*gauss(v,.23,.147)*gauss(x,12,32))
    else:
        c=mix(color('AB4234'),color('F1A190'),.86*gauss(v,.72,.49))
    c=mix(c,hue,smooth((v-.52)/.48)*.99+.86*(1.-fade))
    d=depth(x,y)+.87+(1.47+1.27*sin(pi*v))*fade*(1-v**3)-1.47*smooth((v-.74)/.26)
    return world(x,y,d),c
for lower in [True,False]:
    o=surface('Lower lip' if lower else 'Upper lip | cupid bow',264,36,lambda u,v:lip(u,v,lower),rose,lower)
    smilemotion(o)
def mouth(u,v):
    x=-54+130*u
    y=lipline(x)+(v-.5)*(.28+4.02*sin(pi*u)**.46)
    d=depth(x,y)+1.74+2.56*sin(pi*u)**.44+.33*sin(v*pi)
    c=mix(color('862B21'),color('C25041'),.44+.32*cos(v*pi*2))
    c=mix(c,color('ED9C88'),.31*smooth(abs(2*v-1))+.94*abs(2*u-1)**5)
    return world(x,y,d),c
smilemotion(surface('Mouth | fine separation',143,8,mouth,crease))
# Shade the upper surface of the neckline below the jaw.
neck=b.data.objects['Neck']
paintmesh(neck,lacquer('11 | Warm neck','C48675',.38,.77,.11),lambda i,x,y,d:mix(color('E2AE99'),color('692F25'),.69*gauss(y,205,88)+.25*gauss(x,76,52)))
S.render.use_persistent_data=True
S.render.resolution_x=1440;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.render.filter_size=1.12
S.cycles.samples=10
pref=C.preferences.addons['cycles'].preferences;pref.compute_device_type='METAL';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='METAL'
S.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
def drive(gaze,close,sm,frame=None):
    for ob,hidden in [(o,close) for o in eyeset]+[(o,not close) for o in closedparts]:
        ob.hide_render=bool(hidden);ob.hide_viewport=bool(hidden)
        if frame is not None:
            for key in ('hide_render','hide_viewport'):ob.keyframe_insert(data_path=key,frame=frame)
    for k1,k2 in gazecontrol:
        k1.value=max(0.,-gaze/15)
        k2.value=max(0.,gaze/12)
        if frame is not None:
            for key in (k1,k2):key.keyframe_insert(data_path='value',frame=frame)
    for key in smiles:
        key.value=sm
        if frame is not None:key.keyframe_insert(data_path='value',frame=frame)
poses=json.load(open('records/doubao-solved-v7.json'))
def values(i):
    pitch,roll,yaw,x,y,scale,sm,close,gaze=poses[i]
    if 416<=i<470:gaze*=1.75
    return gaze,close,sm
def hero(yaw=0,roll=7.05,pitch=0):
    head.rotation_euler=Euler(tuple(map(D,(pitch,roll,yaw))),'ZXY')
    head.location=((42-152*sin(D(yaw)))/U,0,49/U)
    body.rotation_euler=Euler((0,0,D(yaw*.52)),'ZXY')
    body.location=(0,0,49/U)
    cam.data.ortho_scale=1024/U
    smile.value=0.
    S.render.resolution_x=S.render.resolution_y=1024
def draw(n):
    S.render.filepath=str(W/f'{n}.png')
    b.ops.render.render(write_still=True)
exec(compile((P/'scripts/sculpt11/fit.py').read_text().replace('smooth(', 'fit_clamp('),'fit.py','exec'))
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='save':
    exec(compile((P/'scripts/sculpt11/key.py').read_text(),'key.py','exec'))
else:
    for n in args:
        if n.isdigit():
            i=int(n);S.frame_set(i+1);drive(*values(i))
            S.render.resolution_x=1440;S.render.resolution_y=1080
            S.render.resolution_percentage=int(os.getenv('SIZE',65))
        else:
            S.frame_set(701);hero(float(n[1:]));drive(0,0,0);S.render.resolution_percentage=100
            for ob,attrs in [(head,['location','rotation_euler']),(body,['location','rotation_euler']),(cam.data,['ortho_scale']),(smile,['value'])]:
                for a in attrs:ob.keyframe_insert(data_path=a,frame=701)
        draw(n)
