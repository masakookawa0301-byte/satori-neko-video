"""Create a side-by-side proof at matched action beats, independent of time offsets."""
import subprocess as sp
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw

left,lt,right,rt,dst=map(Path,sys.argv[1:6])
beats=[('stone',6),('neck',4),('chop',27),('side',26),('return',8),('release',12),('three',38),('bite',18)]
start=12
if sys.argv[6:]==['--trial14']:
    start=13
    beats=[('street',23),('neck',8),('chop',16),('chop',26),('side',32),('peel',26),('turn',8),('three',14),('three',40),('grill',21)]
if sys.argv[6:]==['--trial15']:
    start=14
    beats=[('street',2),('jar0',11),('jar1',7),('jar2',9),('jar3',13),('tie',8),('stone',6),('chop',3),('side',14),('release',16),('belly',40)]
sheet=Image.new('RGB',(966,len(beats)*297),(247,240,221))
label=ImageDraw.Draw(sheet)
for j,(video,table) in enumerate([(left,lt),(right,rt)]):
    m=json.loads(table.read_text())
    frames=[m[name]+offset for name,offset in beats]
    flt='select='+ '+'.join(f'eq(n\\,{frame})' for frame in frames)+',scale=480:270:flags=lanczos'
    cmd=['ffmpeg','-v','error','-xerror','-i',video,'-an','-vf',flt,
         '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as f:
        for k,(key,_) in enumerate(beats):
            raw=f.stdout.read(480*270*3)
            x=j*486;y=k*297
            label.text((x+7,y+6),f'v{start+j}    {key}    f{frames[k]}    {frames[k]/24:.2f}s',fill='#3f2725')
            sheet.paste(Image.frombytes('RGB',(480,270),raw),(x,y+24))
        assert not f.stdout.read(1) and f.wait()==0
sheet.save(dst,quality=94,subsampling=0)
