# Round the tangent where the front and lower hair surfaces meet.
def fair(o,width,iterations,weight,along=True):
    def relax(x,y,d):
        v=np.stack((x,y,d),axis=1).reshape(-1,width,3)
        w=weight(x,y,d).reshape(-1,width,1)
        if not along:v=v.transpose(1,0,2);w=w.transpose(1,0,2)
        for i in range(iterations):v[:,1:-1]+=.205*w[:,1:-1]*(v[:,:-2]+v[:,2:]-2*v[:,1:-1])
        if not along:v=v.transpose(1,0,2)
        return v.reshape(-1,3).T
    bake(o,relax)
def jaw_round(x,y,d):
    # Improve the contour at the sides of the upper chin while keeping the lip bed in place.
    m=g(y-690,9)*g(x-539,30)
    y=y+m*(.53*g(x-542,12)-.56*g(x-525,6))
    return x,y,d
bake(head,jaw_round)
def refinehair(x,y,d):
    a=np.arange(len(x));v=(a//177)/72;u=(a%177)/176
    z=smooth((v-.71)/.29)
    dx=z*(1.95*g(x-745,61)*g(y-339,81)+.75*g(x-687,48)*g(y-270,48))
    dy=-z*(1.67*g(x-705,52)*g(y-300,67)+.53*g(x-650,42)*g(y-248,38))
    dx+=z*(.5*g(x-351,24)*g(y-410,23)+.25*g(x-497,40)*g(y-260,37))
    # Follow the swept taper past the ear and eliminate the squared sideburn tip.
    t=smooth((u-.864)/.122)
    tx=np.interp(y,[365,390,412,426,443,459,480,492,503],[756,770,777,778.7,778.4,776.8,773.9,771.6,768])
    dx+=t*z*(tx-x)+z*(1.55*g(x-754,53)*g(y-351,79)+1.5*g(x-778,22)*g(y-465,29))
    dy+=t*z*smooth((u-.97)/.03)*2.7
    # Set a precise soft diagonal for the long lock's cut end.
    cutoff=653.35+.199*(x-221)-5.3*g(x-217,7)-4.3*g(x-340,5)
    dy+=smooth((.045-u)/.045)*(.59*(cutoff-y-685*u)+1.35)
    dx+=2.8*g(x-331,12)*g(u,.027)-1.6*g(x-222,13)*g(u,.032)
    return x+dx,y+dy,d
bake(bang,refinehair)
vg=bang.vertex_groups.new(name='Temple | tapered edge')
for i in range(177):
    weight=1-.925*smooth((i-149)/27)
    vg.add(list(range(i,177*73,177)),float(weight),'REPLACE')
mod=bang.modifiers['Rolled edge'];mod.vertex_group=vg.name;mod.thickness_vertex_group=.02
fair(bang,177,4,lambda x,y,d:smooth((x-725)/38)*smooth((y-170)/60)+.54*g(x-529,55)*g(y-227,29))
fair(obj['Crown | continuation'],159,5,lambda x,y,d:smooth((x-757)/50)*smooth((y-174)/65))
# The underside should be dark and recede into the hair instead of catching the wall bounce.
lower=obj['Crown | lower bevel']
def bevel(x,y,d):
    return x,y-24*smooth((x-312)/65),d
bake(lower,bevel)
lower.hide_render=True;lower.hide_viewport=True
lower.data.materials[0]=obj['Nape | inset hair'].data.materials[0]
def nape(x,y,d):
    w=smooth((y-550)/144);side=smooth((x-629)/70)
    x=x-smooth((y-574)/39)*side*(3.35+1.8*g(y-699,34))+1.6*g(y-598,9)*side
    y=y+w*(side*(1.7-5*g(x-717,5))-3.8*g(x-373,47))
    return x,y,d
for name in ('Bob | round back and undercut','Nape | inset hair'):
    ob=obj[name];bake(ob,nape)
    rounded=ob.modifiers.new('Rounded undercut','BEVEL');rounded.width=.015;rounded.segments=4;rounded.angle_limit=.67
# Recut the scarf overlap. Let the lower ends fall open rather than hang parallel.
def redrape(x,y,d,front):
    t=g(y-774,121);wr=smooth((d+21)/104)
    if front:
        x=x+45*g(x-360,67)*smooth((y-724)/76)+13*g(x-674,59)*t
        y=y-20*g(x-526,77)*g(y-757,52)*wr+3*g(x-403,36)-10*g(x-625,59)*g(y-860,45)
    else:
        x=x+10*g(x-650,62)*t+3*g(x-323,35)
        y=y+8*g(x-332,65)-5*g(y-814,64)*g(x-331,49)-19*g(y-842,52)*g(x-673,47)
    return x,y,d+wr*6
for idx,name in enumerate(['Fold | underneath','Crisscross | front']):
    o=obj[name]
    bake(o,lambda x,y,d:redrape(x,y,d,idx))
    fair(o,116,6,lambda x,y,d:np.ones_like(x)*.61,False)
def drops(x,y,d,idx):
    t=smooth((y-792)/124)
    return x+(43 if idx else 29)*t+(.13 if idx else -.085)*(y-900)*t,y-21,d+1.5
for i,name in enumerate(['Tucked scarf ends','Tucked scarf ends.001']):bake(obj[name],lambda x,y,d:drops(x,y,d,i))
bake(obj['Neck'],lambda x,y,d:(x+5,y,d))
bake(obj['Peacoat'],lambda x,y,d:(x-.035*(x-522),y+12*g(x-293,110)+6*g(x-733,120),d))
# Fair both rims without scaling the lock or moving the temples.
def linefit(x,y,d):
    t=np.arange(len(x));v=(t//177)/72;u=(t%177)/176
    k=smooth((v-.74)/.24)
    dx=k*(2.15*g(x-762,29)*g(y-365,53)+.78*g(x-714,42)*g(y-308,38))
    dy=-k*(1.35*g(x-757,32)*g(y-351,37)+.54*g(x-704,37)*g(y-293,36))
    dy-=.8*g(u,.028)*g(x-257,59)
    return x+dx,y+dy,d
bake(bang,linefit)
# The inset strip at the lower left cannot extend past the rolled hem.
def darklock(x,y,d):
    return x,y+6.8*smooth((y-580)/66)*g(x-375,55),d
for name in ('Bob | round back and undercut','Nape | inset hair'):bake(obj[name],darklock)
# Give both arches a rounded inner section instead of a triangular point.
for side in ('L','R'):
    brow=obj['Brow | '+side]
    def roundtip(x,y,d):
        t=np.arange(len(x));v=(t//40)/96;theta=(t%40)/40*(pi*2)
        inner=(1 if side=='R' else -1)
        s=t//40
        k=smooth((19-s)/8)
        q=np.clip(s/15,0,1)
        r=(9.4 if side=='R' else 10.4)*np.sin(q*pi/2)
        cx=(514.6 if side=='L' else 639.1)+inner*9.8*(1-np.cos(q*pi/2))
        cy=(372 if side=='L' else 389.4)-q*q*(2.2 if side=='L' else 1.8)
        return x+k*(cx-x),y+k*(cy+r*np.cos(theta)-y),d+.7*k
    bake(brow,roundtip)
    fair(brow,40,4,lambda x,y,d:np.ones_like(x),False)
    for name in ('Sclera | ','Lower lid | '):
        o=obj[name+side]
        def canthus(x,y,d):
            w=g(x-(732 if side=='R' else 378),21)*g(y-(487 if side=='R' else 437),29)
            return x+(-.25 if side=='R' else .1)*w,y,d
        bake(o,canthus)
    lash=obj['Upper lash | '+side]
    def sweep(x,y,d):
        t=np.arange(len(x));v=(t//130)/10;u=(t%130)/129
        z=g(u-(.844 if side=='R' else .836),.055)*v**1.75
        return x-.24*z,y+(2.2 if side=='R' else 1.6)*z,d+.8*z
    bake(lash,sweep)
# Restore lower lip volume and roll it towards the skin at the corners.
for name in ('Mouth | fine separation','Lower lip','Upper lip | cupid bow'):
    o=obj[name]
    def cupid(x,y,d):
        k=(x-549.)/67
        lo=1. if name=='Lower lip' else 0.
        a=abs(k)
        f=(np.arange(len(x))//265)/36 if lo else 0.
        return x+1.27*k, y-.54-1.85*a**3+lo*1.9*f*g(x-550,45),d+lo*.26*f-.72*lo*f**3
    bake(o,cupid)
