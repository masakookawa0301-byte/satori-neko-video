"""Trial 17. Reuse the exposure sheet. Change a thought as the fish doubles back."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'sanmai16'))
from render16 import PARTS,action,encoder,titles
from PIL import ImageFont
from functools import lru_cache

# F464 is both the second notification and the drawing in which the
# purple fish changes direction. No additional time is added to the shot.
PING=26
WORDS={
    'wish':(0,42,'「私だけ見てて」',991,494,51),
    'jar1':(0,39,'「全員に好かれたい」',240,67,41),
    'jar2':(0,35,'「隣より一枚多く」',233,70,43),
    'jar3':(0,PING,'「これで最後」',266,236,49),
    'again':(0,50-PING,'「…もう一本。」',266,236,49),
    'fish':(0,36,'「もう一本」を、三枚に。',775,608,50),
}
@lru_cache(None)
def typeface(size,face):
    folder=HERE/'fonts' if face=='Syuku' else titles.FONTS
    return ImageFont.truetype(str(folder/(face+'.ttf')),size*2)

def configure():
    text={}
    for name,params in titles.TEXT.items():
        text[name]=WORDS.get(name,params)
        if name=='jar3':text['again']=WORDS['again']
    titles.TEXT=text
    titles.font=typeface

def sequence(part):
    pos=0
    marks={}
    for name,im,d in action(part):
        if name=='jar3' and pos-marks.get(name,pos)>=PING:name='again'
        start=marks.setdefault(name,pos)
        yield name,titles.ink(im,name,pos-start),d
        pos+=d
    if part=='market':assert marks['again']-marks['jar3']==PING
    titles.validate(marks,pos)

if __name__=='__main__':
    configure()
    folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True,parents=True)
    encoder.sequence=sequence
    for part in sys.argv[2:] or PARTS:
        if part=='srt':titles.srt(folder)
        else:
            assert part in PARTS
            encoder.run(folder,part)
