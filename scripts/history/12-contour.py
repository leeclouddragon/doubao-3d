"""Trace the supplied portrait in an orthographic, 1024-unit layout. Only curve measurements leave this step."""
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
import numpy as np, cv2 as cv, json,sys
W=Path('work/fit12')
# Each row is a curve with seed landmarks in the reference camera. Traversal defines the normal.
seed={
'jaw':[(337,556),(346,570),(361,590),(379,610),(401,630),(432,650),(469,670),(491,680),(523,690),(543,691.8),(563,690),(596,680),(640,660),(675,640),(701,620),(721,600),(729,589)],
'cheek':[(729,589),(736,580),(746,560),(755,536),(761,520),(768,502)],
'crown':[(214,619),(213.5,548),(210.5,484),(214,413),(225,350),(240,299),(259,249),(284,201),(312,160),(341,130),(380,100),(425,75),(475,57),(515,52.5),(554,56.5),(591,69),(616,86),(631,100),(645,98),(663,100.5),(686,111),(707,126),(731,144),(747,158),(764,179),(778.2,203),(793.5,235),(801.5,260),(805,282),(808,303),(811.6,330),(813.2,350),(813,375),(812,397),(808,421),(800,446),(789,468)],
'fringe':[(338,550),(339,521),(341,499),(345,464),(351,433),(358,405),(367,379),(380,351),(398,327),(426,300),(453,276),(477,260),(501,246),(526,232.5),(551,224),(575,219.8),(595,220),(619.8,222.2),(633,231),(661,250),(689,273),(716,300),(732,320),(751,350),(764,377),(774.5,408),(778.4,435),(776.5,459),(772,484),(768,500)],
'ear':[(787,470),(805,480),(817,493),(825,509),(827,527),(824,545),(817,561),(804,575),(785,585),(764,591),(745,591.5),(731,590.4)],
'hem':[(216,645),(223,653),(238,657),(271,664),(305,670),(329,675),(336,674),(341,667)],
'nape':[(738,593),(732,613),(726.5,640),(722,670),(720,697),(718,708),(709,710.7),(688,710),(667,708)],
}
signs={'jaw':-1,'cheek':-1,'crown':1,'fringe':-1,'ear':1,'hem':1,'nape':1}
def lines(points,step=1.5):
    a=np.array(points,float)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    spl=CubicSpline(arc,a,bc_type='natural')
    r=np.linspace(0,arc[-1],round(arc[-1]/step)+1)
    path=spl(r)
    tangent=spl(r,1)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    return path,tangent[:,[1,0]]*[1,-1]
def load(path):
    im=cv.imread(str(path))
    return im
def trace(im,kind,isref=False):
    p,n=lines(seed[kind])
    if kind in ['hem','jaw','cheek']:n*=-1
    dist=np.arange(-16,16.01,.125)
    samples=(p[:,None,:]+n[:,None,:]*dist[None,:,None])*(im.shape[0]/1024)-.5
    q=cv.remap(im,np.float32(samples),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE).astype(float)
    gray=q.dot([.114,.587,.299])
    if kind in ('ear','crown','hem','nape'):
        gray=gray+(.91 if kind=='ear' else .42)*(q[:,:,0]-q[:,:,2])
    blur=gaussian_filter1d(gray,(.70 if isref else .63)*8,axis=1)
    grad=np.gradient(blur,.125,axis=1)*signs[kind]
    delta=[];strong=[]
    for j,(point,row) in enumerate(zip(p,grad)):
        x,y=point
        if kind=='fringe' and x<365 and y>409:
            near=3
        else:near=5
        w=near if isref else {'crown':14,'fringe':10,'ear':7,'jaw':12,'cheek':7}.get(kind,14)
        peaks=find_peaks(row)[0]
        peaks=[i for i in peaks if abs(dist[i])<=w]
        if not peaks:delta.append(0.);strong.append(0.);continue
        i=max(peaks,key=lambda i:row[i]*np.exp(-.42*(dist[i]/w)**2))
        off=.5*(row[i-1]-row[i+1])/(row[i-1]-2*row[i]+row[i+1]-1e-12)
        d=dist[i]+.125*off
        delta.append(d);strong.append(row[i])
    delta=np.array(delta);strong=np.array(strong)
    if isref:
        manual={'fringe':((p[:,0]<475)&(p[:,1]>265))|((p[:,0]>608)&(p[:,0]<630)),'crown':((p[:,0]>618)&(p[:,0]<650))|((p[:,0]>758)&(p[:,1]<352)),'hem':p[:,0]>324,'ear':p[:,0]<744,'nape':p[:,0]<720,'cheek':p[:,0]>746}.get(kind,False)
        delta=np.where(manual | (strong<6),0,delta)
    return p,n,delta,strong
def gen(src):
    im=load(src)
    refs={}
    for k in seed:
        p,n,d,s=trace(im,k,True)
        d=gaussian_filter1d(d,1.9)
        arr=p+d[:,None]*n
        refs[k]=np.round(arr,4).tolist()
    Path('records/face-curves-v12.json').write_text(json.dumps(refs,indent=1))
    return refs
if __name__=='__main__':
    refs=gen('source/doubao/user-reference-v10.png')
    old=load('outputs/doubao-v11-portrait.png')
    for k in seed:
        p,n,d,s=trace(old,k)
        ref=np.array(refs[k])
        shift=np.sum((ref-p)*n,axis=1)-d
        print(k,'n',len(d),'mean',round(abs(shift).mean(),2),'weak',sum(s<6))
        print(' '.join('%d,%d:%+.1f'%(x,y,t) for (x,y),t in zip(p[::max(1,len(p)//16)],shift[::max(1,len(p)//16)])))
