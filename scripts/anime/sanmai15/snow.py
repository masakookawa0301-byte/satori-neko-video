"""Short torso redrawn around the original head, net and the two ribbon ends."""
from PIL import Image,ImageDraw,ImageChops
import town as t
import walk as w
import math,random
from motion import raster

def traveller():
    bg,old,bag,sole=w.layers()
    # Register the haunch under the knot. The ribbon and paws are in front.
    svg='''<svg xmlns="http://www.w3.org/2000/svg" width="742" height="1020" viewBox="0 0 371 510">
      <path d="M116 235 Q70 267 70 314 C65 360 118 370 160 364 Q204 372 236 353 C263 332 247 271 214 235Z" fill="#ffefdb" stroke="#382317" stroke-width="5.3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M84 337 Q105 364 162 357 Q211 363 238 339 Q222 365 164 362 Q99 366 84 337" fill="#dfb893" opacity=".38"/>
    </svg>'''
    a=raster(svg)[:1020,:742].copy()
    rump=Image.frombytes('RGBA',(742,1020),a.tobytes(),'raw','BGRa').resize(old.size,t.L)
    m=Image.new('L',old.size)
    ImageDraw.Draw(m).polygon([(0,0),(370,0),(370,299),(236,296),(228,282),
        (207,321),(192,315),(196,291),(198,271),(191,296),(123,295),(122,255),
        (106,270),(85,333),(53,330),(0,330)],255)
    old.putalpha(ImageChops.multiply(m,old.getchannel('A')))
    rump.alpha_composite(old)
    return bg,rump,bag,sole

def walking():
    bg,body,bag,sole=traveller()
    ink=ImageDraw.Draw(bg,'RGBA')
    for n,(side,x,y,s) in enumerate(w.TREADS[1:],1):
        for j in range(3):
            ink.ellipse((x-21+j*13,y-4+2*(j%2),x-10+j*13,y+1+2*(j%2)),fill=(138,88,69,80))
        ink.ellipse((x-16,y+2,x+15,y+8),fill=(133,82,58,92))
        old=w.TREADS[n-1]
        nxt=w.TREADS[min(n+1,7)]
        for k,hold in enumerate((2,2,3) if n<7 else (3,3)):
            if n==7:
                cx=723
                bottom=825-(14,17)[k]
                tilt=(.6,0)[k]
            else:
                cx=x-side*30*s+[-6,0,7][k]+side*[3,9,6][k]
                bottom=y-[12,26,27][k]*s
                tilt=side*[1.2,2.8,1.8][k]
            out=bg.copy()
            pen=ImageDraw.Draw(out,'RGBA')
            rng=random.Random(145)
            for j in range(25):
                px=cx+rng.uniform(-86,75)*s
                py=y+rng.uniform(-7,8)*s
                pen.line((px,py,px+rng.uniform(5,17),py-.75),fill=(98,56,38,74),width=2)
            w.paw(out,(side,x,y,s),(cx+side*29*s,bottom-22*s))
            hip=(cx-side*29*s,bottom-24*s)
            if n==7 or k==0:w.paw(out,old,hip)
            elif k==2:w.paw(out,(nxt[0],nxt[1]-6,nxt[2]-8,nxt[3]),hip)
            w.stamp(out,body,cx,bottom,(163,365),s,tilt)
            a=math.radians(tilt)
            bx=cx+s*(81*math.cos(a)-77*math.sin(a))
            by=bottom-s*(81*math.sin(a)+77*math.cos(a))
            swing=side*[-8,-3,5][k] if n<7 else [6,0][k]
            w.stamp(out,bag,bx,by,(36,2),s*.81,swing)
            if k==1 and n<7:
                w.stamp(out,sole,cx-side*34*s,bottom+15*s,(28,68),s*.83,-side*7)
            yield t.camera(out,94,236,1344),hold

def seq():
    for i in [0,3,6,9,12,14,*range(16,54,2),*range(54,78,3)]:
        yield 'prayer',t.prayer(i),3 if i<12 or i>=54 else 2
    for im,d in walking():yield 'street',im,d
    # One continuous wash across the sky, no square patch behind the swimmer.
    sky=t.cel(3,4)
    mask=Image.new('L',sky.size)
    ImageDraw.Draw(mask).polygon([(0,0),(1536,0),(1536,228),(1248,276),(972,284),(711,251),(0,228)],255)
    mask=mask.filter(t.ImageFilter.GaussianBlur(4))
    keys=[(1,8,1035,197,0),(1,3,1016,217,6),(2,2,1001,230,10),
          (3,2,1053,174,-5),(3,3,1122,142,-15),(3,3,1151,151,-17),
          (2,3,1155,162,-15),(1,6,1155,162,-15),(1,3,1125,152,-4),
          (1,2,1080,161,5),(2,2,1002,200,14),(3,2,941,268,18)]
    for k,d,x,y,a in keys:
        im=t.cel(3,k).copy()
        im.paste(sky,(0,0),mask)
        t.paste(im,t.school[1],x,y,.76,a)
        yield 'net',t.mark(t.camera(im,184,40,1344),463,509,18),d
    for k,d in [(4,2),(5,3),(4,3),(5,8)]:
        yield 'net',t.mark(t.catch(k).copy(),463,509,18),d
