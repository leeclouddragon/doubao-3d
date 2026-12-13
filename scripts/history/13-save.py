"""Store an independent actor and an extended keyed orbit. Do not modify the preceding model."""
target=P/'model/doubao-v13.blend'
if target.exists():raise FileExistsError(target)
# Keep the same frame range for the original performance. Add a full turn of the combined bust.
start=901;count=144
S.name='V13  转台 360°'
S.frame_end=start+count;S.use_preview_range=True;S.frame_preview_end=start+count-1;S.frame_preview_start=start
S.render.filepath='//renders/turn-v13-'
S.cycles.samples=16;S.cycles.preview_samples=8;S.cycles.use_preview_denoising=True
S.render.resolution_x=1440;S.render.resolution_y=1080;S.render.resolution_percentage=100
for i in range(count+1):
    angle=-360*i/count
    pose(angle)
    for o in [h,body]:
        o.keyframe_insert(data_path='location',frame=start+i)
        o.keyframe_insert(data_path='rotation_euler',frame=start+i)
    if i%18==0:
        S.timeline_markers.new(['Front','Left 45','Left 90','Rear quarter','Back','Rear quarter','Right 90','Right 45','Front'][i//18],frame=start+i)
S.frame_set(start)
portrait=b.data.scenes['Portrait | 3072'];portrait.name='V13  方形头像 3072'
portrait.frame_set(701);portrait.render.filepath='//renders/portrait-v13-'
motion=S.copy();motion.use_fake_user=True;motion.name='V13  原转头动作'
motion.frame_preview_start=701;motion.frame_preview_end=820;motion.frame_end=820
motion.frame_set(701);motion.render.filepath='//renders/motion-v13-'
S.frame_set(901)
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
        v.shading.type='MATERIAL';v.shading.use_scene_lights=True;v.shading.use_scene_world=True
        v.shading.use_scene_lights_render=True;v.shading.use_scene_world_render=True
        v.region_3d.view_camera_zoom=6
for file in ['look.py','profile.py','sculpt.py','bob.py','polish.py','save.py']:
    b.data.texts.new('13 | '+file).write((C/file).read_text())
for file in ['reference-sections-v13.json','face-offsets-v13.json']:
    b.data.texts.new(file).write((P/'records'/file).read_text())
note=b.data.texts['Read me'];note.clear()
note.write("""DOUBAO 13   /   Sculpt from multiple views
Use the top-right scene list to switch between turntable, original motion and square portrait.
Space plays the full orbit. Render with F12 for final materials. For speed use solid shading while scrubbing.
The 360 scene covers 901 to 1044. Front 901, profiles 937 and 1009, back 973. The original 701-820 turn and keys 1-683 remain on the same rig.
The square portrait uses the original tilted camera composition at 701.
The supplied frontal portrait is the identity anchor. AI-generated side and rear views informed depth only. No bitmap textures or image planes.
The new continuous crown and nape mesh replaces the hidden patchwork back. The scarf has separate front and rear folds with attached fibres.
Both original and inferred details are artist interpretations. The character is a bust. The head and shoulders turn together on the turntable.
Reconstruction notes and scripts are stored as text blocks, and the original files are in the adjacent project. No startup scripts are needed.
""")
b.context.view_layer.update()
assert not b.data.libraries and not [i for i in b.data.images if i.type not in ('RENDER_RESULT','COMPOSITING')]
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
