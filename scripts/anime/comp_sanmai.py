# 三枚おろし：パーツ（緑バック）を切り抜いて、まな板の上で動かす。2コマ打ち(12fps)で24fps連番を書き出す
# 使い方: python3 scripts/anime/comp_sanmai.py  → /tmp/comp/<cut>/00001.png
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R='/home/user/satori-neko-video/anime_work/04_sanmai/'
OUT='/tmp/comp/'
W,H=1280,720
def key(name):
    a=np.asarray(Image.open(R+'parts/'+name+'.png').convert('RGB')).astype(np.int16)
    r,g,b=a[...,0],a[...,1],a[...,2]
    green=(g-np.maximum(r,b))
    al=np.clip(255-(green-40)*4,0,255).astype(np.uint8)
    rgb=a.copy(); spill=g>np.maximum(r,b); rgb[...,1]=np.where(spill,np.maximum(r,b),g)
    im=Image.fromarray(np.dstack([rgb.astype(np.uint8),al]),'RGBA')
    return im.crop(im.getbbox())
P={n:key(n) for n in ['01_deba','02_hand_left','03_fish_whole','04_fish_head','05_fish_body','06_fillet_top','07_fillet_bone','08_bone','09_fillet_skinless','10_skin','11_sashimi','12_yanagiba']}
BG=Image.open(R+'bg/03.png').convert('RGB').crop((150,120,1386,815)).resize((W,H),Image.LANCZOS)
S=0.85  # parts scale
def sc(im,s=S): return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
for k in P: P[k]=sc(P[k])
def put(c,im,cx,cy,rot=0,flip=False,alpha=1.0):
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    if alpha<1: a=im.split()[3].point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    c.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def shadow(c,im,cx,cy,flip=False):
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    s=Image.new('RGBA',im.size,(90,60,40,0)); s.putalpha(im.split()[3].point(lambda v:int(v*0.18)))
    s=s.filter(ImageFilter.GaussianBlur(8)); c.alpha_composite(s,(int(cx-im.width/2+10),int(cy-im.height/2+14)))
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def cutline(c,x0,x1,y,col=(60,40,40,255)):
    d=ImageDraw.Draw(c); d.line((x0,y,x1,y),fill=(235,160,160,255),width=7); d.line((x0,y,x1,y),fill=col,width=3)
def render(name,N,fn,shake_at=()):
    os.makedirs(OUT+name,exist_ok=True)
    for f in range(N):            # N = drawings at 12fps
        c=Image.fromarray(np.asarray(BG)).convert('RGBA'); fn(c,f/(N-1),f)
        sx=0
        for s in shake_at:
            if 0<=f-s<3: sx=[10,-7,4][f-s]
        img=c.convert('RGB')
        if sx: img=Image.fromarray(np.roll(np.asarray(img),sx,axis=1))
        for k in range(2): img.save(f'{OUT}{name}/{2*f+k+1:05d}.png')
FX,FY=640,400
# cut12a 頭を落とす：包丁を上から立てて下ろす（刃は下）→トン→頭と胴が分かれる
def c12a(c,t,f):
    hit=0.55
    if t<hit:
        shadow(c,P['03_fish_whole'],FX,FY); put(c,P['03_fish_whole'],FX,FY)
    else:
        g=ease((t-hit)/(1-hit))*40
        shadow(c,P['05_fish_body'],FX+60+g/2,FY); put(c,P['05_fish_body'],FX+60+g/2,FY)
        put(c,P['04_fish_head'],FX-330-g,FY+5)
    put(c,P['02_hand_left'],FX+180,FY-40)
    k=ease(min(t/hit,1)); kn=P['01_deba'].rotate(62,resample=Image.BICUBIC,expand=True)
    # 刃先(左下)が胸びれの後ろに当たるよう、刃先を基準に置く
    tipx,tipy=FX-490,lerp(FY-330,FY+60,k)
    c.alpha_composite(kn,(int(tipx-kn.width*0.08),int(tipy-kn.height*0.92)))
render('cut12a',21,c12a,shake_at=(12,))
# 胴は左右反転：切り口(頭側)が右、尾が左。包丁は刃先を進行方向(左)にして右→左
BODY=P['05_fish_body'].transpose(Image.FLIP_LEFT_RIGHT)
bw=BODY.width
def c12bc(belly):
    def fn(c,t,f):
        shadow(c,BODY,FX,FY); put(c,BODY,FX,FY)
        y=FY+(25 if belly else -25)
        x=lerp(FX+bw/2+80,FX-bw/2+40,ease(t))
        cutline(c,int(x-40),int(FX+bw/2-30),y)
        put(c,P['02_hand_left'],FX-80,FY-90)
        put(c,P['01_deba'],x+P['01_deba'].width/2-60,y-P['01_deba'].height/2+30,rot=-4)
    return fn
render('cut12b',24,c12bc(True)); render('cut12c',24,c12bc(False))
TOP=P['06_fillet_top'].transpose(Image.FLIP_LEFT_RIGHT); FB=P['07_fillet_bone'].transpose(Image.FLIP_LEFT_RIGHT)
def c12d(c,t,f):
    s=ease(t)
    shadow(c,FB,FX,FY+30); put(c,FB,FX,FY+30)
    put(c,TOP,FX+lerp(0,40,s),FY-lerp(0,150,s),rot=lerp(0,6,s))
    put(c,P['02_hand_left'],FX-60+lerp(0,40,s),FY-lerp(110,250,s))
render('cut12d',24,c12d)
# cut13c 皮引き：皮を左手で左へ引き、柳刃を右から左へ。刃が通った所から身だけ残る
SK=P['09_fillet_skinless'].transpose(Image.FLIP_LEFT_RIGHT); SKIN=P['10_skin']
def c13c(c,t,f):
    s=ease(t); x=lerp(FX+SK.width/2+40,FX-SK.width/2,s)
    shadow(c,SK,FX,FY); put(c,SK,FX,FY)
    # 刃より左はまだ皮付き：皮の帯を身の上に重ねて隠す
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); put(lay,TOP,FX,FY)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle((0,0,int(x),H),fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]),np.asarray(m))))
    c.alpha_composite(lay)
    put(c,SKIN,FX-SK.width/2-60-s*120,FY+60,alpha=min(1,s*3))
    put(c,P['02_hand_left'],FX-SK.width/2-120-s*120,FY+20)
    yk=P['12_yanagiba']; put(c,yk,x+yk.width/2-80,FY+40-yk.height/2+25)
render('cut13c',24,c13c)
# cut13d 刺身：柳刃を手前(右)へ一度で引き切り、切れた一切れを右へ送る ×3
SS=P['11_sashimi']
def c13d(c,t,f):
    n=3; k=min(int(t*n),n-1); u=t*n-k
    xs=FX-SK.width/2+60
    shadow(c,SK,FX-40*k,FY); put(c,SK,FX-40*k,FY)
    for j in range(k): put(c,SS,FX+SK.width/2+60+j*70,FY+10,rot=-10)
    if u>0.6: put(c,SS,FX+SK.width/2+60+k*70*ease((u-0.6)/0.4),FY+10,rot=-10)
    yk=P['12_yanagiba']; x=lerp(FX-150,FX+260,ease(min(u/0.6,1)))
    put(c,yk,x,FY-30-yk.height/2+60*(min(u/0.6,1)),rot=-30+20*min(u/0.6,1))
render('cut13d',30,c13d)
# cut14 完成：頭・中骨・身・刺身を並べる
def c14(c,t,f):
    put(c,P['04_fish_head'],330,250); put(c,P['08_bone'],700,250)
    put(c,SK,420,470); put(c,TOP,860,470)
    for j in range(4): put(c,SS,1000+j*55,600,rot=-10)
render('cut14',12,c14)
print('ok')
