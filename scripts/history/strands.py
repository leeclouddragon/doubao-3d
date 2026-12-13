"""Fiber flow follows the arc length across the shaped bang. No bitmap or image UV."""
def flow(ob,coords,contrast,bump=.061,dist=.0024):
    mesh=ob.data
    field=mesh.attributes.new(name='Growth',type='FLOAT_VECTOR',domain='POINT')
    field.data.foreach_set('vector',np.array(coords,dtype='f').ravel())
    tree=mesh.materials[0].node_tree
    ns,ln=tree.nodes,tree.links
    def add(ty,x,y):
        a=ns.new('ShaderNode'+ty);a.location=(x,y);return a
    att=add('Attribute',-1230,-250);att.attribute_name='Growth'
    noise=add('TexNoise',-1000,-210)
    noise.inputs['Scale'].default_value=1.0
    noise.inputs['Detail'].default_value=1.85
    noise.inputs['Roughness'].default_value=.56
    noise.inputs['Distortion'].default_value=.09
    ln.new(att.outputs['Vector'],noise.inputs['Vector'])
    val=add('MapRange',-760,-100)
    val.inputs[1].default_value=.195;val.inputs[2].default_value=.805
    val.inputs[3].default_value=1-contrast;val.inputs[4].default_value=1+contrast
    ln.new(noise.outputs[0],val.inputs[0])
    bs=ns['Principled BSDF']
    prev=bs.inputs['Base Color'].links[0].from_socket
    prev.node.location=(-750,196)
    multiply=add('MixRGB',-362,273);multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1.
    ln.new(prev,multiply.inputs[1]);ln.new(val.outputs[0],multiply.inputs[2])
    ln.new(multiply.outputs[0],bs.inputs['Base Color'])
    ln.new(multiply.outputs[0],next(n for n in ns if n.type=='EMISSION').inputs[0])
    if bump:
        bp=add('Bump',-357,-160);bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=dist
        ln.new(noise.outputs[0],bp.inputs['Height']);ln.new(bp.outputs[0],bs.inputs['Normal'])
def hair_detail():
    # Sweep temple to part. Allow each bunch to move gently along its tangent.
    coords=[]
    for i,pt in enumerate(bang.data.vertices):
        u=(i%177)/176;v=(i//177)/72
        arc=(1-cos(1.57*v))*.76+v*.24
        swing=(1-arc)*sin(8.1*u+arc*2.5)*.013+sin(5*v+21*u)*.0018
        width=arc+swing
        coords.append((width*110,u*9,2))
        d=(.53*sin(width*145+u*9)+.37*cos(width*89-u*5.8))*sin(pi*v)*(.35+.65*gauss(u,.4,.4))
        pt.co.y-=d/U
    flow(bang,coords,.52,.115,.004)
    # Extend the same combed pattern over the hidden surface at a reduced contrast.
    ob=b.data.objects['Crown | continuation']
    m=lacquer('11 | Chestnut return','352720',.63,.48,.128)
    paintmesh(ob,m,lambda i,x,y,d:mix(color('30231E'),color('443632'),.59*gauss((i//159)/56,.11,.13)))
    flow(ob,[((i//159)/56*158,(i%159)/158*9,2) for i in range(len(ob.data.vertices))],.38,.08)
    for o in (ob,bang):
        mod=o.modifiers.new('Curved ends','SUBSURF');mod.levels=1;mod.render_levels=1
def brows_detail(ob,side):
    data=[]
    for i in range(len(ob.data.vertices)):
        t=(i%40)/40*2*pi;v=(i//40)/96
        a=v*v*(3-2*v)
        data.append(((cos(t)-a*1.9+-1.9*gauss(a,.0,.212)+.32*sin(3*a+.3))*13.7,6.7*a,side*4.))
    flow(ob,data,.39,.125,.003)
def fabric():
    for name in ('Cashmere | cinnabar','Cashmere | shaded crimson'):
        m=b.data.materials[name];nodes=m.node_tree.nodes
        bs=nodes['Principled BSDF'];bs.inputs['Sheen Weight'].default_value=.31
        ramp=next(n for n in nodes if n.type=='VALTORGB').color_ramp
        for el in ramp.elements:el.color=(*(np.array(el.color[:3])*[1.28,1.09,.96]),1.)
        next(n for n in nodes if n.type=='TEX_NOISE').inputs['Scale'].default_value=122
    # Model a subtle depression and raised helix in the exposed ear.
    ear=b.data.objects['Ear | tucked side']
    for i,p in enumerate(ear.data.vertices):
        a=2*pi*((i%86)/86-.5);v=((i//86)/48-.5)*pi
        r=math.hypot(sin(a)*cos(v)+.04,sin(v))
        p.co.y+=(12*gauss(r,.17,.42)-6*gauss(r,.68,.15))*sat(cos(a)*2.8)/U
    ear.data.update()
