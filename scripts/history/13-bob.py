"""Continuous frontal seam to nape. Sweep an editable cap through the measured side limits."""
import bmesh
for name in ('Crown | continuation','Bob | round back and undercut','Nape | inset hair','Crown | lower bevel'):
    o=obj[name];o.hide_viewport=True;o.hide_render=True
def arcfront(x,y,d):
    a=np.arange(len(x));u=(a%177)/176;v=(a//177)/72
    # Round the long curtain towards the cheek, preserving the projected outer contour.
    d+=(7-73*smooth((v-.23)/.77))*smooth((v-.07)/.78)*smooth((.268-u)/.103)
    d+=18*g(u-.294,.081)*g(v-.87,.19)
    d-=11*g(u-.11,.071)*g(v-.73,.26)
    d+=5.6*g(u-.46,.11)*g(v-.54,.18)
    return x,y,d
bake(fringe,arcfront)
curve=xyz(fringe).reshape(73,177,3)
seam=curve[0].copy()
p=np.array(guide['both_side_hair_limits'])
ys=(p[:,0]-334)/.777
radius=smoothseries((p[:,1]-142+594-p[:,2])*.5/.777-270,3)
# The temple returns behind the helix and tapers back into the bottom edge.
t=np.linspace(0,1,25)[1:]
xx=seam[-1,0]-39*(1-np.cos(t*pi/2))**.85-4*g(t-.43,.22)
yy=seam[-1,1]+(223-seam[-1,1])*t
dd=seam[-1,2]-61*smooth(t/.60)-8*smooth((t-.50)*2)
seam=np.vstack([seam,np.c_[xx,yy,dd]])
# Longitudes bend from the front tangent strip to the rear centre line.
V=117;N=len(seam)
u,v=np.meshgrid(np.arange(N),np.linspace(0,1,V))
sx,sy,sd=seam.T[:,None,:]
t=v*pi/2
k=np.cos(t);l=np.sin(t)
cx=-44
ycut=-71.
y=sy+np.maximum(ycut-sy,0)*(1-k)
# Prevent two hard corners behind the part. Round the crown cross-section.
def soften(a):
    for i in range(70):
        a[:,1:-1]+=.29*smooth((v[:,1:-1]-.025)/.5)*(a[:,:-2]+a[:,2:]-2*a[:,1:-1])
    return a
x=cx+(sx-cx)*k
x=soften(x);y=soften(y)
x+=3*g(u-134,43)*np.sin(v*pi)**2
y+=2.5*l**2*smooth((sy-146)/70)
# Depth sampled independently from both side guides. Transition to a curved dome near the part.
rho=np.interp(y,ys,radius)
rho=.78*rho+.22*(350-24*g(y-235,97))
d=sd*(1-l)-rho*l
d=soften(d)
# Bring the high crown toward the rounded upper silhouette in the side reference.
d-=37*g(y+262,130)*smooth((42-d)/250)
d-=5*g(y+40,170)*smooth((-d)/235)
# Hide the join under an extremely short return on the fringe and clear the ear.
d[0]=sd+4.5
x[0]=sx+(cx-sx)*.017;y[0]=sy+np.maximum(ycut-sy,0)*.016
d-=14*g(u-192,14)*g(v,.10)
y+=2.5*np.sin(v*pi)*g(u,9)
x+=8*g(u-199,8)*np.sin(v*pi)
# Move the bottom 20 units around a soft bevel.
x+=6*g(u,3.8)*smooth(v/.14)*k
x-=7*g(u-200,2.8)*smooth(v/.20)*k
verts=np.stack([x,y,d],axis=-1)
# Close the crown pole and zipper the centre-back profile with a smooth mirror on both sides.
ix=34;jx=166
assert N==ix+jx+1
# Share a single interpolated spine, from nape to crown.
ytarget=np.full(N,-71.)
lower=(seam[:ix+1,1]-seam[ix,1])/(seam[0,1]-seam[ix,1])
ytarget[:ix+1]=-71+303*lower
ytarget[jx:]=ytarget[:ix+1][::-1]
wfinal=smooth((v-.51)/.49)
y+=(ytarget-y[-1])*wfinal
x[-1]=-44
dend=-(.78*np.interp(ytarget,ys,radius)+.22*(350-24*g(ytarget-235,97)))-5*g(ytarget+40,170)-37*g(ytarget+262,130)
d+=(dend-d[-1])*wfinal
# Roll the lower edge inwards, without widening the lower silhouette.
weight=smooth((y-182)/56)
x+=(-44-x)*.045*weight
d+=smooth((-d)/185)*weight*11
d+=3*g(u-194,6)*smooth((y-176)/40)*k
# Ease the lower bevel gradually into the tangent.
d+=.018*np.maximum(0,y-203)**1.94*smooth((-d)/235)
y-=6*g(u-200,2)*g(v,.125)+3*g(u,3)*g(v,.16)
d+=3.3*g(u-197,6)*g(v,.24)
y+=4*g(y-222,36)*g(v-.60,.25)
d+=5*g(u-176,4)*g(v,.26)
y+=6*g(u-176,7)*g(v,.23) 
x+=7*g(u-180,10)*g(v,.25)
# Round the shoulder of the rear dome and soften the vertical ridge.
y-=17*g(y+305,106)*smooth((-d-56)/176)-8*g(d+92,60)*g(y+328,74)
d+=4*g(y+121,57)*smooth((-d-140)/140)
x-=6*g(y+91,55)*smooth((x-170)/55)*smooth((-d)/77)
# Build smooth hair flow aligned with the vertical fall at the nape.
grad=np.arctan2((x+44)/303,(34-d)/368)
# Comb strokes toward the crown as one flow, easing them through the tangent strip.
sweep=smooth((-y-20)/380)
phi=np.arctan2((x+44)/298, (.66+(.34*sweep))*(70-d)/368)
width=phi*132+.70*np.sin(phi*5.6+y*.008)+.21*np.sin(phi*11+y*.015)
flow=np.stack([width,y/72-.004*d,sweep*1.8],axis=-1)
tonefield=(((np.maximum(0,-y-64)/321)**2+np.clip((x+44)/298,-1,1)**2)**.5)
color=np.zeros(x.shape+(3,))+[52.,38.,32.]
color+=tone(g(y+189-26*np.sin(grad*1.88)-9*np.sin(2.3*grad+.6),47),51,47,44)
color+=tone(g(y+172-18*np.sin(grad*2.6),96),12,10,9)
color+=tone(g(y-99,116),-8,-7,-5)+tone(g(y-230,14),-11,-9,-9)
color+=tone(np.sin(grad*24+y*.011)*2+np.sin(grad*53-y*.008)*1.3,1.,.87,.71)
color+=tone(g(u-104,3.2)*g(v,.26),-24,-19,-16)
color+=tone(g(u-112,4.5)*g(v,.27),13,11,10)
color+=tone(g(y+328,68)*g(d+97,111),8,7,6)
color+=tone(g(u-194,11)*g(v,.115),-14,-12,-9)
# Carry the original fringe's edge pigment across the tangent.
orig=attr(fringe)[:177]
edge=np.vstack([orig,np.repeat(orig[-1:],N-177,axis=0)])
mix=g(v,.121)[:,:,None]
color=color*(1-.85*mix)+edge[None,:,:]*mix*.85
M=b.data.meshes.new('13 | Combed crown and nape')
q=np.arange(V*N).reshape(V,N)
faces=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],axis=-1).reshape(-1,4)
M.from_pydata(world(np.stack([x,y,d],axis=-1)).reshape(-1,3).tolist(),[],faces.tolist())
M.update()
rear=b.data.objects.new('Bob | continuous crown to nape',M)
fringe.users_collection[0].objects.link(rear);rear.parent=h
m=fringe.data.materials[0].copy();m.name='13 | Combed chestnut'
rear.data.materials.append(m)
r=next(n for n in m.node_tree.nodes if n.type=='MAP_RANGE');r.inputs[3].default_value=.50;r.inputs[4].default_value=1.50
paint(rear,color.reshape(-1,3))
field=M.attributes.new(name='Growth',type='FLOAT_VECTOR',domain='POINT')
field.data.foreach_set('vector',flow.astype('f').ravel())
# Weld the apex and orient normals. Close narrow T-junctions by welding the spine to a shared sample grid.
bm=bmesh.new();bm.from_mesh(M);bm.verts.ensure_lookup_table()
for i in range(ix,jx+1):
    bm.verts[(V-1)*N+i].co=world(np.array([-44,-71,d[-1,ix]]))
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5)
bm.to_mesh(M);bm.free();M.update()
M.polygons.foreach_set('use_smooth',np.ones(len(M.polygons),bool))
sub=rear.modifiers.new('Silhouette smoothing','SUBSURF');sub.levels=1;sub.render_levels=1
th=rear.modifiers.new('Hem depth','SOLIDIFY');th.thickness=.047;th.offset=-1.
bv=rear.modifiers.new('Soft inward roll','BEVEL');bv.width=.026;bv.segments=4;bv.angle_limit=.75
