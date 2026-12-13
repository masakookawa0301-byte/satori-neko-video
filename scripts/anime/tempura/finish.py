"""Mux and re-open the final MP4. Only decoded frames go into the contact print."""
import sys,subprocess as sp,json
from pathlib import Path
from PIL import Image
from film import lengths
w=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
target=out/'煩悩の天ぷら_試作1.mp4'
def tracks(f):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',f]))['streams']
for n,d in enumerate(lengths,1):
    v=tracks(w/f'{n}.mp4')[0]
    assert int(v['nb_frames'])==24*d and v['r_frame_rate']=='24/1'
(w/'cuts.txt').write_text(''.join(f"file '{n}.mp4'\n" for n in range(1,9)))
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',w/'cuts.txt','-i',w/'sound.wav',
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k',
    '-af','volume=2.6dB,alimiter=limit=0.79:level=false:attack=5:release=70:latency=true',
    '-metadata','title=煩悩の天ぷら','-movflags','+faststart',target],check=True)
v,a=tracks(target)
assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==(1280,720,'24/1','960')
assert float(v['duration'])==float(a['duration'])==40
assert (a['sample_rate'],a['channels'])==('48000',2)
timestamps=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',target]).decode().splitlines()
times=[float(s.split(',')[0]) for s in timestamps if s and s[0].isdigit()]
assert len(times)==960 and max(abs(t-i/24) for i,t in enumerate(times))<1e-5
marks=[18,96+22,168+51,312+60,456+42,552+54,624+39,744+54]
sheet=Image.new('RGB',(1280,720),'#faf6ec')
proc=sp.Popen(['ffmpeg','-v','error','-xerror','-i',target,'-map','0:v:0','-vf','scale=416:234','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
for f in range(960):
    b=proc.stdout.read(416*234*3)
    assert len(b)==416*234*3
    if f in marks:
        i=marks.index(f)
        sheet.paste(Image.frombytes('RGB',(416,234),b),(8+424*(i%3)+212*(i>=6),5+238*(i//3)))
assert proc.stdout.read()==b'' and proc.wait()==0
sheet.save(out/'contact.png')
print(target, v['duration'],a['duration'],len(times))
