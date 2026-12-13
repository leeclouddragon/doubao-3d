"""Keep the animated scene intact and provide an editable, independent square portrait camera."""
from pathlib import Path
import bpy as b,json
P=Path.cwd();W=P/'work/fit12'
main=b.context.scene
main.frame_set(701)
study=main.copy();study.use_fake_user=True
study.name='Portrait | 3072'
cam=main.camera.copy();cam.data=main.camera.data.copy()
cam.name='Portrait camera | reference framing'
cam.animation_data_clear();cam.data.animation_data_clear()
study.collection.objects.link(cam)
study.camera=cam
study.use_preview_range=False;study.frame_start=study.frame_end=701
study.frame_set(701)
cam.data.ortho_scale=1024/255
study.cycles.samples=18
study.render.resolution_x=study.render.resolution_y=3072
study.render.resolution_percentage=100
study.render.filepath='//renders/portrait-'
main.frame_set(701)
assert b.context.scene==main and study.camera!=main.camera and study.camera.data!=main.camera.data
assert main.render.resolution_x==1440 and main.render.resolution_y==1080
note=b.data.texts['Read me']
note.clear()
note.write("""DOUBAO   /   12
Choose the scene in the top right. The model, controls, and lights are shared.
Doubao 12 | Contour study    Play the 4 second turn on frames 701 to 820.
Portrait | 3072              Press F12 to render the reference portrait composition.
The solid viewport shows simplified colors. Use the rendered view for hair, pigments and reflections.
Disable preview range on the turn scene for the original edit keys, frames 1 to 683. Try 647 for a close-up, 416 for a blink.
The face and individual features use only mesh objects, shape keys, vertex pigments and procedural materials.
The hair curves on the scarf and coat can be switched off for viewport work. Blink pigment follows the closed lashes.
The source image was measured for a single view. Depth, side and rear surfaces are inferred. No external assets are needed.
Text blocks beginning with 12 document the fitting and rig changes relative to the V11 model.
""")
b.data.texts.new('12 | studio.py').write(Path(__file__).read_text())
b.ops.wm.save_as_mainfile(filepath=str(W/'studio.blend'),compress=True)
b.ops.wm.open_mainfile(filepath=str(W/'studio.blend'),load_ui=False)
active=b.context.scene;study=b.data.scenes['Portrait | 3072']
assert active.name.startswith('Doubao 12') and active.camera!=study.camera
assert len(b.data.libraries)==0 and not any(i.type not in ('RENDER_RESULT','COMPOSITING') for i in b.data.images)
head='Head | sculpted nose, cheeks and chin'
assert active.objects[head]==study.objects[head]
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='METAL';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='METAL'
study.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
study.render.filepath=str(W/'studio-print.png')
study.frame_set(701)
b.ops.render.render(scene=study.name,write_still=True)
