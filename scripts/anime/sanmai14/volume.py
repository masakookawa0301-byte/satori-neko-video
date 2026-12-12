"""Hand-keyed 3D sections, orthographic illustration and occlusion.
No optical flow, tween generator or image warping. Each pose is exposed as-is.
"""
from motion import *
from functools import lru_cache
import subprocess as sp
import tempfile,ctypes,io,base64
from dataclasses import dataclass
from PIL import Image

@lru_cache(1)
def rasterizer():
    with tempfile.TemporaryDirectory() as d:
        lib=Path(d)/'ink.so'
        sp.run(['g++','-std=c++17','-fPIC','-shared','-O3',str(Path(__file__).with_name('inkmesh.cpp')),'-o',str(lib)],check=True)
        f=ctypes.CDLL(str(lib)).render_mesh
        f.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_float,C.c_float,C.c_void_p]
        f.restype=None
        return f

# Longitudinal stations, a dorsal-ventral grid and the exposed cut planes.
N,M=49,27
u,v=np.meshgrid(np.linspace(0.,1.,N),np.linspace(-1.,1.,M),indexing='ij')
ids=np.arange(N*M).reshape(N,M)
def topology():
    q=[]
    def quads(a,b,k):
        for x,y,z,w in zip(a[:-1],a[1:],b[:-1],b[1:]):q.extend([(x,y,z,k),(z,w,y,k)])
    for k in [1,2]:
        sheet=ids+(k-1)*N*M
        for line1,line2 in zip(sheet[:-1],sheet[1:]):quads(line1,line2,k)
    for a,k in [(ids[0],3),(ids[-1],4),(ids[:,0],4),(ids[:,-1],4)]:quads(a,a+N*M,k)
    return np.asarray(q,dtype='int32')
tri=topology()
def axis(k):
    if np.isscalar(k):return np.full_like(u,k)
    # Quadratic spine through the shoulder, centre and tailward end.
    a,b,c=k
    return a*(1-u)*(1-2*u)+4*b*u*(1-u)+c*u*(2*u-1)

@dataclass(frozen=True)
class Pose:
    y:object=423            # footprint on the board
    height:object=0         # lift at shoulder, belly and tip
    twist:object=0          # rotation around the backbone in degrees
    squash:object=1         # area-preserving impact compression
    slide:float=0
    turned:bool=False
    edge:float=0
    far:float=0

@lru_cache(10)
def geometry(p):
    theta=axis(p.twist)*pi/180
    squash=axis(p.squash)
    center=axis(p.y)
    width=(151-126*(3*u*u-2*u**3)+9*np.sin(pi*u))*(1+.42*(1-squash))
    depth=(18+64*(1-u**1.36))*(1-.72*v*v)*squash
    Y=width*v
    # The cut muscle side is almost flat. The convex skin side has a
    # larger radius. Both share the same curved collar as the impact cel.
    Z=np.stack([depth*.64,-depth*.36])
    dy=Y*np.cos(theta)-Z*np.sin(theta)
    z=Z*np.cos(theta)+Y*np.sin(theta)
    floor=z.min(axis=(0,2),keepdims=True)
    z=z-floor+np.maximum(0,axis(p.height))
    # Shorten the horizontal projection as the fillet rises and bends.
    spine=np.stack([center[:,0]/.80,z[:,:,M//2].mean(axis=0)],axis=1)
    drift=np.sum(np.diff(spine,axis=0)**2,axis=1)
    dx=np.sqrt(np.maximum(20,(560/(N-1))**2-.65*drift))
    excess=np.r_[0,np.cumsum(560/(N-1)-dx)]
    X=404+560*u-86*v*v*(1-u)**2-excess[:,None]+p.slide+.58*excess[-1]
    # Camera looks from the collar side so the cut end has a readable bevel.
    x=X+.38*z
    y=center+.81*dy-.57*z-10*np.sin(2*pi*u)
    mesh=np.stack([x,y,z,np.broadcast_to(u,x.shape),np.broadcast_to(v,x.shape),
                  np.broadcast_to(np.array([1.,0.])[:,None,None],x.shape)],axis=-1)
    return mesh

def pt(p,s,t,skin=True):
    return geometry(p)[0 if skin else 1,round(s*(N-1)),round((t+1)*(M-1)*.5),:2]

@lru_cache(10)
def texture(p):
    verts=geometry(p).reshape(-1,6).astype('float32')
    ox,oy=np.floor(verts[:,:2].min(axis=0)).astype(int)-8
    w,h=np.ceil(verts[:,:2].max(axis=0)).astype(int)-[ox,oy]+8
    assert 0<w<1050 and 0<h<950
    verts[:,:2]=(verts[:,:2]-[ox,oy])*2
    dest=np.zeros((h*2,w*2,4),dtype=np.uint8)
    rasterizer()(verts.ctypes.data,tri.ctypes.data,len(tri),w*2,h*2,int(p.turned),p.edge,p.far,dest.ctypes.data)
    data=io.BytesIO()
    Image.fromarray(dest).save(data,format='PNG',compress_level=1)
    return f'<image x="{ox}" y="{oy}" width="{w}" height="{h}" xlink:href="data:image/png;base64,'+base64.b64encode(data.getvalue()).decode()+'"/>'

def cast(p,alpha=1):
    # Ground the separate pieces with shadows that separate and soften on lift.
    vs=geometry(p)
    z=vs[:,:,:,2]
    y=vs[:,:,:,1]+z*.59
    x=vs[:,:,:,0]-.22*z
    mid=x.mean(axis=(0,2))-49*(1-u[:,0])**2
    lo=y.min(axis=(0,2));hi=y.max(axis=(0,2))
    spread=z.min(axis=(0,2))*.12
    for blur in [23,14,8,2]:
        top=list(zip(mid,lo+7-blur*.4-spread))
        bot=list(zip(mid,hi+9+blur+spread))
        outline=pts(top)+f' Q{mid[-1]+25} {(lo[-1]+hi[-1])*.5} '+pts(bot[::-1])[1:]
        outline+=f' Q{mid[0]+157} {(lo[0]+hi[0])*.5} {top[0][0]} {top[0][1]} Z'
        path(outline,'#924727',op=alpha*.065/(1+np.mean(spread)/14))

def draw_piece(p):
    add(texture(p))
