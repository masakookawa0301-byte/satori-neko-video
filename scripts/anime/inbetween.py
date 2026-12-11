# 要所の絵(キー)の間を、オプティカルフローで中割りして <cut>_ib/ に連番で書き出す
# 使い方: python3 inbetween.py cut12a_bl "0.12,0.35,0.7"   （キー間ごとの t を ; で区切る。1つなら全区間共通）
import cv2, numpy as np, sys, os
B='/home/user/satori-neko-video/anime_work/04_sanmai/'
cut=sys.argv[1]; spec=sys.argv[2].split(';')
keys=sorted(f for f in os.listdir(B+cut) if f[:2].isdigit() and f.endswith('.png'))
out=B+cut+'_ib/'; os.makedirs(out,exist_ok=True)
for f in os.listdir(out): os.remove(out+f)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST+2); dis.setFinestScale(0); dis.setPatchSize(12); dis.setPatchStride(3); dis.setGradientDescentIterations(50); dis.setVariationalRefinementIterations(10)
def flow(a,b):
    s=0.25; ga=cv2.resize(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),None,fx=s,fy=s); gb=cv2.resize(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),None,fx=s,fy=s)
    f=dis.calc(ga,gb,None); f=cv2.GaussianBlur(f,(0,0),2)
    return cv2.resize(f,(a.shape[1],a.shape[0]))/s
def warp(img,fl,t):
    h,w=img.shape[:2]; x,y=np.meshgrid(np.arange(w),np.arange(h)); x=x.astype(np.float32); y=y.astype(np.float32)
    return cv2.remap(img,x-t*fl[...,0],y-t*fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
n=1
for i in range(len(keys)):
    a=cv2.imread(B+cut+'/'+keys[i]); cv2.imwrite(f'{out}{n:02d}.png',a); n+=1
    if i==len(keys)-1: break
    b=cv2.imread(B+cut+'/'+keys[i+1]); ts=[float(v) for v in (spec[i] if len(spec)>1 else spec[0]).split(',') if v]
    f01=flow(a,b); f10=flow(b,a)
    for t in ts:
        wa=warp(a,f01,t); wb=warp(b,f10,1-t)
        # 背中合わせのボケを減らす：近い方を強めに
        w=float(np.clip((t-0.35)/0.3,0,1)); m=(wa.astype(np.float32)*(1-w)+wb.astype(np.float32)*w)
        cv2.imwrite(f'{out}{n:02d}.png',m.clip(0,255).astype(np.uint8)); n+=1
print(cut,n-1)
