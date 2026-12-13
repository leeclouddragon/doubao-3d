# Soft studio reflections shaped over each iris and pupil independently.
def eyes():
    for side in ['L','R']:
        for piece in ['Iris | radial fibres','Pupil']:
            o=obj[piece+' | '+side];x,y,d=xyz(o).T
            cx=-113.7 if side=='L' else 114
            X=x-cx;Y=y+.3
            c=attr(o)
            r=np.hypot(X,Y)
            phi=np.arctan2(Y,X)
            if 'Iris' in piece:
                ray=np.sin(phi*73+.39*np.sin(phi*17)+r*.14)+np.cos(phi*113-r*.13)+np.sin(phi*164+r*.41)
                c+=tone(ray*g(r-32,7)*smooth((Y+16)/42),9,6,4)
                c+=tone(g(r-31,7)*g(Y-26,15),10,5,3)
                c+=tone(g(r-40,2.6),-8,-6,-4)
            # Diffuse window reflection, with a narrow dark lower edge.
            c+=tone(g(X-10,19)*g(Y+13,13),-9,-9,-9)
            c+=tone(g(X-1,29)*g(Y-4,6),-14,-14,-12)
            c+=tone(g(X-1,20)*g(Y-17,6),7,8,9)
            w=((X-10)/17)**2+((Y+15)/15)**2
            shine=smooth((1.1-w)/.37)*smooth((-Y+4)/8)
            c+=tone(shine*(1 if side=='L' else .55),14,15,16)
            paint(o,c)
        hot=obj['Catchlight | '+side]
        c=attr(hot)
        c=np.minimum(c*1.08,255)
        paint(hot,c)
        o=obj['Sclera | '+side]
        x,y,d=xyz(o).T;c=attr(o);u=(np.arange(len(x))%107)/106;v=(np.arange(len(x))//107)/42
        c+=tone(g(v-.83,.19)*g(u-.46,.49),4,3,3)
        c+=tone(g(u-.86,.14)*g(v-.56,.30),-14,-15,-14)
        paint(o,c)
        o=obj['Brow | '+side]
        x,y,d=xyz(o).T
        c=attr(o)+tone(g(abs(x)-86,23),6,3,2)
        paint(o,c)
eyes()
# A rounder lip contour and a softer highlight on both sides of the lip.
for nm in ['Lower lip','Upper lip | cupid bow','Mouth | fine separation']:
    ob=obj[nm];x,y,d=xyz(ob).T
    low=nm=='Lower lip';up=nm=='Upper lip | cupid bow'
    if low or up:
        c=attr(ob)
        v=np.arange(len(x))//265/36
        if low:
            c+=tone(g(y-141,3.1)*g(x-11,34)*(1+.72*np.sin(x*1.15+v*4)),8,9,7)
            c+=tone(g(y-147,13)*g(x-12,41),5,4,4)
        else:
            c+=tone(g(x-10,38)*g(y-117,6),7,6,5)
        paint(ob,c)
    else:
        paint(ob,attr(ob)+tone(g(x-12,65),9,-4,-6))
# Shade the front and folded inner helix, including an occlusion gradient at the ear root.
x,y,d=xyz(ear).T
c=attr(ear)
c+=tone(g(d-2,17)*g(y-44,15)*smooth((x-210)/34),-21,-24,-22)
c+=tone(g(d+30,20)*g(y-53,21)*smooth((x-226)/37),10,9,8)
c+=tone(g(d+22,38)*g(y-27,18)*smooth((x-210)/27),-7,-10,-9)
c+=tone(g(x-256,19)*g(y-28,25)*smooth((d+26)/25),-9,-11,-9)
paint(ear,c)
# In profile the neck should continue beyond the far cheek.
nck=obj['Neck']
c=attr(nck)
c+=tone(np.ones(len(c)),27,17,13)
paint(nck,c)
m=nck.data.materials[0]
next(n for n in m.node_tree.nodes if n.type=='MIX_SHADER').inputs[0].default_value=.43
# Gently blend the forehead and nasal bridge without flattening the profile.
x,y,d=xyz(base).T
for a in ('Paint','Blink pigment'):
    c=attr(base,a)
    c+=tone(g(x+183,42)*g(y+119,38),23,26,26)
    c+=tone(g(x-14,29)*g(y-60,28),-3,-3,-1)
    c+=tone(g(x-17,23)*g(y-74,4),6,8,5)
    c+=tone(g(x-15,23)*g(y-79,4.2),2,-6,-7)
    c+=tone(g(x-15,36)*g(y-88,6),7,8,7)
    c+=tone(g(x-137,38)*g(y-195,25),-10,-10,-10)
    paint(base,c,a)
# Tuck the lower jaw under at the ear and soften the outer edge of the lip.
def rolls(x,y,d):
    t=g(x-11,42)
    return x,y,d+t*(1.8*g(y-149,9)-1.7*g(y-134,4))*smooth((d-153)/42)
for nm in (base.name,'Lower lip','Upper lip | cupid bow','Mouth | fine separation'):
    bake(obj[nm],rolls)
for nm in ['Lower lip','Upper lip | cupid bow']:
    ob=obj[nm]
    x,y,d=xyz(ob).T
    c=attr(ob)
    if nm=='Lower lip':
        c+=tone(g(x-13,26)*g(y-151,10),-4,-6,-4)
    else:
        c+=tone(g(x-13,26)*g(y-122,10),3,1,0)
    paint(ob,c)
# Keep the rim of the auricle peach and carve a small inner fold.
x,y,d=xyz(ear).T
c=attr(ear)
mask=smooth((x-209)/44)
r=np.hypot((d+28)/40,(y-33)/32)
c+=tone(g(r-.86,.23)*mask,-13,-16,-15)
c+=tone(g(d+24,19)*g(y-40,14)*mask,7,9,8)
c+=tone(g(d+36,19)*g(y-28,22)*mask,9,9,9)
paint(ear,c)
# A second, lower draped wrap behind the neck instead of two coincident surfaces.
def wrap(x,y,d,front):
    # Points are in the shoulder controller's rest space.
    z=smooth((-d-10)/130)
    u=np.arange(len(x))%116
    v=np.arange(len(x))//116
    q=np.cos(u*np.pi/58)
    rho=1+(.15 if not front else .02)*z
    dx=(x-48)*(rho-1)
    dd=(d+14)*(rho-1)
    wave=3.1*np.sin(v*.81+.65*np.cos(np.pi*u/58))*g(v-29,12)
    r=g(v-31,17)
    dy=(49 if not front else 1.0)*z
    dy+=7*smooth((d-10)/130)
    return x+dx+.026*(x-48)*r+wave*np.sin(-u*np.pi/58),y+dy,d+dd+.075*d*r-wave*q
for idx,nm in enumerate(('Fold | underneath','Crisscross | front')):
    o=obj[nm]
    bake(o,lambda x,y,d:wrap(x,y,d,idx))
    old=obj['Fibre | '+nm]
    old.hide_render=True;old.hide_viewport=True
# Rebuild the fibers directly on the new garment geometry.
points=pts
code=(P/'scripts/fit12/yarn.py').read_text().split('b.context.view_layer.update()')[0]
exec(compile(code,'wool.py','exec'))
b.context.view_layer.update()
for index,(name,num) in enumerate([('Fold | underneath',27000),('Crisscross | front',31000)]):
    wool=fuzz(obj[name],num,10,260+index)
    wool.name='13 | Soft yarn '+str(index+1)
# Recess the under-jaw where it meets the ear. Tint the undercut and the mouth corners.
def mandible(x,y,d):
    w=smooth((48-d)/105)*smooth((y-38)/89)
    return x*(1-.016*w),y-4.2*w,d+6*w
bake(base,mandible)
for key in ('Paint','Blink pigment'):
    x,y,d=xyz(base).T
    c=attr(base,key)
    c+=tone(smooth((89-d)/140)*smooth((y-49)/103),-53,-61,-54)
    c+=tone(g(x-199,29)*g(y-65,58)*g(d-10,62),-19,-25,-25)
    c+=tone(g(y-78,7)*g(x-15,20),-2,-2,-2)
    c+=tone(g(abs(x-11)-60,11)*g(y-130,4),-9,-21,-18)
    paint(base,c,key)
# Hem rounding and less volume on the far side below the chin.
def fringeend(x,y,d):
    a=np.arange(len(x));u=(a%177)/176;v=(a//177)/72
    w=g(u,.044)*smooth((v-.24)/.74)
    z=g(u-.157,.092)*g(v-.93,.195)
    return x-1.1*w,y-12*w-4*g(u,.009),d-9*z
bake(fringe,fringeend)
# Lower edge of the side part follows the small convex ear rim.
def temple(x,y,d):
    k=g(y+24,22)*g(x-241,40)*g(d+3,37)
    return x-3.8*k,y+6*k,d+11*k
bake(rear,temple)
# Reduce contrast at the lower-lid edge when seen from behind.
for side in ('L','R'):
    o=obj['Brow | '+side]
    bake(o,lambda x,y,d:(x,y,d-1.45*g(abs(x)-55,13)))
    o=obj['Iris | radial fibres | '+side]
    x,y,d=xyz(o).T
    c=attr(o)
    c+=tone(g(y-23,12),6,3,2)
    paint(o,c)
