"""Read the evaluated physical geometry to create the portable inspection viewport."""
from pathlib import Path
import bpy as b, json, gzip,struct
import numpy as np
P=Path(__file__).resolve().parents[1];w=P/'docs'
s=b.context.scene;s.frame_set(901)
for o in s.objects:
    if o.type=='MESH' and len(o.data.vertices)>3800:
        for mod in o.modifiers:
            if mod.type=='SUBSURF':mod.show_viewport=False
dg=b.context.evaluated_depsgraph_get()
pal={'Bob | continuous crown to nape':'362722','Turned collar':'252224','Peacoat':'252224','Neck':'C58B74','Bob | round back and undercut':'241B19','Tucked scarf ends':'991C12','Crisscross | front':'B5281D','Fold | underneath':'951C13','Nape | inset hair':'221915','Crown | lower bevel':'2B211D','Crown | continuation':'302520','Ear | hidden':'DB9E8D'}
parts=[];pos=[];col=[];nrm=[];triangles=[];edges=[];running=0
for o in s.objects:
    if o.type!='MESH' or o.name=='White wall' or o.hide_render:continue
    if not (o.parent and o.parent.name in ('Head | turn and tilt','Shoulders | follow through')):continue
    ob=o.evaluated_get(dg);me=ob.data
    mat=np.array(ob.matrix_world)
    nv=len(me.vertices)
    v=np.empty(nv*3,dtype='f');me.vertices.foreach_get('co',v)
    n=np.empty(nv*3,dtype='f');me.vertices.foreach_get('normal',n)
    n=n.reshape(-1,3)@np.linalg.inv(mat[:3,:3])
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1.e-9)
    world=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    if 'Paint' in me.color_attributes:
        attr=me.color_attributes['Paint']
        c=np.empty(nv*4,dtype='f');attr.data.foreach_get('color',c)
        c=np.clip((c.reshape(-1,4)[:,:3].clip(0,1)**(1/2.4)*1.055-.055)*255,0,255)
    else:
        h=pal.get(o.name.split('.')[0],'422E2B')
        c=np.tile([int(h[k:k+2],16) for k in (0,2,4)],(nv,1))
    me.calc_loop_triangles()
    idx=np.empty(len(me.loop_triangles)*3,dtype='i');me.loop_triangles.foreach_get('vertices',idx)
    seg=np.empty(len(me.edges)*2,dtype='i');me.edges.foreach_get('vertices',seg)
    pos.append(world);nrm.append(n);col.append(c);triangles.append(idx+running);edges.append(seg+running)
    parts.append((o.name,nv,len(idx)//3));running+=nv
v=np.vstack(pos);n=np.vstack(nrm);c=np.vstack(col)
tri=np.concatenate(triangles).astype('<u4');lines=np.concatenate(edges).astype('<u4')
buf=struct.pack('<4I',len(v),len(tri),len(lines),0)
buf+=np.round(v*4096).clip(-32766,32766).astype('<i2').tobytes()
buf+=np.round(n*127).astype('i1').tobytes()
buf+=np.round(c).astype('u1').tobytes()
buf+=tri.tobytes()+lines.tobytes()
(w/'mesh.gz').write_bytes(gzip.compress(buf,compresslevel=4,mtime=0))
(w/'geometry.json').write_text(json.dumps(dict(parts=parts,visible_vertices=len(v),triangles=len(tri)//3),indent=2))
print('Prepared',len(v),len(parts),v.min(axis=0),v.max(axis=0))
