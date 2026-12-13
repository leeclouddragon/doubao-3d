"""Use a second pigment layer on closed lids. Match the visibility keys of the physical lashes."""
import bpy as b, numpy as np, json,sys
from pathlib import Path
S=b.context.scene
P=Path.cwd();W=P/'work/fit12';obj=b.data.objects
S.frame_set(701)
b.context.view_layer.update()
o=obj['Head | sculpted nose, cheeks and chin']
attr=o.data.color_attributes['Paint']
dest=o.data.color_attributes.new(name='Blink pigment',type='FLOAT_COLOR',domain='POINT')
c=np.empty((len(attr.data),4),dtype='f')
attr.data.foreach_get('color',c.ravel())
rgb=(np.maximum(c[:,:3],.0001)**(1/2.4)*1.055-.055)*255
pts=np.empty((len(o.data.vertices),3),dtype='f');o.data.vertices.foreach_get('co',pts.ravel())
M=np.array(o.matrix_world)
p=(pts@M[:3,:3].T+M[:3,3])*255
x=512+p[:,0];y=512-p[:,2]
def g(x,w):return np.exp(-(x/w)**2)
def add(a,r,gr,bl):rgb[:]+=a[:,None]*np.array([r,gr,bl])[None,:]
for X,Y in [([357,376,392,423,448,475,493,504],[408,410,403,396,398,409,426,458]),([617,626,644,667,691,714,733,754],[479,457,439,429,428,435,451,458])]:
    dist=np.maximum(0,np.maximum(X[0]-x,x-X[-1]))
    gap=y-np.interp(x,X,Y)
    add(g(dist,5)*g(gap,9),18,26,26)
add(g(x-729,6.5)*g(y-474,18),51,57,54)
add(g(x-379,7)*g(y-435,17),23,28,29)
add(g(x-728,5)*g(y-482,15),47,50,49)
add(g(x-504,2.7)*g(y-464,7),65,74,74)
add(g(x-428,81)*g(y-438,17),-6,-10,-8)
add(g(x-676,67)*g(y-467,17),-5,-9,-7)
c[:,:3]=((np.clip(rgb,1,255)/255+.055)/1.055)**2.4
dest.data.foreach_set('color',c.ravel())
tree=o.data.materials[0].node_tree
node=next(n for n in tree.nodes if n.type=='VERTEX_COLOR' and n.layer_name=='Paint')
targets=[link.to_socket for link in node.outputs[0].links];assert targets
layer=tree.nodes.new('ShaderNodeVertexColor')
layer.layer_name='Blink pigment';layer.location=(-1370,710)
node.location=(-1370,424)
mix=tree.nodes.new('ShaderNodeMixRGB');mix.label='Open / closed lids';mix.location=(-964,545)
tree.links.new(node.outputs[0],mix.inputs[1]);tree.links.new(layer.outputs[0],mix.inputs[2])
for socket in targets:tree.links.new(mix.outputs[0],socket)
frames=json.loads((P/'review/sculpt11/motion.json').read_text())['closed_frames']
for f in sorted(set(j for i in frames for j in [i-1,i,i+1] if j>0)|{701,820}):
    mix.inputs[0].default_value=1. if f in frames else 0.
    mix.inputs[0].keyframe_insert(data_path='default_value',frame=f)
for f in [1,2,3,35,66,70,416,420,421,683,701,782,820]:
    S.frame_set(f)
    assert (mix.inputs[0].default_value>.5)==obj['Pupil | R'].hide_render==(f in frames)
S.frame_set(701)
b.data.texts.new('12 | blink.py').write(Path(__file__).read_text())
b.ops.wm.save_as_mainfile(filepath=str(W/'blink.blend'),compress=True)
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='METAL';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='METAL'
S.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
S.cycles.samples=11;S.render.resolution_percentage=100
for f in [416,647]:
    S.frame_set(f);S.render.filepath=str(W/f'blink-{f}.png');b.ops.render.render(write_still=True)
