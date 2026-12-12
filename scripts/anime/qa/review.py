"""Review only. Compare poses, inspect joins and measure sudden jumps."""
import sys,csv,subprocess as sp,json
from pathlib import Path
from PIL import Image,ImageDraw


movie,table,out=map(Path,sys.argv[1:4])
out.mkdir(parents=True,exist_ok=True)
if not __debug__:
    raise RuntimeError('Run the checker without -O so all validation is enabled')
marks=json.loads(table.read_text())
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
def require(condition,message):
    if not condition: raise SystemExit('検品エラー　'+message)
v=next((s for s in meta if s['codec_type']=='video'),None)
a=next((s for s in meta if s['codec_type']=='audio'),None)
require(v is not None,'映像トラックなし')
require(a is not None,'音声トラックなし')
require((v['width'],v['height'],v['avg_frame_rate'],v['codec_name'])==(1280,720,'24/1','h264'),'1280×720・24fps・H.264を確認')
require(a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2,'48kHzのステレオAACを確認')
require(abs(float(v['duration'])-float(a['duration']))<1/24,'映像と音声の長さに1コマ以上の差')
require(marks['end']==int(v['nb_frames']),'フレーム表と動画の枚数が不一致')
require(sorted(set(marks.values()))==list(marks.values()) and next(iter(marks.values()))==0,'フレーム表の順序または開始値が不正')
ff=['ffmpeg','-v','error','-xerror','-i',str(movie),'-an','-vf','scale=320:180:flags=area','-pix_fmt','rgb24','-f','rawvideo','-']
binary=(out/'delta').resolve()
sp.run(['g++','-std=c++17','-O2','-Wall','-Wextra',Path(__file__).with_name('delta.cpp'),'-o',binary],check=True)
with (out/'all.csv').open('w') as csvfile,sp.Popen(ff,stdout=sp.PIPE) as decode:
    sp.run([binary],stdin=decode.stdout,stdout=csvfile,check=True)
    assert decode.wait()==0
with (out/'all.csv').open() as csvfile:
    rows=[{k:float(val) for k,val in r.items()} for r in csv.DictReader(csvfile)]
assert len(rows)==marks['end']
indices=range(1,len(rows))
poses=[0]+[i for i in indices if rows[i]['mae']>.65 or rows[i]['changed_percent']>.4]
peaks=sorted([i for i in poses if i not in marks.values()],key=lambda i:-rows[i]['mae'])[:18]
flips=[]
for i in range(marks['fish']+1,marks['three']):
    a,b=rows[i-1]['purple_x'],rows[i]['purple_x']
    if min(a,b)>=0 and abs(a-b)>36:flips.append(i)
single=[i for i,j in zip(poses,poses[1:]) if j==i+1]
print(movie,'frames',len(rows),'detected poses',len(poses))
print('Unmarked changes, descending MAE:',peaks,'check one-frame candidates:',single)
print('Purple centroid jumps (pixels >36/320), inspect each:',flips)
print('Check the contact sheets; clean metrics cannot certify a cut.')
# Absolute and relative onion skins are confined to review sheets.
bounds=list(marks.values())[1:-1]
keys=sorted(set(bounds+peaks+flips+single))
needed={j for i in keys for j in [max(0,i-3),i-1,i,min(i+3,len(rows)-1)]}
needed.update(poses)
frames={}
with sp.Popen(ff,stdout=sp.PIPE) as decode:
    for i in range(len(rows)):
        raw=decode.stdout.read(320*180*3)
        if i in needed:frames[i]=Image.frombytes('RGB',(320,180),raw)
    assert decode.wait()==0
def savegrid(name,images,cols,width):
    height=width*9//16
    sheet=Image.new('RGB',(cols*width,((len(images)+cols-1)//cols)*(height+16)),(245,241,229))
    draw=ImageDraw.Draw(sheet)
    for j,(lab,im) in enumerate(images):
        x=j%cols*width;y=j//cols*(height+16)
        sheet.paste(im.resize((width,height)),(x,y))
        draw.text((x+3,y+height),lab,fill='#362a25')
    sheet.save(out/(name+'.jpg'),quality=93)
for k in range(0,len(keys),8):
    strip=[]
    for i in keys[k:k+8]:
        prev=frames[i-1]
        for j in [max(0,i-3),i-1,i,min(i+3,len(rows)-1)]:strip.append((str(j),frames[j]))
        strip.append(('review overlay %d'%i,Image.blend(prev,frames[i],.5)))
    savegrid('join-%02d'%(k//8),strip,5,215)
for k in range(0,len(poses),48):
    savegrid('poses-%02d'%(k//48),[(str(i),frames[i]) for i in poses[k:k+48]],6,183)
pairs=[]
for left,right in [('fish','scale'),('fish','chop'),('side','return'),('peel','turn'),('three','ribs'),('grill','toast')]:
    a=marks[left];b=marks[right]
    pairs.extend([(left,frames[a]),(right,frames[b]),('reference',Image.blend(frames[a],frames[b],.5))])
savegrid('reference',pairs,3,264)

# Report the five sync cues on the final mux, including the AAC encoder delay.
# The offsets are specific to this edit. A new edit can provide sync.json.
import numpy as np
sync=table.with_name('sync.json')
offsets=json.loads(sync.read_text()) if sync.exists() else dict(chop=18,peel=38,turn=14,grill=18,bite=20)
audio=sp.check_output(['ffmpeg','-v','error','-xerror','-i',movie,'-vn','-ac','2','-ar','48000','-f','f32le','-'])
samples=np.frombuffer(audio,np.float32).reshape(-1,2)
with (out/'sound.csv').open('w') as f:
    print('event,expected,peak,offset',file=f)
    for name,local in offsets.items():
        i=marks[name]+local
        region=samples[(i-2)*2000:(i+3)*2000].reshape(5,2000,2)
        delta=int(np.argmax(np.mean(region**2,axis=(1,2))))-2
        print(name,i,i+delta,delta,sep=',',file=f)
        if delta:print('Review sound',name,delta,'frames')
