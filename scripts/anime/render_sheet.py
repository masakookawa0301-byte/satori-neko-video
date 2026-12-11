# 秒数表(CSV)から、カメラ・揺れ・効果音・BGMまで1コマンドで書き出す
# 使い方: python3 scripts/anime/render_sheet.py 台本/04_三枚おろし_秒数表.csv out.mp4
from PIL import Image
import os, subprocess, math
B='/home/user/satori-neko-video/anime_work/04_sanmai/'
A='/home/user/satori-neko-video/public/audio/'
P=Image.open('/home/user/satori-neko-video/素材/04_三枚おろし/本人イメージ_20コマ.png').convert('RGB')
import sys,csv
SHEET=sys.argv[1]; MP4=sys.argv[2]; OUT='/tmp/render_frames/'; os.makedirs(OUT,exist_ok=True)
for f in os.listdir(OUT): os.remove(OUT+f)
R=[(5,272),(279,518),(525,737),(745,1018)]
def panel(i):
    r,c=divmod(i-1,5); im=P.crop((int(c*305.4)+8,R[r][0]+2,int((c+1)*305.4)-2,R[r][1]-2))
    s=760/im.height; im=im.resize((int(im.width*s),760),Image.LANCZOS)
    bg=Image.new('RGB',(1360,760),(240,232,216)); bg.paste(im,((1360-im.width)//2,0)); return bg
cache={}
def frame(cut,f):
    k=(cut,f)
    if k not in cache:
        im=Image.open(os.path.join(cut if cut.startswith('/') else B+cut,f)).convert('RGB'); W,H=im.size; ch=W*9/16
        if abs(W/H-16/9)<0.01: cache[k]=im.resize((1360,765),Image.BILINEAR)
        else: cache[k]=im.crop((0,int((H-ch)/2)+40,W,int((H+ch)/2)+40)).resize((1360,765),Image.BILINEAR)
    return cache[k]
def cam(im,t,z0,z1,fx=0.5,fy=0.5,shake=0):
    z=z0+(z1-z0)*(t*t*(3-2*t)); W,H=im.size; cw,ch=1280/z*(W/1360),720/z*(W/1360)
    x=(W-cw)*fx+shake; y=(H-ch)*fy
    return im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((1280,720),Image.BILINEAR)
# (sec, src, zoom0, zoom1, fx, fy, se list[(t,name)], impacts[t])
S=[]
for r in list(csv.reader(open(SHEET)))[1:]:
    if not r or not r[0]: continue
    src=('cut',r[1],[int(v) for v in r[2].split('|')],r[3]) if r[1].startswith(('cut','/')) else ('panel',int(r[1][5:]))
    se=[(float(x.split(':')[0]),x.split(':')[1]) for x in r[8].split()]
    imp=[float(x) for x in r[9].split()]
    bnc=[float(x) for x in r[10].split()] if len(r)>10 else []
    S.append((float(r[0]),src,float(r[4]),float(r[5]),float(r[6]),float(r[7]),se,imp,bnc))
n=0; t0=0; ev=[]
for sec,src,z0,z1,fx,fy,se,imp,bnc in S:
    N=round(sec*24)
    if src[0]=='cut': fr=sorted(f for f in os.listdir(src[1] if src[1].startswith('/') else B+src[1]) if f[:2].isdigit() and f.endswith('.png'))
    else: base=panel(src[1])
    for i in range(N):
        tt=i/24
        if src[0]=='cut':
            hl=src[2]
            if len(hl)==1: k=i//hl[0]
            else:
                acc=0; k=len(hl)-1
                for kk,hv in enumerate(hl):
                    acc+=hv
                    if i<acc: k=kk; break
            k=k%len(fr) if src[3]=='loop' else min(k,len(fr)-1); im=frame(src[1],fr[k])
        else: im=base
        sh=0; sv=0; zb=1.0
        for p in imp:
            d=tt-p
            if 0<=d<0.25: k2=min(int(d*24),5); sv=[10,-5,3,-2,1,0][k2]; sh=[4,-3,2,-1,0,0][k2]
        for p in bnc:
            d=tt-p
            if 0<=d<0.4: zb=1+0.025*math.exp(-d*9)*math.cos(d*30)
        out=cam(im,i/max(N-1,1),z0*zb,z1*zb,fx,fy,sh)
        if sv: out=Image.fromarray(__import__('numpy').roll(__import__('numpy').asarray(out),sv,axis=0))
        for p in imp:   # 切れた瞬間の「光」：1〜2コマだけ白く明るく
            d=tt-p
            if 0<=d<0.09: out=Image.blend(out,Image.new('RGB',out.size,(255,250,240)),0.28 if d<0.045 else 0.12)
        out.save(f'{OUT}{n:05d}.jpg',quality=90); n+=1
    for t,nm in se: ev.append((t0+t,nm))
    t0+=sec
dur=t0
ins=['-i',A+'bgm.wav']; flt=['[0:a]volume=0.25,atrim=0:%f,aloop=loop=-1:size=2e9,atrim=0:%f,afade=t=out:st=%f:d=1[b]'%(dur,dur,dur-1)]
for j,(t,nm) in enumerate(ev):
    ins+=['-i',A+nm+'.wav']; flt.append('[%d:a]volume=0.8,adelay=%d|%d[s%d]'%(j+1,t*1000,t*1000,j))
flt.append('[b]'+''.join('[s%d]'%j for j in range(len(ev)))+'amix=inputs=%d:normalize=0:duration=first[a]'%(len(ev)+1))
subprocess.run(['ffmpeg','-loglevel','error','-y']+ins+['-filter_complex',';'.join(flt),'-map','[a]','-t',str(dur),'/tmp/render_audio.wav'],check=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','24','-i',OUT+'%05d.jpg','-i','/tmp/render_audio.wav','-vf','fade=in:0:8,fade=out:st=%f:d=0.8'%(dur-0.8),'-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-c:a','aac','-b:a','160k','-shortest',MP4],check=True)
print(n,dur,len(ev))
