"""Short, curled staple fibres on the garment surfaces. Bind them to the same parent."""
def fuzz(o,count,length,seed):
    rng=np.random.default_rng(seed)
    mesh=o.evaluated_get(b.context.evaluated_depsgraph_get()).data
    mesh.calc_loop_triangles()
    triangles=np.empty(len(mesh.loop_triangles)*3,'i')
    mesh.loop_triangles.foreach_get('vertices',triangles)
    M=np.array(o.matrix_world)
    p=points(mesh.vertices)@M[:3,:3].T+M[:3,3]
    v=p[triangles.reshape(-1,3)]
    w=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    area=np.linalg.norm(w,axis=1)*(v.mean(1)[:,2]>-2.11)
    area*=np.where(v.mean(1)[:,1]<0,1,.15)
    i=rng.choice(len(v),size=count,p=area/area.sum())
    weights=rng.dirichlet([1,1,1],size=count)
    pt=np.sum(v[i]*weights[:,:,None],axis=1)
    def unit(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1)[:,None])
    N=unit(w[i])
    # Half loops straddle the surface even on meshes with reversed normals.
    N*=rng.choice([-1,1],size=(count,1))
    T=unit(np.cross(N,rng.normal(size=(count,3))))
    B=np.cross(N,T)
    s=np.linspace(0,1,10)[None,:,None]
    phi=rng.uniform(0,2*pi,(count,1,1))
    t=s*rng.uniform(5,11,(count,1,1))
    L=np.clip(rng.lognormal(-.15,.46,(count,1,1)),.34,2.35)*length/U
    pos=pt[:,None,:]+L*((s-.5+.107*np.cos(phi+t))*T[:,None,:]+.19*np.sin(phi+t)*B[:,None,:]+(.29*np.sin(pi*s)-.04+.062*np.cos(t))*N[:,None,:])
    radius=(.115/U)*(.1+.9*np.sin(pi*s)**.5)*rng.uniform(.55,1.55,(count,1,1))
    local=(pos-M[:3,3])@np.linalg.inv(M[:3,:3]).T
    data=b.data.hair_curves.new('Fibre | '+o.name)
    data.add_curves([10]*count)
    data.attributes['position'].data.foreach_set('vector',local.astype('f').ravel())
    attr=data.attributes.new('radius','FLOAT','POINT')
    attr.data.foreach_set('value',(radius/np.linalg.norm(M[:3,0])).astype('f').ravel())
    data.materials.append(o.data.materials[0])
    ob=b.data.objects.new(data.name,data)
    o.users_collection[0].objects.link(ob);ob.parent=o
    ob.visible_shadow=False
    ob.visible_diffuse=False
    ob.visible_glossy=False
    return ob
b.context.view_layer.update()
for seed,(part,n,l) in enumerate([('Fold | underneath',20000,11),('Crisscross | front',27500,11),('Tucked scarf ends',7600,10),('Tucked scarf ends.001',8100,10),('Peacoat',19000,8)]):
    fuzz(obj[part],n,l,seed+124)
