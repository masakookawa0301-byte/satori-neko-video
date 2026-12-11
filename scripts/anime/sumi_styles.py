# Blenderのフラット／陰影レンダーから、3つの仕上げを作る
# 使い方: python3 sumi_styles.py FLAT_DIR SHADE_DIR OUT_DIR
import sys, os, cv2, numpy as np
FL,SH,OUT=sys.argv[1:4]
rng=np.random.default_rng(3)
def paper(h,w):
    n=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),1.0)*0.5
    n+=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),14)*3
    n+=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=10,sigmaY=0.7)*1.2
    return np.clip(np.array([222,236,246],np.float32)+n[...,None]*4,0,255)
P=None; GR=None
def lines(im,th=16,k=4):
    lab=cv2.cvtColor(cv2.GaussianBlur(im,(3,3),0),cv2.COLOR_BGR2LAB).astype(np.float32)
    e=np.sqrt(sum((cv2.Sobel(lab,cv2.CV_32F,1,0)**2+cv2.Sobel(lab,cv2.CV_32F,0,1)**2).sum(2) for _ in [0]))
    m=(e>th).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),1.0)
for f in sorted(os.listdir(FL)):
    fl=cv2.imread(f'{FL}/{f}'); sh=cv2.imread(f'{SH}/{f}'); h,w=fl.shape[:2]
    if P is None: P=paper(h,w); GR=cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),1.0)
    bg=(np.abs(fl.astype(np.int16)-np.array([249,244,238])).max(2)<10)  # world色(BGR)
    c=fl.astype(np.float32)
    ink=lines(fl)
    # 陰影：shadeの明るさを flat と比べ、暗い所を1段だけ落とす
    lum_f=cv2.cvtColor(fl,cv2.COLOR_BGR2GRAY).astype(np.float32)+1; lum_s=cv2.cvtColor(sh,cv2.COLOR_BGR2GRAY).astype(np.float32)+1
    r=lum_s/lum_f; r=r/np.median(r[~bg]) if (~bg).any() else r
    shadow=(cv2.GaussianBlur(r,(0,0),2)<0.80).astype(np.float32)
    for name in ['A_墨線フラット','B_墨線＋影1段','C_水彩にじみ']:
        os.makedirs(f'{OUT}/{name}',exist_ok=True)
        if name.startswith('A'):
            col=cv2.GaussianBlur(c,(0,0),1.5); a=ink; s=None
        elif name.startswith('B'):
            col=cv2.GaussianBlur(c,(0,0),1.5); s=cv2.GaussianBlur(shadow,(0,0),1.5); col=col*(1-0.22*s[...,None]); a=ink
        else:
            col=cv2.GaussianBlur(c,(0,0),5)  # にじみ
            s=cv2.GaussianBlur(shadow,(0,0),6); col=col*(1-0.18*s[...,None])
            # 色の縁が濃くなる水彩らしさ
            edge=cv2.GaussianBlur(lines(fl,10,2),(0,0),3); col=col*(1-0.12*edge[...,None])
            a=ink*0.75
        gray=col.mean(2,keepdims=True); col=gray+(col-gray)*0.8
        out=P*(col/255.0)**0.85
        out=np.where(bg[...,None],P,out*0.92+P*0.08)
        aa=np.clip(a*(0.8+0.35*GR),0,1)[...,None]
        out=out*(1-aa)+np.array([30,28,32],np.float32)*aa
        cv2.imwrite(f'{OUT}/{name}/{f}',np.clip(out,0,255).astype(np.uint8))
