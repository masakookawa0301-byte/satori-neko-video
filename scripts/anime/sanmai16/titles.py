"""Caption boundaries in local frames. SRT and printed captions share the same cues."""
import json
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np

FONTS=Path(__file__).parent/'fonts'
DARK='#402215'
RED='#a63721'
WARM='#ffefd8'
NAME='さとり猫の煩悩の三枚おろし'
HEAD='煩悩クッキング　第4話'
# start, exclusive end, Japanese, center x/y, size
TEXT={
 'prayer':(12,78,'人の煩悩が、魚に見える。',790,533,51),
 'street':(0,48,'さあ、捕まえに行こか。',640,71,49),
 'wish':(0,42,'「今すぐ、会いたい」',993,494,47),
 'jar0':(16,56,'心が、ふっと軽くなる。',640,77,48),
 'jar1':(0,39,'「嫌われたかも…」',240,74,43),
 'jar2':(0,35,'「もっと、もっと」',233,70,43),
 'jar3':(0,50,'「あと５分だけ…」',266,236,46),
 'tie':(0,29,'さて。',639,638,51),
 'fish':(0,36,'「あと５分」を、三枚に。',775,608,50),
 'toast':(32,62,'じゅううっ。',656,625,48),
 'bite':(0,24,'いただきます。',1070,94,44),
 'belly':(30,60,'…もう一切れ。',824,364,49),
 'moon':(78,138,'悟りは、また明日。',815,426,54)
}
def validate(marks,total):
    pos=list(marks.values())+[total]
    for j,name in enumerate(marks):
        if name in TEXT:
            a,b,*_=TEXT[name]
            assert 0<=a<b<=pos[j+1]-pos[j],(name,b,pos[j+1]-pos[j])

def srt(folder):
    m=json.loads((folder/'cues.json').read_text())
    validate({k:v for k,v in m.items() if k!='end'},m['end'])
    def tc(n):
        seconds,ms=divmod(round(n*1000/24),1000)
        return f'00:{seconds//60:02}:{seconds%60:02},{ms:03}'
    events=[(0,m['prayer'],HEAD+'\n'+NAME)]
    for name,(a,b,text,*_) in TEXT.items():
        events.append((m[name]+a,m[name]+b,text))
    assert all(a<b<=n for (a,b,_),(n,_,_) in zip(events,events[1:]))
    (folder/'sanmai.srt').write_text(''.join(f'{i}\n{tc(a)} --> {tc(b)}\n{text}\n\n' for i,(a,b,text) in enumerate(events,1)).rstrip()+'\n',encoding='utf-8')

@lru_cache(None)
def font(n,face):
    return ImageFont.truetype(str(FONTS/(face+'.ttf')),n*2)

@lru_cache(None)
def lettering(text,n,color=DARK,outline=True,face='Syuku'):
    f=font(n,face)
    x0,y0,x1,y1=f.getbbox(text)
    canvas=Image.new('RGBA',(x1-x0+56,y1-y0+56))
    xy=28-x0,28-y0
    pen=ImageDraw.Draw(canvas)
    if outline:
        pen.text(xy,text,font=f,fill=WARM,stroke_width=12,stroke_fill=WARM)
        canvas=canvas.filter(ImageFilter.GaussianBlur(3.6))
        pen=ImageDraw.Draw(canvas)
    pen.text(xy,text,font=f,fill=color,stroke_width=1 if face=='Syuku' else 0,stroke_fill=color)
    a=np.array(canvas)
    grain=np.random.default_rng(n).normal(0,5,a.shape[:2])
    a[:,:,:3]=np.uint8(np.clip(a[:,:,:3].astype(float)+grain[:,:,None],0,255))
    return Image.fromarray(a).resize(tuple(k//2 for k in canvas.size),Image.Resampling.LANCZOS)

def place(im,stamp,x,y):
    x,y=round(x-stamp.width*.5),round(y-stamp.height*.5)
    assert x>=0 and y>=0 and x+stamp.width<=1280 and y+stamp.height<=720
    im.paste(stamp,(x,y),stamp)

def ink(im,name,frame):
    if name in TEXT:
        a,b,text,x,y,n=TEXT[name]
        if a<=frame<b:
            im=im.copy()
            if name=='moon':place(im,lettering(text,n,'#fff3d2',False),x,y)
            else:place(im,lettering(text,n),x,y)
    return im
if __name__=='__main__':srt(Path(sys.argv[1]))
