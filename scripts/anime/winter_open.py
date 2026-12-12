"""第4話・冬の冒頭。リポジトリ直下で python3 scripts/anime/winter_open.py new.mp4"""
from pathlib import Path
from functools import lru_cache
import sys, wave, subprocess as sp, tempfile
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from scipy.io import wavfile

root=Path('anime_work/04_sanmai')
winter=root/'winter12'
pic=Image.open(winter/'opening.png').convert('RGB')
assert pic.size==(1672,941)
L=Image.Resampling.LANCZOS

def paste(out,p,x,y,s=1,a=0):
    if s!=1:p=p.resize((round(p.width*s),round(p.height*s)),L)
    if a:p=p.rotate(a,Image.Resampling.BICUBIC,expand=True)
    out.paste(p,(round(x-p.width/2),round(y-p.height/2)),p)

def layer(im,box,edge=4):
    p=im.crop(box).convert('RGBA')
    m=Image.new('L',p.size)
    ImageDraw.Draw(m).rectangle((edge,edge,p.width-edge,p.height-edge),fill=255)
    p.putalpha(m.filter(ImageFilter.GaussianBlur(edge/2)))
    return p

# Background under the thought bubble comes from the same paper.
bg=pic.copy()
paper=pic.crop((642,569,1252,786)).resize((968,585),L)
bg.paste(paper,(628,0))
bg.paste(paper.crop((0,0,130,101)),(567,386))
dots=[layer(pic,(569,435,612,481)),layer(pic,(614,395,688,462))]
cloud=pic.crop((641,6,1492,564))
fish=[]
for x,y,w,h in [(916,100,324,162),(1110,244,309,184),(748,262,310,179)]:
    fish.append((layer(pic,(x,y,x+w,y+h)),x+w/2,y+h/2))
    cloud.paste(paper.crop((0,0,w,h)),(x-641,y-6))
cloud=layer(cloud,(0,0,*cloud.size),6)
def pose(f,keys):
    return next(k[1:] for k in reversed(keys) if f>=k[0])

def prayer(f):
    out=bg.copy()
    y,a=pose(f,[(0,0,0),(6,1,0),(9,4,-1),(12,7,-2),(18,3,-1),(21,-1,0),(24,0,0),(63,1,.4),(66,3,1),(69,1,.4),(72,0,0)])
    if y:
        # Keep the lower edge planted while the head and joined paws bow.
        p=layer(bg,(105,351,651,800),6)
        m=p.getchannel('A')
        m.paste(0,(0,439,m.width,449))
        p.putalpha(m.filter(ImageFilter.GaussianBlur(3)))
        paste(out,p,378,575.5+2*y,1,a)
    if f>=8:paste(out,dots[0],590.5,458,.78 if f<10 else 1)
    if f>=12:paste(out,dots[1],651,428.5,.81 if f<14 else 1)
    if f>=16:
        z,off=pose(f,[(16,.65,60),(18,.88,17),(20,1.01,0),(22,.974,1),(24,1,0)])
        cx,cy=1066.5-off,285+off
        paste(out,cloud,cx,cy,z)
        for j,(p,x0,y0) in enumerate(fish):
            t=f-[40,30,22][j]
            if t<0:continue
            s,x,y,a=pose(t,[(0,.48,0,5,-4),(2,.82,0,1,-2),(4,1.04,0,-1,2),(6,.96,0,1,0),(8,1,0,0,0),(14,1,0,-1,1),(17,1,1,-2,1),(20,1,1,-1,0),(23,1,0,0,0),(26,1,-1,1,-1),(29,1,0,1,0),(32,1,0,0,0)])
            paste(out,p,cx+(x0-1066.5+3*x)*z,cy+(y0-285+3*y)*z,s*z,a)
    return out.resize((1280,720),L)

@lru_cache(10)
def cel(c,k):
    return Image.open(root/f'cut{c:02}'/f'{k:02}.png').convert('RGB')

def camera(im,x,y,w):
    h=round(w*9/16)
    return im.resize((1280,720),L,(x,y,x+w,y+h))

def street():
    for i,(k,d) in enumerate([(1,3),(2,3),(3,3),(4,3)]*3+[(1,3),(2,3),(4,6)]):
        yield camera(cel(2,k),92+i*4,166+i*5,1344-i*8),d
    keys=[(1,8,1035,197,0),(1,3,1016,217,6),(2,2,1001,230,10),
          (3,2,1053,174,-5),(3,3,1122,142,-15),(3,3,1151,151,-17),
          (2,3,1155,162,-15),(1,6,1155,162,-15),(1,3,1125,152,-4),
          (1,2,1080,161,5),(2,2,1002,200,14),(3,2,941,268,18),
          (4,2,0,0,0),(5,3,0,0,0),(4,3,0,0,0),(5,8,0,0,0)]
    p=fish[1][0].copy()
    r,g,b=np.asarray(p)[:,:,:3].astype(float).transpose(2,0,1)
    m=Image.fromarray(np.clip((r-g-36)*10,0,255).astype('uint8'))
    # Opaque body bounded by the original ink contour.
    m=m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(5))
    ImageDraw.floodfill(m,(0,0),128,thresh=60)
    p.putalpha(m.point(lambda v: 0 if v==128 else 255).filter(ImageFilter.GaussianBlur(1)))
    sky=layer(cel(3,4),(902,87,1170,285))
    for k,d,x,y,a in keys:
        im=cel(3,k).copy()
        if k<4:
            im.paste(sky,(902,87),sky)
            paste(im,p,x,y,.76,a)
        yield camera(im,184,40,1344),d

def score(file,steps=(81,87,93,99,105,111,117)):
    R,first=wavfile.read(winter/'opening.wav')
    assert R==48000 and len(first)==156000
    track=np.zeros((181*2000,2))
    track[:len(first)]=first/32768.
    rng=np.random.default_rng(24)
    def hit(f,s,pan=0):
        i=f*2000
        track[i:i+len(s)]+=s[:,None]*np.sqrt([1-pan,1+pan])
    t=np.arange(11000)/R
    for j,f in enumerate(steps):
        h=210 if j%2 else 188
        hit(f,.29*(np.sin(6.283*h*t)+.53*np.sin(6.283*1.69*h*t))*np.exp(-39*t)+.059*rng.normal(size=t.shape)*np.exp(-62*t),(-1)**j*.17)
    for f,h in [(85,587),(97,740),(109,880),(119,740),(153,660)]:
        q=np.arange(32000)/R
        hit(f,.094*(np.sin(6.283*h*q)+.25*np.sin(12.58*h*q))*np.exp(-8*q)*(1-np.exp(-750*q)),.18)
    for f in [133,157]:
        hit(f,.057*np.sin(np.pi*t/t[-1])**2*np.convolve(rng.normal(size=t.shape),np.ones(6)/2.45,'same'),.28)
    for f,h in [(139,990),(165,370),(167,740)]:
        hit(f,.31*np.sin(6.283*h*(t-.017*(1-np.exp(-38*t))))*np.exp(-19*t),.23)
    wavfile.write(file,R,np.int16(np.clip(track,-.95,.95)*32767))

def make(dst):
    if Path(dst).exists():raise FileExistsError(dst)
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'mix.wav'
        score(f)
        cmd='ffmpeg -v error -n -f rawvideo -pixel_format rgb24 -video_size 1280x720 -r 24 -i - -i'.split()+[str(f)]+'-c:v libx264 -threads 2 -pix_fmt yuv420p -crf 15 -tune animation -c:a aac -b:a 192k -movflags +faststart'.split()+[dst]
        p=sp.Popen(cmd,stdin=sp.PIPE)
        for j in range(78):p.stdin.write(prayer(j).tobytes())
        for frame,d in street():p.stdin.write(frame.tobytes()*d)
        p.stdin.close()
        assert p.wait()==0
if __name__=='__main__':make(sys.argv[1])
