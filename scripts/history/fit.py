def smooth(v):
    x=v.clip(0,1);return x*x*(3-2*x)
def fit(data):
    vs=np.empty(len(data)*3,dtype='f')
    data.foreach_get('co',vs)
    x,y,z=vs.reshape(-1,3).T
    w=smooth((y+.23)/.52)*smooth((z+.16)/.74)
    t=smooth((z-.87)/.46)*smooth((y+.61)/.44)
    k=np.maximum(w,t)
    y-=.32*k;y-=.18*t
    x*=1-.17*k
    z-=.18*k
    data.foreach_set('co',vs)
for key in face.data.shape_keys.key_blocks:fit(key.data)
face.data.vertices.foreach_set('co',np.asarray([pt.co[:] for pt in face.data.shape_keys.key_blocks[0].data],dtype='f').ravel())
face.data.update()
coat=b.data.objects['Peacoat'];v=[];f=[]
for j in range(18):
    t=j*2*pi/18
    for i in range(84):
        a=i*2*pi/84
        x=(.535+.056*cos(t))*sin(a)
        y=.126+(.424+.049*cos(t))*cos(a)
        z=-1.261+.193*sin(t)-.12*(1-cos(a))
        v.append((x,y,z))
        H=(j+1)%18
        f.append((j*84+i,H*84+i,H*84+(i+1)%84,j*84+(i+1)%84))
me=b.data.meshes.new('Turned collar');me.from_pydata(v,[],f);me.update()
ob=b.data.objects.new('Turned collar',me);ob.parent=coat.parent
coat.users_collection[0].objects.link(ob)
ob.data.materials.append(coat.data.materials[0])
for p in me.polygons:p.use_smooth=True
