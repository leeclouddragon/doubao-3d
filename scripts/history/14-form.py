"""Build a closed stylised pinna and seat it behind the cheek. Units are in 255ths of a scene unit."""
import numpy as np,bpy as b,bmesh, math,json,sys
from pathlib import Path
P=Path.cwd();C=P/'scripts/ear14';W=P/'work/ear14';R=P/'review/ear14'
S=b.context.scene;obj=b.data.objects;h=obj['Head | turn and tilt']
ear=obj['Ear | tucked side'];hair=obj['Bob | continuous crown to nape']
def bell(t,w):return np.exp(-np.square(t/w))
def ease(t):
    a=np.clip(t,0,1)
    return a*a*(3-2*a)
def color(z,*rgb):return z[...,None]*np.asarray(rgb)
def linearize(a):return (((np.clip(a,0,255)/255+.055)/1.055)**2.4)
def make():
    mat=ear.data.materials[0]
    old=ear.data
    N,M=136,92
    a,t=np.meshgrid(np.linspace(-math.pi/2,math.pi/2,M+1)[1:-1],np.linspace(0,2*math.pi,N,endpoint=False),indexing='ij')
    a=np.r_[-math.pi/2,a.ravel(),math.pi/2]
    t=np.r_[0,t.ravel(),0]
    s=np.sin(a);c=np.cos(a);out=np.cos(t);along=np.sin(t)
    y=40.8+64*s
    center=215.4-9.65*s-11.1*s*s
    radius=64.3+3*s-4.8*s*s
    x=center+radius*c*out
    q=24-14*s-2*s*s+(55.5*along+19.5*out)*c
    # q positive toward the back. A soft sweep from the upper helix into the lobe.
    q+=c*(1.2-2.2*s)*along
    # Slightly fuller lower ear. Blend the insertion back into the side of the head.
    q+=ease((y-36)/62)*(9*c-3.2)
    q-=10*bell(q+30,27)*bell(y-44,45)*ease((-along+.18)/.7)
    q-=4*bell(q-78,31)*ease((y-31)/50)
    q-=2.5*bell(q-24,52)*bell(y-46,31)*ease((out-.09)/.65)
    # Variable depth across the scapha, small tragus and concha. The lobe stays full.
    skin=ease((out+.09)/.45)*ease(c/.4)
    hu=(q-22+6*(y-36)/46)/34;hv=(y-36)/38
    r=(hu**2+hv**2)**.5
    opening=ease((q+19)/29)*ease((81-y)/32)
    inside=bell(r,.84)*opening
    fold=bell(r-.79,.27)*opening*(.37+.63*ease((57-y)/35))
    ridge=bell(r-1.15,.34)*ease((q+20)/38)*ease((86-y)/45)
    tragus=bell(q+8,14)*bell(y-42,14)
    scoop=bell(q-6,10)*bell(y-47,12)
    under=bell(q+5,16)*bell(y-58,7)
    x+=skin*(-12*inside-3.0*fold+2.25*ridge+4.8*tragus-2.4*scoop-1.2*under)
    # Curve the root into the cheek.
    x-=4.0*bell(q+22,13)*ease((y-43)/28)*skin
    # Ease the anterior root into the side plane on both sides of the tragus.
    join=ease((-q-3)/35)*ease((out+.6)/.8)*ease((y+10)/34)*ease((98-y)/26)
    cheek=217-.00197*(y+11)**2-.001*(q+7)**2
    x+=((cheek-2+.035*(q+40)**2)-x)*join
    q+=1.7*bell(q+23,15)*bell(y-66,14)*skin
    # Sweep back over the insertion, then taper the lower edge into the lobe.
    x-=4.3*ease((y-71)/29)*bell(q+10,23)
    x+=1.2*ease((x-244)/30)*bell(y-72,19)
    q-=5.1*bell(y-31,47)*ease((q+6)/69)
    q+=2.2*bell(y-85,16)*ease((-q+14)/47)
    x+=1.35*tragus*skin-1.15*scoop*skin

    # Bright upper roll, warm shell, soft shade below the inner rim. Keep the rear flat in color.
    col=np.broadcast_to([249.,202.,185.],(len(a),3)).copy()
    col+=color(ease((y-53)/56),-10,-13,-13)
    col+=color(ease((17-y)/40),4,5,5)
    col+=color((inside*skin),-3,-11,-10)
    col+=color(fold*skin,-16,-26,-25)
    col+=color(ridge*skin,4.0,5.0,4.5)
    col+=color(scoop*skin,-11,-22,-20)
    col+=color(under*skin,-3,-9,-8)
    col+=color(tragus*skin,4.0,3.0,3.2)
    col+=color(bell(q+6,9)*bell(y-50,8)*skin,-1,-3,-3)
    col+=color(bell(q-9,20)*bell(y-67,11)*skin,4,6,6)
    col+=color(bell(y-74,17)*bell(q-13,33)*skin,6.2,7.5,6.8)
    col+=color(bell(r-.75,.19)*skin*opening*ease((37-y)/25),-7,-8,-7)
    col+=color(bell(q-18,24)*bell(y-48,23)*skin,5,9,9)
    col+=color(bell(q+8,14)*bell(y-56,9)*skin,-6,-9,-8)
    root=bell(q+38,22)*ease((250-x)/37)
    col+=color(root,-32,-45,-41)
    col+=color(bell(q+21,18)*bell(y-78,25)*skin,-9,-11,-9)
    col+=color(bell(y-63,34)*ease((216-x)/8)*ease((-q-21)/14),-3,-5,-5)
    col+=color(bell(y-72,31)*ease((222-x)/16)*ease((-q-17)/15),-12,-13,-13)
    col+=color(bell(y+16,20)*ease((264-x)/30),-13,-23,-23)
    col+=color(ease((-out+.02)/.6)*ease((235-x)/24),-14,-20,-20)
    mat.name='14 | Warm peach auricle'
    mix=next(n for n in mat.node_tree.nodes if n.type=='MIX_SHADER')
    mix.inputs[0].default_value=.435
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Roughness'].default_value=.73
    shader.inputs['Specular IOR Level'].default_value=.28
    me=b.data.meshes.new('14 | Helix, bowl and lobe')
    pts=np.c_[x,q,-y]/255
    faces=[]
    for i in range(M-2):
        for j in range(N):
            k=1+i*N+j;l=1+i*N+(j+1)%N
            faces.append((k,k+N,l+N,l))
    last=len(pts)-1
    for j in range(N):
        i=1+j;k=1+(j+1)%N
        faces.append((0,i,k));faces.append((last,k+(M-2)*N,i+(M-2)*N))
    me.from_pydata(pts.tolist(),[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.to_mesh(me);bm.free()
    attr=me.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.c_[linearize(col),np.ones(len(a))].astype('f').ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool));me.update()
    me.materials.append(mat);ear.data=me
    assert old.users==0
    b.data.meshes.remove(old)
    ear.modifiers[0].levels=1;ear.modifiers[0].render_levels=1
    ear['Construction']='Single closed surface. Upper roll, concha, tragus, rounded attached lobe.'
    # Keep the temple in a single sweep over the ear.
    for o in [hair,obj['Parted bob | swept fringe']]:
        v=np.zeros(len(o.data.vertices)*3,dtype='f')
        o.data.vertices.foreach_get('co',v)
        x,q,z=(v.reshape(-1,3)*255).T;y=-z
        if o==hair:
            # Slope the return behind the rim. Preserve the hidden overlap at the front.
            w=bell(y+8,34)*bell(q+7,44)*ease((x-166)/44)
            x-=13*w
            q-=14*w*ease((43-y)/44)
            z+=3*bell(y+3,22)*w
        else:
            idx=np.arange(len(x));u=idx%177; t=(idx//177)/72
            # Define the sweep of the edge with a cubic taper into the sideburn.
            w=ease((u-159)/17)**2
            ed=np.stack([x,q,y],axis=-1).reshape(73,177,3)[:,-1]
            xx=236.4-14*t**1.24-4*t**4-1.4*np.sin(t*math.pi)
            qq=-7-35*t**1.1
            yy=-25+14*t+43*t**2+15.5*np.sin(t**.74*math.pi)
            x+=w*(xx-ed[idx//177,0])
            q+=w*(qq-ed[idx//177,1])
            z-=w*(yy-ed[idx//177,2])
            x+=1.7*ease((u-166)/10)*bell(t-.82,.19)
        o.data.vertices.foreach_set('co',(np.c_[x,q,z]/255).astype('f').ravel());o.data.update()
    b.context.view_layer.update()
def render_setup(s):
    pref=b.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='METAL';pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='METAL'
    s.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
    s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
    s.render.image_settings.compression=15;s.render.resolution_percentage=100
def test(label,frames,n=440,scale=208):
    render_setup(S)
    S.camera.data.animation_data_clear();S.camera.animation_data_clear()
    S.render.resolution_x=S.render.resolution_y=n
    S.camera.data.ortho_scale=scale/255;S.cycles.samples=6
    for k in frames:
        f=901+k if k!=701 else 701
        S.frame_set(f)
        pos=h.matrix_world@Vector((233/255,23/255,-40/255))
        S.camera.location.x=pos.x;S.camera.location.z=pos.z
        S.render.filepath=str(W/f'{label}-{k:03d}.png')
        b.ops.render.render(write_still=True)
from mathutils import Vector
if __name__=='__main__' and Path(__file__).stem=='form':
    args=sys.argv[sys.argv.index('--')+1:]
    if args[0]!='prior':make()
    if args[0]=='save':exec(compile((C/'save.py').read_text(),'save.py','exec'))
    else:test(args[0],[int(s) for s in args[1:]])
