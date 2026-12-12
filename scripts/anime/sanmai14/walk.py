"""48-frame street scene. The camera, snow and planted paw share world coordinates."""
import math
import random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from winter_open import camera, cel, root, L
from motion import raster

# (paw, tread centre on the snow, distance scale). Last print closes the stance.
TREADS=[(1,648,954,1.025),(-1,603,931,1.),(1,686,908,.978),
        (-1,642,885,.952),(1,719,864,.929),(-1,678,844,.905),
        (1,749,825,.882),(-1,697,825,.882)]
CONTACTS=(0,7,14,21,28,35,42)

def window(src,pts):
    a=Image.new('L',src.size)
    ImageDraw.Draw(a).polygon(pts,255)
    p=src.convert('RGBA')
    p.putalpha(a.filter(ImageFilter.GaussianBlur(.72)))
    return p

def layers():
    # One registration drawing, with articulated paws and creel. Keep ink from
    # cel 02, including whiskers and both ribbon ends.
    scene=cel(2,2)
    bg=scene.copy()
    bg.paste(scene.crop((51,682,422,979)),(585,682))
    # Repeat one narrow, unobstructed bay of the garden fence.
    bg.paste(scene.crop((798,404,958,445)), (794,459))
    for x in (708,784,860,936):
        bg.paste(scene.crop((947,501,1023,647)),(x,501))
    alt=Image.open(root/'cut05_v2'/'03.png').convert('RGB')
    bg.paste(alt.crop((619,510,707,596)),(619,510))
    for y in (548,583,618):
        bg.paste(alt.crop((619,511,705,546)),(619,y))
    bg.paste(scene.crop((627,647,679,679)).resize((93,32),L),(615,647))
    bg.paste(scene.crop((957,636,1018,682)).resize((305,46),L),(706,636))
    bg.paste(scene.crop((33,699,429,754)),(580,682))
    p=scene.crop((586,430,957,940))
    body=window(p,[(45,173),(70,173),(77,151),(91,134),(100,104),
       (109,85),(120,77),(134,79),(152,103),(174,99),(196,101),
       (220,79),(237,77),(245,92),(247,70),(261,47),(276,37),(299,34),
       (321,41),(339,64),(350,94),(352,135),(344,166),(334,188),
       (313,195),(298,190),(286,176),(275,177),(266,195),(289,201),
       (289,207),(265,199),(248,231),(271,253),(275,270),(269,287),
       (253,297),(240,291),(244,328),(244,373),(232,400),(214,417),
       (190,426),(144,428),(114,421),(89,401),(76,377),(76,335),(62,328),
       (59,311),(72,280),(94,253),(110,237),(96,227),(84,214),(58,206),
       (48,210),(49,203),(76,193),(74,183),(45,180)])
    # Spare paper in the mesh and beside the ears stays transparent.
    rgb=np.asarray(p).astype(float)
    dark=np.clip((196-rgb[:,:,0])*2.7,0,255).astype('uint8')
    a=body.getchannel('A')
    alpha=np.array(a)
    mask=Image.new('L',body.size)
    pen=ImageDraw.Draw(mask)
    pen.polygon([(259,71),(272,56),(289,48),(308,57),(318,73),
                 (320,99),(310,126),(292,142),(271,137),(259,120)],255)
    pen.polygon([(278,157),(301,147),(323,125),(335,85),(348,119),
                 (342,159),(326,186),(309,189),(293,180)],255)
    mesh=np.asarray(mask.copy())>0
    for poly in [[(43,160),(82,164),(79,181),(86,202),(109,228),(44,216)],
                 [(237,99),(247,132),(266,151),(257,157),(247,139)],
                 [(274,148),(292,153),(290,174),(274,176),(257,210),(226,243)],
                 [(273,176),(302,174),(302,223),(248,215),(237,235),(252,204)]]:
        pen.polygon(poly,255)
    use=np.array(mask)>0
    alpha[use]=np.minimum(alpha[use],dark[use])
    body.putalpha(Image.fromarray(alpha))
    bag=window(p,[(230,286),(236,286),(241,310),(252,310),(252,288),(261,287),
                  (261,312),(272,320),(270,331),(277,354),(269,370),
                  (251,377),(224,375),(211,360),(213,338),(217,329),(215,316),(233,310)])
    # Fill the small area of body concealed by the moving creel.
    paper=p.crop((113,304,169,374)).resize((65,83),L)
    body.paste(paper,(198,313))
    m=body.getchannel('A')
    draw=ImageDraw.Draw(m)
    draw.polygon([(244,297),(241,380),(226,412),(283,412),(281,297)],0)
    body.putalpha(m)
    ImageDraw.Draw(body).line([(232,295),(240,318),(242,339),(240,369),(236,382),(228,400),(219,411),(205,419)],fill='#3c2418',width=5)
    # Whiskers and the back rim of the mesh are ink lines only.
    keep=np.array(body.getchannel('A'))
    shaded=np.array(body)[:,:,:3]
    from scipy.ndimage import binary_erosion, binary_dilation
    eroded=binary_erosion(keep>127,iterations=4)
    strong=shaded[:,:,0]<124
    edge=(~eroded)&(keep>0)
    keep[edge & ~binary_dilation(strong)]=0
    keep[edge & ~strong & (keep>128)]=122
    # Solid fur behind the whiskers. Use a lighter transparency falloff
    # for the fine brown thread in the two halves of the net.
    mask=Image.new('L',body.size)
    pen=ImageDraw.Draw(mask)
    pen.polygon([(80,148),(204,141),(230,228),(118,237),(96,222),(81,202),(77,183)],255)
    pen.polygon([(231,91),(236,91),(249,133),(259,168),(215,154)],255)
    pen.polygon([(226,243),(248,241),(252,272),(229,267),(216,260)],255)
    keep[np.asarray(mask)>0]=255
    data=np.array(body)
    keep[mesh]=np.clip((236-rgb[:,:,0][mesh])*1.6,0,232).astype('uint8')
    data[mesh,:3]=[66,39,29]
    data[:,:,3]=keep
    body=Image.fromarray(data)
    sole=window(cel(2,1).crop((586,430,957,940)),[(162,392),(173,378),(190,376),(205,385),(215,400),(208,435),(198,446),(176,447),(164,439),(159,410)]).crop((159,376,216,448))
    return bg,body,bag.crop((208,286,280,379)),sole

def stamp(im,part,x,y,anchor,s,angle=0):
    # Rigid cel placement about a joint, never blend adjacent drawings.
    dx=(anchor[0]-part.width/2)*s
    dy=(anchor[1]-part.height/2)*s
    a=math.radians(angle)
    u=x-dx*math.cos(a)-dy*math.sin(a)
    v=y+dx*math.sin(a)-dy*math.cos(a)
    q=part.resize((round(part.width*s),round(part.height*s)),L)
    if angle:q=q.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    im.paste(q,(round(u-q.width/2),round(v-q.height/2)),q)

def paw(im,foot,hip):
    # Heel and toes are drawn in world space. Only the shin flexes.
    side,x,y,s=foot
    dx=(hip[0]-x)/s*side
    dy=min(-23,(hip[1]-y)/s)
    d=f'M{dx-23} {dy} Q-25 -32 -19 -21 C-34 -1 -13 0 -6 -3 Q3 2 12 -3 C29 -1 30 -15 22 -22 Q22 -35 {dx+21} {dy}'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="-64 -116 128 128"><path d="{d}" fill="#fff2df" stroke="#391d0f" stroke-width="4.4" stroke-linecap="round"/></svg>'
    a=raster(svg)[:256,:256]
    q=Image.frombytes('RGBA',(256,256),a.tobytes(),'raw','BGRa')
    if side<0:q=q.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    stamp(im,q,x,y,(128,232),s/2)

def walk():
    bg,body,bag,sole=layers()
    draw=ImageDraw.Draw(bg,'RGBA')
    for n,(side,x,y,s) in enumerate(TREADS[1:],1):
        # Compacting snow leaves a fixed, small impression on each impact.
        for j in range(3):
            draw.ellipse((x-21+j*13,y-4+2*(j%2),x-10+j*13,y+1+2*(j%2)),fill=(138,88,69,80))
        draw.ellipse((x-16,y+2,x+15,y+8),fill=(133,82,58,92))
        old=TREADS[n-1]
        nxt=TREADS[min(n+1,7)]
        # Contact, high passing pose, and reach. No camera advance.
        for k,hold in enumerate((2,2,3) if n<7 else (3,3)):
            if n==7:
                cx=723
                bottom=825-(24,28)[k]
                tilt=(.6,0)[k]
            else:
                cx=x-side*30*s+[-6,0,7][k]+side*[3,9,6][k]
                bottom=y-[22,40,41][k]*s
                tilt=side*[1.2,2.8,1.8][k]
            out=bg.copy()
            ink=ImageDraw.Draw(out,'RGBA')
            rng=random.Random(145)
            for j in range(28):
                px=cx+rng.uniform(-86,75)*s
                py=y+rng.uniform(-7,8)*s
                ink.line((px,py,px+rng.uniform(5,17),py-.75),fill=(98,56,38,74),width=2)
            paw(out,(side,x,y,s),(cx+side*29*s,bottom-23*s))
            hip=(cx-side*29*s,bottom-22*s)
            if n==7:paw(out,old,hip)
            elif k==0:paw(out,old,hip)
            elif k==2:paw(out,(nxt[0],nxt[1]-6,nxt[2]-8,nxt[3]),hip)
            stamp(out,body,cx,bottom,(163,424),s,tilt)
            # The basket hangs from the hand and arrives one pose late.
            a=math.radians(tilt)
            bx=cx+s*(81*math.cos(a)-136*math.sin(a))
            by=bottom-s*(81*math.sin(a)+136*math.cos(a))
            swing=side*[-8,-3,5][k] if n<7 else [6,0][k]
            stamp(out,bag,bx,by,(36,2),s,swing)
            if k==1 and n<7:
                px=cx-side*34*s
                stamp(out,sole,px,bottom+24*s,(28,68),s,-side*7)
            yield camera(out,94,236,1344),hold
