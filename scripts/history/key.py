"""Append a four-second, continuous character study after the existing live-action camera track."""
S.render.use_persistent_data=False
S.name='Doubao 11 | Sculpt and motion'
S.render.fps=30;S.render.fps_base=1;S.frame_start=1;S.frame_end=820
S.render.filepath='//renders/doubao-v11-'
S.render.resolution_x=1440;S.render.resolution_y=1080
S.cycles.samples=16
for i in range(683):
    drive(*values(i),frame=i+1)
def setpose(i,ang,cb,cl,g,sm):
    yaw,roll,pitch=ang
    head.rotation_euler=Euler(tuple(map(D,(pitch,roll,yaw))),'ZXY')
    head.location=((42-114*sin(D(yaw)))/U,0,(49+cl)/U)
    body.rotation_euler=Euler((D(pitch*.14),D((roll-7.05)*.4),D(cb*.50)),'ZXY')
    body.location=head.location+head.rotation_euler.to_matrix()@Vector((-.076,0,-.674))-body.rotation_euler.to_matrix()@Vector((.0,0,-.674))-Vector((.112,0,0))
    cam.data.ortho_scale=1365.333333/U
    smile.value=sm
    for ob,attrs in [(head,['location','rotation_euler']),(body,['location','rotation_euler']),(cam.data,['ortho_scale']),(smile,['value'])]:
        for attr in attrs:ob.keyframe_insert(data_path=attr,frame=i)
    drive(g,0,sm,i)
def track(t,keys):
    i=max(0,min(len(keys)-2,bisect_right([p[0] for p in keys],t)-1))
    a,x=keys[i];b1,y=keys[i+1]
    v=sat((t-a)/(b1-a))
    return x+(y-x)*(.5-.5*cos(pi*v))
for j in range(120):
    yawcurve=[(0,0),(5,0),(31,-23),(39,-23),(78,24),(84,24),(116,0),(119,0)]
    yaw=track(j,yawcurve)
    roll=track(j,[(0,7.05),(6,7.05),(33,1.8),(46,3.8),(78,-6.5),(92,-6.3),(114,7.05),(119,7.05)])
    pitch=track(j,[(0,0),(27,3.7),(42,3.0),(55,6.8),(76,-1.5),(86,-1.8),(113,0),(119,0)])
    glance=track(j,[(0,0),(3,0),(10,7),(24,4),(36,2),(44,-6.6),(61,-3),(71,-1),(84,2),(94,5),(110,0)])
    lift=track(j,[(0,0),(32,4),(53,-1),(78,5),(117,0)])
    sm=track(j,[(0,0),(24,.18),(43,.24),(68,.11),(83,.26),(102,.64),(119,0)])
    setpose(j+701,(yaw,roll,pitch),track(j-3,yawcurve),lift,glance,sm)
for f,n in [(701,'Portrait'),(732,'Left'),(779,'Right'),(803,'Smile')]:S.timeline_markers.new(n,frame=f)
S.frame_set(701)
S.use_preview_range=True;S.frame_preview_end=820;S.frame_preview_start=701
for c in b.data.collections:
    if c.name.startswith('02 '):c.name='02    Face  |  cheek planes and bridge'
    if c.name.startswith('03 ') and not c.objects:b.data.collections.remove(c)
for screen in b.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.overlay.show_overlays=False;v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=8
            v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
for o in list(b.context.selected_objects):o.select_set(False)
head.select_set(True);b.context.view_layer.objects.active=head
for name in ('head.py','key.py','strands.py','fit.py'):
    b.data.texts.new(name).write((P/'scripts/sculpt11'/name).read_text())
b.data.texts.new('Read me').write("""DOUBAO 11   /   Studio study
F12 renders the active pose. The solid viewport shows the base colors. Use rendered mode for the face tones and iris fibres.
Play frames 701 to 820 to see the studio turn. Disable the preview range to inspect the 683 camera and pose keys from the earlier edit. Frame 647 is the close-up.
The head, lashes, brow arches, irises, pupils, catchlights, lips and hands are mesh objects. Eyelashes switch at blinks. The two iris direction shape keys follow the gaze. No bitmap maps or external images are used.
The supplied avatar guided the design. Angles outside the portrait are an interpretation. This file contains the actor and studio only. The production scripts use the previous rig as a starting point. Opening or rendering this file needs no external assets.""")
b.ops.wm.save_as_mainfile(filepath=str(P/'model/doubao-v11.blend'),compress=True)
