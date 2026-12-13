import bpy as b,numpy as np,sys,math
from mathutils import Matrix,Vector,Euler
from pathlib import Path
P=Path.cwd();W=P/'work/volume13';R=W/'renders';S=b.context.scene
S.frame_set(701);b.context.view_layer.update()
obj=b.data.objects
h=obj['Head | turn and tilt'];body=obj['Shoulders | follow through'];cam=S.camera
def gpu():
    pref=b.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='METAL';pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='METAL'
    S.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
    S.render.use_persistent_data=True
def pose(i):
    rot=Matrix.Rotation(math.radians(i),4,'Z')
    h.rotation_euler=(0.,0.,math.radians(i))
    h.location=(0.,0.,49/255)
    body.rotation_euler=(0.,0.,math.radians(i))
    body.location=h.location+rot@Vector((-.188,0,0))
def prepare(sz,samples):
    for d in [h,body,cam.data]: d.animation_data_clear()
    cam.data.ortho_scale=1024/255
    S.render.resolution_x=S.render.resolution_y=sz
    S.render.resolution_percentage=100
    S.cycles.samples=samples
    gpu()
def render_views(label,angles,sz=640,samples=4):
    prepare(sz,samples)
    for k in angles:
        pose(k);S.render.filepath=str(R/f'{label}_{k}.png')
        b.ops.render.render(write_still=True)
if __name__=='__main__' and Path(__file__).stem=='look':
    args=sys.argv[sys.argv.index('--')+1:]
    render_views(args[0],list(map(int,args[2:])),int(args[1]))
