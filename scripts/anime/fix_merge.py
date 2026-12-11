# 01_fix を土台に、02以降は 01 との差が大きい所（煩悩・瓶・表情）だけ重ねる
import cv2, numpy as np, os
B='/home/user/satori-neko-video/anime_work/04_sanmai/'
for c in ['cut04','cut05','cut06','cut07']:
    o='/tmp/fixed/'+c+'/'; os.makedirs(o,exist_ok=True)
    ref=cv2.imread(B+c+'/01.png').astype(np.float32); fix=cv2.imread(B+c+'/01_user.png') if os.path.exists(B+c+'/01_user.png') else cv2.imread(B+c+'/01_fix.png').astype(np.float32)
    cv2.imwrite(o+'01.png',fix)
    for f in ['02.png','03.png','04.png']:
        im=cv2.imread(B+c+'/'+f).astype(np.float32)
        d=cv2.GaussianBlur(np.abs(im-ref).max(2),(0,0),3)
        m=(d>45).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
        n,lab,st,_=cv2.connectedComponentsWithStats(m); k=np.zeros_like(m)
        for i in range(1,n):
            if st[i,4]>2500: k[lab==i]=1
        k=cv2.dilate(k,np.ones((31,31),np.uint8)); a=cv2.GaussianBlur(k.astype(np.float32),(0,0),6)[...,None]
        cv2.imwrite(o+f,(im*a+fix*(1-a)).clip(0,255).astype(np.uint8))
print('ok')
