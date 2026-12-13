"""Look for caption collisions and check key poses of the catch and both fillets."""
import sys,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
from titles import TEXT
dst=Path(sys.argv[1])
m=json.loads((dst/'cues.json').read_text())
def filmstrip(file,keys,w,cols):
    selected=[m[key]+i for key,i in keys]
    assert selected==sorted(set(selected))
    h=w*9//16
    result=Image.new('RGB',(cols*(w+4)+4,((len(selected)+cols-1)//cols)*(h+24)+4),'#f5e8d2')
    lab=ImageDraw.Draw(result)
    select='select='+'+'.join(f'eq(n\\,{i})' for i in selected)+f',scale={w}:{h}:flags=lanczos'
    with subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',dst/'full.mp4','-an','-vf',select,
                           '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE) as f:
        for j,frame in enumerate(selected):
            im=Image.frombytes('RGB',(w,h),f.stdout.read(3*w*h))
            x,y=(j%cols)*(w+4)+4,(j//cols)*(h+24)+4
            result.paste(im,(x,y))
            lab.text((x+6,y+h+4),f'{frame/24:05.2f}s    F{frame}',fill='#442a1f')
        assert not f.stdout.read(1) and f.wait()==0
    result.save(dst/file,quality=94,subsampling=0)
filmstrip('story.jpg',[
 ('title',9),('prayer',52),('street',13),('wish',10),('wish',32),('net',39),
 ('tip',7),('tip',17),('jar0',4),('jar0',29),('jar1',11),('jar2',9),('jar3',13),('fish',16),
 ('peel',26),('three',38),('ribs',0),('ribs',16),('ribs',31),('ribs2',17),
 ('toast',45),('bite',13),('belly',40),('moon',100)],512,3)
filmstrip('subtitles.jpg',[('title',8)]+[(key,(a+b)//2) for key,(a,b,*_) in TEXT.items()],512,2)
