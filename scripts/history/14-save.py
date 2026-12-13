dest=P/'model/doubao-v14.blend'
if dest.exists():raise FileExistsError(dest)
for scene in b.data.scenes:
    scene.name=scene.name.replace('V13','V14')
    scene.render.filepath=scene.render.filepath.replace('v13','v14')
S.frame_set(919)
S.timeline_markers.new('Ear | three quarter',frame=925)
for f in ['form.py','save.py']:
    b.data.texts.new('14 | '+f).write((C/f).read_text())
note=b.data.texts['Read me'];note.clear()
note.write("""DOUBAO 14   /   Ear study
Open at the three-quarter view on frame 919. Frame 937 is the profile. 901 is head on. Space plays the whole turntable. Render with F12.
Use the top right scene list to access the original motion and the 3072 portrait.
The ear is a closed mesh named Ear | tucked side. It has a sculpted helix, shallow bowl, tragus and lobe. The temple is tucked around it.
The head mesh, facial controls, cameras, lights, movement, and the materials of other objects are retained from V13.
The supplied avatar sets the front proportions. The original side and ear references are interpretations from the multiview study. No bitmap textures are used.
The earlier setup scripts are retained in Text blocks for reference. No startup script is required.
""")
b.context.view_layer.update()
assert S.frame_current==919 and S.use_preview_range
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
