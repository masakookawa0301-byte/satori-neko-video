"""Check exact SRT timing and extract a short visual proof of the character lines."""
from pathlib import Path
import sys,subprocess,json,re
from PIL import Image,ImageDraw
from render17 import titles,configure
configure()
dst=Path(sys.argv[1])
m=json.loads((dst/'cues.json').read_text())
rows=(dst/'sanmai.srt').read_text().strip().split('\n\n')
def frame(tc):
    h,mm,s,ms=map(int,re.findall('[0-9]+',tc))
    return round(((h*60+mm)*60+s+ms/1000)*24)
assert len(rows)==len(titles.TEXT)+1
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format_tags=title','-of','json',dst/'full.mp4']))
assert titles.HEAD=='煩悩クッキング'
assert meta['format']['tags']['title']==titles.HEAD+' '+titles.NAME
assert rows[0].splitlines()[2:]==[titles.HEAD,titles.NAME]
for i,(name,(a,b,line,*_)) in enumerate(titles.TEXT.items(),1):
    n,tc,printed=rows[i].splitlines()
    assert int(n)==i+1 and printed==line
    assert [frame(t) for t in tc.split(' --> ')]==[m[name]+a,m[name]+b],name
print(len(rows),'text and timing checks passed.')
keys=[('wish',15),('jar1',9),('jar2',8),('jar3',12),('again',6),('fish',19),('belly',42),('moon',99)]
frames=[m[name]+d for name,d in keys]
select='select='+'+'.join(f'eq(n\\,{i})' for i in frames)+',scale=576:324:flags=lanczos'
cmd=['ffmpeg','-v','error','-xerror','-i',dst/'full.mp4','-an','-vf',select,
     '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
sheet=Image.new('RGB',(1164,1396),'#fff0d7')
pen=ImageDraw.Draw(sheet)
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for j,k in enumerate(frames):
        im=Image.frombytes('RGB',(576,324),proc.stdout.read(576*324*3))
        x,y=(j%2)*580+4,j//2*348+4
        sheet.paste(im,(x,y))
        pen.text((x+7,y+328),f'{k/24:.2f}s   F{k}',fill='#47291c')
    assert not proc.stdout.read(1) and proc.wait()==0
sheet.save(dst/'lines.jpg',quality=95,subsampling=0)
