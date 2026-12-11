# Blenderの平塗りレンダーを、太い墨線＋淡い水彩＋和紙の見た目にする
# 使い方: python3 scripts/anime/sumi_style.py IN_DIR OUT_DIR
import sys, os, cv2, numpy as np
IN,OUT=sys.argv[1],sys.argv[2]; os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)
H,W=720,1080
paper=None
def make_paper(h,w):
    n=rng.normal(0,1,(h,w)).astype(np.float32)
    n=cv2.GaussianBlur(n,(0,0),1.2)*0.6+cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),12)*3
    fib=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=8,sigmaY=0.8)*1.5
    base=np.array([226,238,246],np.float32)  # BGR 生成り
    return np.clip(base+(n+fib)[...,None]*4,0,255)
for f in sorted(os.listdir(IN)):
    im=cv2.imread(os.path.join(IN,f)); h,w=im.shape[:2]
    if paper is None: paper=make_paper(h,w)
    # 線：色の境目
    lab=cv2.cvtColor(cv2.GaussianBlur(im,(3,3),0),cv2.COLOR_BGR2LAB).astype(np.float32)
    gx=cv2.Sobel(lab,cv2.CV_32F,1,0); gy=cv2.Sobel(lab,cv2.CV_32F,0,1)
    e=np.sqrt((gx**2+gy**2).sum(2)); edge=(e>18).astype(np.uint8)
    edge=cv2.dilate(edge,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(4,4)))
    ink=cv2.GaussianBlur(edge.astype(np.float32),(0,0),1.1)
    # 色：淡く、にじませ、紙に乗せる
    c=im.astype(np.float32)
    c=cv2.GaussianBlur(c,(0,0),2.0)
    gray=c.mean(2,keepdims=True); c=gray+(c-gray)*0.75
    bgmask=(np.abs(im.astype(np.int16)-np.array([214,232,242])).max(2)<8)[...,None]  # 背景色（world）
    wash=paper*(c/255.0)**0.9
    out=np.where(bgmask,paper,wash*0.9+paper*0.1)
    # 墨：少しかすれ
    gr=cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),1.0)
    a=np.clip(ink*(0.85+0.3*gr),0,1)[...,None]
    out=out*(1-a)+np.array([28,26,30],np.float32)*a
    cv2.imwrite(os.path.join(OUT,f),np.clip(out,0,255).astype(np.uint8))
