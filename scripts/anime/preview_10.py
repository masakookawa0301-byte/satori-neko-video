"""第4話 試作10の再編集用。リポジトリ直下から未使用の出力名を指定する。
python3 scripts/anime/preview_10.py new.mp4
必要なものは FFmpeg、Pillow、NumPy、SciPy。shot() の並びがこの版の秒数表。
コマ番号、保持フレーム数、任意の撮影位置やパーツ配置で各ポーズを指定する。
"""
import argparse
import tempfile
from pathlib import Path
from PIL import Image
import wave, subprocess as sp
import numpy as np
from functools import lru_cache

root=Path('anime_work/04_sanmai')
from PIL import ImageDraw, ImageFilter
F=24
W,H=1280,720
rate=44100
@lru_cache(None)
def wav(name):
    with wave.open('public/audio/'+name+'.wav') as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(2,2,rate)
        return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float).reshape(-1,2)/32768
@lru_cache(8)
def cel(src,k):
    return Image.open(root/src/f'{k:02d}.png').convert('RGB')
def part(src,w):
    # Chroma key from the repository's comp_sanmai.py, limited to the existing food artwork.
    rgb=np.asarray(Image.open(root/'parts'/(src+'.png')).convert('RGB')).astype(np.int16)
    r,g,b=rgb.transpose(2,0,1)
    mx=np.maximum(r,b)
    a=np.clip(255-(g-mx-40)*4,0,255)
    rgb[:,:,1]=np.minimum(g,mx)
    im=Image.fromarray(np.dstack((rgb,a)).astype('uint8'))
    im=im.crop(im.getbbox())
    return im.resize((w,round(w*im.height/im.width)),Image.Resampling.LANCZOS)
def put(base,p,x,y):
    base.paste(p,(int(x-p.width/2),int(y-p.height/2)),p)
fish=part('09_fillet_skinless',575).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
bone=part('08_bone',530)
skin=part('06_fillet_top',575)
slice_=part('11_sashimi',210)
board=Image.open(root/'bg/03.png').convert('RGB')
@lru_cache(10)
def food(k):
    base=board.copy()
    if k==0:
        put(base,skin,768,246)
        put(base,bone,768,509)
        put(base,fish,768,786)
    else:
        put(base,skin,443,318)
        put(base,bone,1093,318)
        for j in range(k):
            put(base,slice_,415+j*139,684-j*8)
    return base
def camera(im,cx,cy,z):
    # 16:9, no optical flow, no blending of adjacent drawings
    w=im.width/z
    h=w*H/W
    x=max(0,min(im.width-w,cx-w/2))
    y=max(0,min(im.height-h,cy-h/2))
    return im.resize((W,H),Image.Resampling.LANCZOS,(x,y,x+w,y+h))
def fit(im,margin):
    # preserve both the feet and the sky in taller compositions
    h=1024-2*margin
    width=round(h*16/9)
    a=np.asarray(im)[margin:1024-margin]
    pad=(width-1536)//2
    return Image.fromarray(np.pad(a,((0,0),(pad,width-1536-pad),(0,0)),mode='reflect')).resize((W,H),Image.Resampling.LANCZOS)

# Separate the existing little heart fish from the sky for the net gag.
@lru_cache(1)
def heart():
    im=cel('cut03',1).crop((918,109,1153,285))
    a=np.asarray(im).astype(float)
    alpha=Image.fromarray((np.clip((abs(a[:,:,0]-176)-12)*10,0,255)).astype('uint8'))
    # keep the whole paper fill behind the ink
    m=Image.new('L',im.size)
    ImageDraw.Draw(m).polygon([(3,146),(6,97),(65,78),(87,43),(157,46),(160,1),(234,2),(234,37),(207,47),(223,81),(182,111),(176,145),(148,174),(26,174)],255)
    from PIL import ImageChops
    alpha=ImageChops.multiply(alpha,m).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    im.putalpha(alpha)
    return im
@lru_cache(3)
def sky(k):
    ans=cel('cut03',k).copy()
    patch=cel('cut03',4).crop((909,99,1165,284))
    mask=Image.new('L',patch.size)
    ImageDraw.Draw(mask).polygon([(2,151),(23,88),(83,66),(94,49),(150,41),(176,2),(246,4),(245,81),(186,159),(133,184),(65,179),(12,167)],255)
    ans.paste(patch,(909,99),mask.filter(ImageFilter.GaussianBlur(2)))
    return ans
def chase(k,x,y,angle):
    bg=sky(k).copy()
    put(bg,heart().rotate(angle,resample=Image.Resampling.BICUBIC,expand=True),x,y)
    return bg

# Overhead insert. Hold the original wrist, reposition the drawn knife on twos,
# then release a portion of the original fillet once the tip has passed it.
block=part('09_fillet_skinless',950).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
hand=part('02_hand_left',495).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
blade=part('12_yanagiba',1320).rotate(-66,expand=True,resample=Image.Resampling.BICUBIC)
@lru_cache(None)
def portion(j,whole=False):
    p=block.copy()
    a=np.asarray(p.getchannel('A')).copy()
    y,x=np.indices(a.shape)
    u=x+185-(y+350-520)*.445
    lo,hi=[(958,2000),(806,958),(654,806),(-2000,654)][j]
    if whole:lo=-2000
    a[(u<lo)|(u>=hi)]=0
    # ink edge on the cut surface
    data=np.array(p)
    data[(u<lo+4)|(u>=hi-4),:3]=(89,52,34)
    data[:,:,3]=a
    return Image.fromarray(data)
def carve(hit,phase):
    base=board.copy()
    n=hit+(phase>=3)
    x=958-152*hit
    base.paste(portion(n,True),(185,350),portion(n,True))
    for j in range(n):
        p=portion(j)
        dx,dy=[(95,16),(171,53),(245,81)][j]
        if j==hit:
            dx=int(dx*{3:.48,4:1.07,5:1,6:1}[phase])
            dy+={3:-42,4:12,5:-4,6:0}[phase]
        base.paste(p,(185+dx,350+dy),p)
    put(base,hand,x-415,240)
    if phase<5:
        dy=[-34,42,184,485,685][phase]
        # The leftmost point is the tip, at the top of the rotated layer.
        base.paste(blade,(round(x-161+.445*dy),136+dy),blade)
    return base

# Use the original steam drawings as an ink overlay on the seared fillet.
@lru_cache(4)
def steam(k):
    a=np.array(cel('loop/steam',k).crop((535,125,1010,890)).convert('L')).astype(float)
    m=Image.fromarray(np.clip((229-a)*2.2,0,160).astype('uint8'))
    return m.resize((103,174),Image.Resampling.LANCZOS)
def grill(k,phase):
    base=cel('cut15_v3',k).copy()
    if phase>0:
        for j,(x,y) in enumerate([(632,490),(722,473),(814,488)]):
            t=phase-j
            if t<1:continue
            mask=steam(1+(t+2*j)%4)
            base.paste((112,70,43),(x,y-min(t,6)*4,x+103,y+174-min(t,6)*4),mask)
    return base

def layout(i,k,params):
    if i=='net':
        return camera(chase(k,*params) if params else cel('cut03',k),852,422,1.17)
    if i=='split':
        return camera(carve(k,params),792,500,1.21)
    if i=='grill':
        return camera(grill(k,params),750,682,2.78)
    if i=='three':
        return camera(food(0),768,512,1.0)
    if i=='board':
        if not params: return camera(food(k),763,525,1.085)
        b=board.copy()
        put(b,bone,1093,318)
        for j in range(6):
            put(b,slice_,415+j*139,684-j*8)
        x,y,angle=params
        put(b,skin.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC),x,y)
        return camera(b,763,525,1.085)
    im=cel(i,k)
    if i=='cut01': return fit(im,14)
    if i=='cut08' and not params:return fit(im,8)
    return camera(im,*params)
# Hand-timed exposure sheet in 24fps. Each row is held as one drawing.
frames=[]
marks={}
def shot(label,src,spec,view=None):
    marks[label]=sum(x[3] for x in frames)
    for k,d,*v in spec:
        frames.append((src,k,v[0] if v else view,d))
shot('dream','cut01',[(1,9),(2,6),(3,6),(2,6),(1,6),(2,6),(3,3)])
shot('chase','net',[
 (1,8,(1035,197,0)),(1,3,(1016,217,6)),(2,2,(1001,230,10)),
 (3,2,(1053,174,-5)),(3,3,(1122,142,-15)),(3,3,(1151,151,-17)),
 (2,3,(1155,162,-15)),(1,6,(1155,162,-15)),
 (1,3,(1125,152,-4)),(1,2,(1080,161,5)),(2,2,(1002,200,14)),
 (3,2,(941,268,18)),(4,2),(5,3),(4,3),(5,8)])
shot('love','cut04_v2',[(1,10),(2,3),(3,3),(4,12)],(674,524,1.51))
shot('work','cut05_v2',[(1,7),(2,3),(3,3),(4,8)],(708,468,1.33))
shot('coin','cut06_v2',[(1,6),(2,2),(3,2),(4,7)],(716,403,1.44))
shot('sleep','cut07_v2',[(1,7),(2,3),(1,7),(2,2),(3,3),(4,11)],(709,428,1.47))
shot('basket','cut08',[(1,3),(2,3),(3,3),(2,3),(1,3),(2,3),(3,6)],(766,309,1.49))
shot('tie','cut09',[(1,7),(2,3),(3,3),(4,13)],(767,638,1.76))
shot('stone','cut10',[(k,d) for k,d in [(1,3),(2,2),(3,2),(2,2),(1,3),(2,2),(3,2),(2,2),(1,3)]],(754,522,1.04))
shot('fish','cut11',[(1,9),(2,8),(3,2,(769,565,1.12)),(3,2,(769,539,1.12)),(3,9)],(769,549,1.12))
shot('head','cut12a_v3',[(1,11),(2,2),(3,2),(4,2,(739,553,1.105)),(4,2,(739,530,1.105)),(4,6)],(739,539,1.105))
shot('belly','cut12b_v3',[(1,5),(2,3),(3,2),(4,6)],(855,517,1.31))
shot('back','cut12c_v3',[(1,4),(2,2),(3,2),(4,6)],(844,589,1.50))
shot('lift','cut12d_v3',[(1,4),(2,2),(3,9,(850,455,1.21)),(4,2,(822,400,1.115)),(4,2,(822,388,1.115)),(4,10,(822,393,1.115))],(844,589,1.50))
shot('fan','three',[(0,21)])
shot('slice','split',[(n,d,j) for n,ds in enumerate([(6,2,2,2,2,3),(2,2,2,2,2),(2,2,2,2,2,2,7)]) for j,d in enumerate(ds)])
shot('plate','board',[(3,2),(4,2),(5,2),(6,6),(6,2,(470,285,7)),(6,2,(554,228,9)),(6,2,(719,104,6))])
shot('fire','cut15_v3',[(1,2,(752,722,1.765)),(1,2,(752,695,1.765)),(1,10)],(752,706,1.765))
shot('sizzle','grill',[(1,3,x) for x in (0,1,2,3,4)]+[(2,3,x) for x in range(5,16)])
shot('done','cut15_v3',[(2,13)],(752,706,1.765))
shot('taste','cut17_v3',[(1,10),(2,9),(1,8),(2,21,(724,532,2.10))],(750,604,1.44))
shot('full','cut18_v3',[(1,38)],(918,577,1.13))
shot('moon','cut19_v3',[(1+(t>=5)+(t>=10)+(t>=16),3,(768,y,1.0)) for t,y in enumerate([592,592,592,592,592,590,587,583,577,570,562,552,541,529,516,503,490,478,466,456,447,440,435,432,432,432,432,432])])
duration=sum(row[3] for row in frames)
samples=round(duration/F*rate)
if __name__=='__main__':
    print({label:(t,round(t/F,3)) for label,t in marks.items()},duration,duration/F,flush=True)

def render(movie):
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','pipe:0','-vf',f'fade=in:0:5,fade=out:{duration-16}:16,scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-threads','2','-crf','17','-tune','animation','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an',movie]
    enc=sp.Popen(cmd,stdin=sp.PIPE)
    # Color timing for a warm paper white, deep brown ink and a little more
    # separation between the cool fish and warm board. No temporal filters.
    ramp=[0,55,130,180,222,246,255]
    curves=[[22,51,125,181,226,249,255],[14,43,115,170,213,241,252],[11,39,113,165,206,235,247]]
    lut=np.concatenate([np.interp(np.arange(256),ramp,c) for c in curves]).round().astype('uint8').tolist()
    f=0
    for i,k,params,d in frames:
        if f in marks.values():print(f,i,flush=True)
        im=layout(i,k,params).point(lut)
        raw=im.tobytes()
        for _ in range(d):enc.stdin.write(raw)
        f+=d
    enc.stdin.close()
    assert enc.wait()==0 and f==duration


def mix_and_mux(movie, track, output):
    from scipy.signal import resample_poly, butter, sosfilt
    import json
    bgm=wav('bgm')
    music=np.tile(bgm,(1+samples//len(bgm),1))[:samples]
    levels=[(0,0),(6,.26),(245,.26),(279,.16),(290,.055),(313,.11),(353,.09),(380,.2),(399,.09),(445,.11),(455,.26),(463,.11),(517,.15),(531,.27),(606,.26),(670,.175),(710,0)]
    audio=music*np.interp(np.arange(samples)*F/rate,*zip(*levels))[:,None]
    rng=np.random.default_rng(108)
    def mix(t,clip,v):
        a=round(t*rate/F)
        b=clip[:samples-a].copy()
        n=min(len(b),750)
        b[-n:]*=np.linspace(1,0,n)[:,None]
        audio[a:a+len(b)]+=v*b
    def play(mark,f,name,v=1,p=1,d=5):
        clip=wav(name)[:int(rate*d)]
        if p!=1:clip=resample_poly(clip,100,round(p*100))
        mix(marks[mark]+f,clip,v)
    def tap(mark,f,v=1,p=1):
        t=np.arange(int(rate*.11))/rate
        a=np.exp(-t*54)*(.36*np.sin(6.28*t*185*p)+.19*np.sin(6.28*t*453*p))+.18*rng.standard_normal(len(t))*np.exp(-t*185)
        mix(marks[mark]+f,np.repeat(a[:,None],2,axis=1),v)
    def draw(mark,f,length,p=1,gain=1):
        # close textured swish, with a short dry transient where the stroke ends
        t=np.arange(round(rate*length/F))/rate
        fac=t/(length/F)
        rnd=rng.standard_normal(len(t))
        a=sosfilt(butter(2,[720*p,4500*p],fs=rate,btype='bandpass',output='sos'),rnd)
        a*=np.sin(fac*np.pi)**1.22*(.12+.25*fac)*(.91+.09*np.cos(t*190))
        mix(marks[mark]+f,np.repeat(a[:,None],2,axis=1),gain)
        play(mark,f+length-.9,'saku',.58*gain,p,.24)
    play('dream',3,'rin',.27,1,2.05)
    play('chase',4,'fuwa',.41,1.7)
    play('chase',14,'poto',.29,1.7)
    play('chase',31,'fuwa',.6,1.66)
    play('chase',39,'pon',.62,1.22)
    for m,beat,p in [('love',16,.92),('work',13,1.05),('coin',10,1.27),('sleep',22,1.40)]:
        play(m,beat-9,'suu',.44,1.95,.82)
        play(m,beat,'poto',.57,p)
        play(m,beat+1,'kachi',.16,p*1.5)
    play('sleep',8,'pochi',.45,1.64)
    play('basket',0,'pon',.58,.81)
    play('basket',6,'pochi',.39,1.17)
    play('basket',13,'pochi',.26,1.6)
    play('tie',7,'suu',.58,1.6,.8)
    play('tie',13,'kachi',.74,1.12)
    for f in [0,9]:draw('stone',f,7,.78,.55)
    play('fish',9,'pochi',.28,1.47)
    play('fish',17,'pon',.58,.87)
    tap('fish',17,.56,.71)
    draw('head',10,5,1.02,.83)
    tap('head',15,1.05,.87)
    play('head',15,'kachi',.33,.83)
    draw('belly',3,8,.94,1.04)
    draw('back',2,7,1.24,1.06)
    tap('back',8,.43,1.24)
    play('lift',0,'suu',.47,1.64,.82)
    play('lift',6,'poto',.48,1.34)
    play('lift',15,'pon',.55,1.09)
    play('fan',0,'rin',.18,1.53,1.27)
    for f,p in [(10,1.18),(23,1.27),(33,1.04)]:
        draw('slice',f-4.5,5,p,.81)
        tap('slice',f,.69,p)
        play('slice',f+2,'pochi',.19,p)
    play('plate',0,'torori',.28,1.6,.72)
    play('plate',8,'fuwa',.35,1.56)
    tap('fire',0,.58,.66)
    play('fire',0,'juwa',.90,1.08,3.35)
    play('sizzle',15,'juwa',.58,1.29,2.38)
    for t in [3,7,17,19,23,36,40,41,45,51,60]:
        ln=round(rate*rng.uniform(.013,.051))
        crack=rng.normal(size=(ln,2))*np.exp(np.linspace(0,-6,ln))[:,None]
        mix(marks['fire']+t,crack,.088)
    play('taste',10,'poto',.46,1.27)
    play('taste',27,'poto',.54,1.04)
    play('full',3,'fuwa',.58,.77)
    play('moon',4,'rin',.31,1.03)
    audio[-rate:]*=np.linspace(1,0,rate)[:,None]
    audio*=.85/np.max(np.abs(audio))
    with wave.open(track,'wb') as w:
        w.setparams((2,2,rate,0,'NONE','not compressed'))
        w.writeframes((audio*32767).astype('<i2').tobytes())
    def measure(fn):
     return json.JSONDecoder().raw_decode(sp.run(['ffmpeg','-hide_banner','-nostats','-i',fn,'-vn','-af','loudnorm=I=-16:LRA=10:TP=-1.8:print_format=json','-f','null','-'],stderr=sp.PIPE,check=True,text=True).stderr.split('[Parsed_loudnorm')[-1].split(']',1)[1].strip())[0]
    a=measure(track)
    print(a)
    flt='loudnorm=I=-16:LRA=10:TP=-1.8:linear=true:measured_I={input_i}:measured_LRA={input_lra}:measured_TP={input_tp}:measured_thresh={input_thresh}:offset={target_offset}'.format(**a)
    sp.run(['ffmpeg','-v','error','-n','-i',movie,'-i',track,'-c:v','copy','-af',flt+f',aresample=48000,atrim=end_sample={duration*2000},asetpts=N/SR/TB','-t',str(duration/F),'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title=煩悩クッキング 第4話「さとり猫の煩悩の三枚おろし」試作10',output],check=True)
    print(measure(output))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output.resolve()
    if output.suffix.lower() != ".mp4" or output.exists():
        parser.error("未使用の .mp4 ファイル名を指定してください")
    with tempfile.TemporaryDirectory(prefix="sanmai10-") as folder:
        movie = str(Path(folder) / "mute.mp4")
        render(movie)
        mix_and_mux(movie, str(Path(folder) / "stereo.wav"), str(output))
