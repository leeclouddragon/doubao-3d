"""Fit editable model surfaces in head and shoulder coordinates. Keep front details registered."""
from pathlib import Path
from math import pi,sin,cos
import bpy as b,numpy as np,sys,json,math
P=Path.cwd();W=P/'work/fit12';C=P/'scripts/fit12'
S=b.context.scene
S.frame_set(701);b.context.view_layer.update()
U=255.
obj=b.data.objects
head=obj['Head | sculpted nose, cheeks and chin']
bang=obj['Parted bob | swept fringe']
fields=json.loads((P/'records/volume-fits-v12.json').read_text())
def proj(o):
    M=np.array(o.matrix_world);M[:3,:]*=U
    M[1,:]*=-1;M[2,:]*=-1;M[0,3]+=512;M[2,3]+=512
    return M[[0,2,1,3],:]
def points(data):
    q=np.empty(3*len(data),dtype=np.float32)
    data.foreach_get('co',q)
    return q.reshape(-1,3)
def bake(o,fn):
    mesh=o.data;M=proj(o)
    org=points(mesh.vertices)
    layout=org@M[:3,:3].T+M[:3,3]
    result=fn(*layout.T.copy())
    delta=(np.stack(result,axis=1)-layout)@np.linalg.inv(M[:3,:3]).T
    if not np.isfinite(delta).all():raise ValueError(o.name)
    def save(data,pts):
        data.foreach_set('co',np.asarray(pts+delta,dtype=np.float32).ravel())
    if mesh.shape_keys:
        for key in mesh.shape_keys.key_blocks:save(key.data,points(key.data))
    save(mesh.vertices,org);mesh.update()
def smooth(x):
    v=np.clip(x,0,1);return v*v*(3-2*v)
def g(x,w):return np.exp(-(x/w)**2)
def warp(x,y,controls):
    # Gaussian radial basis functions. Additional supports never alter the centre of the face.
    x0,y0,dx,dy,r=np.array(controls).T
    def basis(x,y):
        return np.exp(-((x[:,None]-x0)**2+(y[:,None]-y0)**2)/(r**2))
    w=np.linalg.solve(basis(x0,y0)+np.eye(len(r))*.012,np.stack([dx,dy],axis=1))
    return np.concatenate([basis(x[j:j+2400],y[j:j+2400])@w for j in range(0,len(x),2400)]).T
def cheek(x,y,d):
    dx,dy=warp(x,y,fields['head'])
    # Carry the arc over the sides while leaving the central features and sclera beds untouched.
    k=1-smooth((d-123)/49)*smooth((657-y)/41)
    tip=g(x-545,54)*g(y-673,27)
    da=2.5*tip-1.3*g(x-391,41)*g(y-592,54)
    return x+dx*k,y+dy*k,d+da
def helix(x,y,d):
    dx,dy=warp(x,y,fields['ear'])
    return x+dx,y+dy,d-2.8*g(x-782,24)*g(y-521,26)
def crown(x,y,d):
    dx,dy=warp(x,y,fields['bang'])
    return x+dx,y+dy,d+1.8*g(x-477,123)*g(y-217,71)
def back(x,y,d):
    # Lengthen the tucked-under ends. Avoid squaring off both nape corners.
    w=smooth((y-501)/164)
    y1=y+w*(29.7+2.5*g(x-396,80)-3.1*g(x-718,7)-5*g(x-300,38))
    x1=x+w*(2.7+2.9*g(y-576,36))*smooth((x-586)/86)
    return x1,y1,d
def scarf(x,y,d):
    w=smooth((865-y)/258)
    k=smooth((d-5)/115)
    f=1-.069*smooth((860-y)/176)
    X=(x-484)*f+504+.012*(y-735)
    Y=y+15+27*w+5*g(x-405,60)*g(y-704,69)-5*g(x-662,70)*g(y-741,64)
    return X,Y,d+6*k
def tails(x,y,d):
    high=smooth((1130-y)/219)
    return 487+(x-487)*(1+.056*high)+21*high+high*.15*(y-857),y+14*high,d-6
def coat(x,y,d):
    return 510+(x-486)*.933,y-25+7*g(x-556,150),d
def neckline(x,y,d):
    return 506+(x-487)*.865,y+11,d+12
bake(head,cheek);bake(obj['Ear | tucked side'],helix)
for o in (bang,obj['Crown | lower bevel'],obj['Crown | continuation']):bake(o,crown)
for name in ('Bob | round back and undercut','Nape | inset hair'):bake(obj[name],back)
for name in ('Crisscross | front','Fold | underneath'):bake(obj[name],scarf)
for name in ('Tucked scarf ends','Tucked scarf ends.001'):bake(obj[name],tails)
bake(obj['Peacoat'],coat);bake(obj['Turned collar'],neckline);bake(obj['Neck'],neckline)
if (C/'refine.py').exists():exec(compile((C/'refine.py').read_text(),'refine.py','exec'))
if (C/'finish.py').exists():exec(compile((C/'finish.py').read_text(),'finish.py','exec'))
exec(compile((C/'yarn.py').read_text(),'yarn.py','exec'))
args=sys.argv[sys.argv.index('--')+1:]
S.name='Doubao 12 | Contour study'
S.render.filepath='//renders/doubao-v12-'
S.use_preview_range=True;S.frame_preview_end=820;S.frame_preview_start=701;S.frame_set(701)
S.cycles.samples=18
if args[0]=='save':
    for name in ('shape.py','refine.py','finish.py','yarn.py','constraints.py','contour.py'):
        if (C/name).exists():b.data.texts.new('12 | '+name).write((C/name).read_text())
    for name in ('volume-fits-v12.json','face-curves-v12.json'):
        b.data.texts.new(name).write((P/'records'/name).read_text())
    b.data.texts['Read me'].clear()
    b.data.texts['Read me'].write("""Doubao 12 | Independent geometry, portrait contour study
The source portrait is only a measurement reference. All materials render without image files.
F12 renders the current pose. The studio turn uses preview frames 701 to 820. Disable the preview range for keys 1 to 683.
The 12 scripts describe fitting the V11 mesh. Older texts document that baseline. The reference curves are in a 1024-unit square.
""")
    b.ops.wm.save_as_mainfile(filepath=str(P/'model/doubao-v12.blend'),compress=True)
else:
    pref=b.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='METAL';pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='METAL'
    S.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
    S.cycles.samples=9;S.render.use_persistent_data=True;S.render.resolution_percentage=100
    for f in args[1:]:
        if f.startswith('sq'):
            S.camera.data.animation_data_clear()
            S.camera.data.ortho_scale=1024/U
            S.render.resolution_x=S.render.resolution_y=int(f[2:])
            S.frame_set(701)
        else:S.frame_set(int(f))
        S.render.filepath=str(W/f'{args[0]}-{f}.png')
        b.ops.render.render(write_still=True)
