"""Paint broad, analytic pigments on the shaped features. No image or camera texture nodes."""
def stain(o,adjust):
    attr=o.data.color_attributes['Paint']
    col=np.empty(4*len(attr.data),dtype='f');attr.data.foreach_get('color',col)
    col=col.reshape(-1,4)
    v=points(o.data.vertices);M=proj(o);x,y,d=(v@M[:3,:3].T+M[:3,3]).T
    rgb=(np.maximum(col[:,:3],.0001)**(1/2.4)*1.055-.055)*255
    c=np.clip(adjust(x,y,d,rgb),1,255)
    col[:,:3]=((c/255+.055)/1.055)**2.4
    attr.data.foreach_set('color',col.ravel())
def rgbadd(t,r,g,b):
    return t[:,None]*np.asarray((r,g,b))[None,:]
def skin(x,y,d,c):
    # Narrow the fringe shadow and round the cheek planes. Offset the broad studio bounce.
    c+=rgbadd(g(x-457,76)*g(y-326,76),56,54,52)
    c+=rgbadd(g(x-423,58)*g(y-390,32),30,27,23)
    c+=rgbadd(g(x-368,39)*g(y-453,108),23,17,14)
    c+=rgbadd(g(x-420,62)*g(y-251,64),-30,-33,-32)
    c+=rgbadd(g(x-538,55)*g(y-264,38),11,19,20)
    c+=rgbadd(g(x-471,76)*g(y-494,45),3,-7,-5)
    c+=rgbadd(g(x-389,37)*g(y-548,73),20,11,8)
    c+=rgbadd(g(x-421,44)*g(y-587,42),6,3,1)
    c+=rgbadd(g(x-665,69)*g(y-554,32),17,2,1)
    c+=rgbadd(g(x-592,67)*g(y-517,50),-1,-1,3)
    c+=rgbadd(g(x-717,72)*g(y-337,84),-10,-16,-15)
    c+=rgbadd(g(x-615,83)*g(y-648,34),-1,-16,-20)
    c+=rgbadd(g(x-532,80)*g(y-684,17),9,-4,-10)
    c+=rgbadd(g(x-532,125)*g(y-552,121),3,1,4)
    c+=rgbadd(g(x-558,28)*g(y-553,8),8,-4,-10)
    c+=rgbadd(g(x-573,9)*g(y-531,15),-5,-6,-9)
    c+=rgbadd(g(x-552,12)*g(y-534,10),-2,-5,-7)
    c+=rgbadd(g(x-539,37)*g(y-622,11),6,-1,-3)
    return c
stain(head,skin)
def hair(x,y,d,c):
    n=np.arange(len(c));u=n%177/176;v=(n//177)/72
    c+=rgbadd(np.ones_like(x),-5,-7,-7)
    c+=rgbadd(g(v-.23,.085)*g(u-.28,.112),32,23,21)
    c+=rgbadd(g(v-.32,.065)*g(u-.29,.095),20,19,17)
    c+=rgbadd(g(v-.42,.114)*g(u-.35,.16),-12,-11,-9)
    c+=rgbadd(g(v-.58,.048)*g(u-.444,.20),15,13,10)
    c+=rgbadd(g(v-.90,.21)*g(u-.13,.18),14,10,8)
    c+=rgbadd(g(v-.64,.12)*g(u-.76,.14),9,8,7)
    c+=rgbadd(g(v-.24,.147)*g(u-.812,.068),36,34,33)
    c+=rgbadd(g(v-.07,.095)*g(u-.18,.093),34,32,31)
    c+=rgbadd(g(v-.16,.07)*g(u-.39,.151),11,11,9)
    c+=rgbadd(g(v-.36,.19)*g(u-.933,.119),-7,-5,-2)
    return c
stain(bang,hair)
stain(obj['Neck'],lambda x,y,d,c:c+rgbadd(g(y-675,60),-52,-59,-55)+rgbadd(g(x-562,49)*g(y-703,47),-29,-26,-22))
stain(obj['Ear | tucked side'],lambda x,y,d,c:c+rgbadd(g(x-772,39)*g(y-548,29),18,18,17))
for o in [obj['Brow | L'],obj['Brow | R']]:
    stain(o,lambda x,y,d,c:c+rgbadd(np.ones_like(x),-4,-9,-6))
for name in ('Cashmere | cinnabar','Cashmere | shaded crimson'):
    nodes=b.data.materials[name].node_tree.nodes
    ramp=next(n for n in nodes if n.type=='VALTORGB').color_ramp
    for e in ramp.elements:e.color=(*(np.array(e.color[:3])*[1.29,1.06,.94]),1.)
    bs=nodes['Principled BSDF']
    bs.inputs['Sheen Weight'].default_value=.35
# Faint fine variation in the actual material uses object-space coordinates.
def grain(o,scale,strength):
    m=o.data.materials[0]
    tree=m.node_tree;ns=tree.nodes;ln=tree.links
    bs=ns['Principled BSDF'];em=next(n for n in ns if n.type=='EMISSION')
    prev=em.inputs[0].links[0].from_socket;prev.node.location=(-985,300)
    def shader(t,x,y):
        a=ns.new('ShaderNode'+t);a.location=(x,y);return a
    coord=shader('TexCoord',-1180,-62)
    noise=shader('TexNoise',-920,-61)
    noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=1.7
    noise.inputs['Roughness'].default_value=.62;ln.new(coord.outputs['Object'],noise.inputs[0])
    ramp=shader('MapRange',-645,47)
    ramp.inputs[3].default_value=1-strength;ramp.inputs[4].default_value=1+strength
    ln.new(noise.outputs[0],ramp.inputs[0])
    mix=shader('MixRGB',-300,300);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    ln.new(prev,mix.inputs[1]);ln.new(ramp.outputs[0],mix.inputs[2])
    ln.new(mix.outputs[0],bs.inputs['Base Color']);ln.new(mix.outputs[0],em.inputs[0])
grain(head,89,.077)
def contact(x,y,d,c):
    # Curves for the broad forehead shadow, the brow shelf and the lip corners.
    arc=np.interp(x,[332,339,348,360,380,398,426,452,478,501,526,551,578,598,620],[589,520,448,398,350,327,300,276,260,246,233,224,220,220,222])
    up=g(y-arc,14)*smooth((x-367)/38)*smooth((629-x)/44)
    c+=rgbadd(up,-42,-53,-51)
    arcx=np.interp(y,[273,302,331,355,385,422,461,499,554,602],[455,424,393,377,365,353,345,341,338,342])
    c+=rgbadd(g(x-arcx,22)*g(y-415,125),-29,-28,-26)
    c+=rgbadd(g(x-458,68)*g(y-324,75),-12,-17,-15)
    c+=rgbadd(g(x-475,55)*g(y-281,29),-6,-8,-8)
    c+=rgbadd(g(x-384,43)*g(y-347,94),-13,-12,-9)
    c+=rgbadd(g(x-436,35)*g(y-527,23),-2,5,6)
    c+=rgbadd(g(x-543,12)*g(y-550,5),-6,-7,-9)
    c+=rgbadd(g(x-569,18)*g(y-550,6),1,2,-1)
    c+=rgbadd(g(x-581,7)*g(y-544,8),-8,-9,-8)
    c+=rgbadd(g(x-541,19)*g(y-539,6),-2,-5,-5)
    for X,Y in [([365,391,416,440,463,482,503,514],[365,359,356,356,358,363,369,374]),([639,655,677,695,720,742,762],[391,386,385,387,394,405,420])]:
        dist=np.maximum(0,np.maximum(X[0]-x,x-X[-1]))
        gap=y-np.interp(x,X,Y)
        c+=rgbadd(g(dist,6)*g(gap-8,10),-22,-26,-24)
    for X,Y in [([357,376,392,423,448,475,493,504],[408,410,403,396,398,409,426,458]),([617,626,644,667,691,714,733,754],[479,457,439,429,428,435,451,458])]:
        dist=np.maximum(0,np.maximum(X[0]-x,x-X[-1]))
        gap=y-np.interp(x,X,Y)
        c+=rgbadd(g(dist,5)*g(gap,9),-18,-26,-26)
    c+=rgbadd(g(x-729,6.5)*g(y-474,18),-51,-57,-54)
    c+=rgbadd(g(x-379,7)*g(y-435,17),-23,-28,-29)
    c+=rgbadd(g(x-538,28)*g(y-630,6),-2,-5,-4)
    return c
stain(head,contact)
for side in ('L','R'):
    def sclera(x,y,d,c):
        t=np.arange(len(x));v=(t//107)/42;u=(t%107)/106
        c+=rgbadd(g(v-.66,.32)*g(u-.28,.25),3,3,5)
        c+=rgbadd(g(v,.33)*g(u-.82,.30),-19,-20,-21)
        c+=rgbadd(g(u-.978,.108)*g(v-.51,.26),-42,-43,-45)
        return c
    stain(obj['Sclera | '+side],sclera)
    def ring(x,y,d,c):
        t=np.arange(len(x));v=(t//464)/40;a=(t%464)*2*pi/464
        c+=rgbadd(g(v-.883,.086)*g(a-1.65,1.35),10,7,7)
        c+=rgbadd(g(v-.69,.069)*g(a-1.57,1.67),-13,-10,-9)
        c+=rgbadd(g(v-.8,.126)*g(a-1.79,1.47)*(np.sin(84*a+v*5)+np.cos(37*a-v*5)+np.sin(119*a-5*v)),7,5,5)
        c+=rgbadd(g(v-.957,.045),-6,-6,-6)
        return c
    stain(obj['Iris | radial fibres | '+side],ring)
    def glass(x,y,d,c):
        xc,yc=(442,448) if side=='L' else (666,478)
        shine=1/(1+np.exp(10*(((x-xc-10)/17)**2+((y-yc+12)/16)**2-1)))
        c+=rgbadd(shine*(1 if side=='L' else .39),15,15,14)
        c+=rgbadd(g(x-xc,24)*g(y-yc-1,6.5),-7,-7,-6)
        return c
    stain(obj['Pupil | '+side],glass)
    def brown(x,y,d,c):
        t=np.arange(len(x));v=(t//40)/96;theta=t%40*2*pi/40
        c+=rgbadd(g(v,.15),21,21,17)
        c+=rgbadd(g(v-.33,.17),8,7,5)
        c+=rgbadd(g(np.sin(theta),.29)*g(v-.22,.48),11,12,9)
        return c
    stain(obj['Brow | '+side],brown)
    tree=obj['Brow | '+side].data.materials[0].node_tree
    ra=next(n for n in tree.nodes if n.type=='MAP_RANGE')
    ra.inputs[3].default_value=.26;ra.inputs[4].default_value=1.74
def lips(x,y,d,c):
    t=np.arange(len(x));u=(t%265)/264;v=(t//265)/36
    c+=rgbadd(g(v-.49,.37)*g(u-.51,.37),10,1,-4)
    c+=rgbadd(g(v-.21,.16)*g(u-.51,.21),4,7,6)
    c+=rgbadd(g(v-.53,.38)*g(abs(u-.5)-.366,.086),5,7,6)
    return c
stain(obj['Lower lip'],lips)
stain(obj['Upper lip | cupid bow'],lambda x,y,d,c:c+rgbadd(g(x-552,43)*g(y-590,10),5,-5,-8))
stain(obj['Mouth | fine separation'],lambda x,y,d,c:c+rgbadd(g(abs(x-548)-58,8),-22,-37,-35))
def planes(x,y,d,c):
    # The cheek rolls away from the key as it runs towards the jaw.
    edge=np.interp(y,[483,520,556,570,590,610,630,650,670,680,692],[320,325,337,346,361,379,401,432,469,491,543])
    spread=np.interp(y,[500,550,587,625,652,687],[19,24,33,37,40,52])
    w=g(x-edge,spread)*g(y-593,64)
    c+=rgbadd(w,-68,-78,-78)
    c+=rgbadd(g(x-401,67)*g(y-574,85),-9,-11,-11)
    c+=rgbadd(g(x-424,58)*g(y-612,31),-6,-8,-7)
    c+=rgbadd(g(x-466,47)*g(y-638,25),5,1,-3)
    c+=rgbadd(g(x-525,44)*g(y-669,29),9,4,1)
    c+=rgbadd(g(x-665,55)*g(y-642,27),-13,-13,-14)
    c+=rgbadd(g(x-754,22)*g(y-505,40),12,21,19)
    c+=rgbadd(g(x-473,55)*g(y-285,26),28,27,23)
    c+=rgbadd(g(x-460,30)*g(y-318,27),7,12,11)
    c+=rgbadd(g(x-389,35)*g(y-375,24),-23,-15,-15)
    c+=rgbadd(g(x-548,63)*g(y-378,55),-4,-11,-10)
    c+=rgbadd(g(x-548,20)*g(y-529,13),-1,7,6)
    c+=rgbadd(g(x-560,16)*g(y-546,5),5,3,0)
    c+=rgbadd(g(x-551,23)*g(y-549,4),14,13,8)
    c+=rgbadd(g(x-568,19)*g(y-552,3),-3,-6,-9)
    c+=rgbadd(g(x-573,9)*g(y-508,25),-4,-8,-10)
    c+=rgbadd(g(x-492,12)*g(y-587,4),-21,-28,-30)
    c+=rgbadd(g(x-604,11)*g(y-601,3),-25,-36,-34)
    c+=rgbadd(g(x-728,5)*g(y-482,15),-47,-50,-49)
    c+=rgbadd(g(x-504,2.7)*g(y-464,7),-65,-74,-74)
    return c
stain(head,planes)
stain(bang,lambda x,y,d,c:c+rgbadd(g(x-213,9)*g(y-475,162),34,33,32)+rgbadd(g(x-808,10)*g(y-318,117),38,38,39)+rgbadd(g(x-769,18)*g(y-200,75),30,31,31))
tree=bang.data.materials[0].node_tree
ra=next(n for n in tree.nodes if n.type=='MAP_RANGE')
ra.inputs[3].default_value=.292
ra.inputs[4].default_value=1.708
for side in ('L','R'):
    eye=obj['Sclera | '+side]
    def limbus(x,y,d,c):
        X,Y=(725,469) if side=='R' else (379,427)
        c+=rgbadd(g(x-X,8)*g(y-Y,24),-99,-101,-99)
        c+=rgbadd(g(x-(701 if side=='R' else 472),21)*g(y-(481 if side=='R' else 465),35),-8,-8,-8)
        return c
    stain(eye,limbus)
    bake(obj['Catchlight | '+side],lambda x,y,d:(x+.55,y+2.48,d))
stain(obj['Lower lip'],lambda x,y,d,c:c+rgbadd(g(x-549,37)*g(y-612,14),-1,-10,-12))
# Ease the end of the eyeliner into the outer corner.
for side in ['L','R']:
    def taper(x,y,d,c):
        if side=='R':
            a=smooth((x-723.5-.092*(y-472))/6.6)*g(y-471,17.8)
        else:
            a=smooth((383-x-.1*(y-424))/6)*g(y-424,14)
        return np.maximum(c+rgbadd(a,-77,-82,-81),np.array([19.,10.,10.]))
    stain(obj['Sclera | '+side],taper)
