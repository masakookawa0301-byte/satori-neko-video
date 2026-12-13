import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
R=48000
rng=np.random.default_rng(78)
from pathlib import Path
import json,subprocess as sp,sys
from scipy.io.wavfile import read
from scipy.signal import resample_poly
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import winter_open
folder=Path(sys.argv[1])
sixteen='--trial16' in sys.argv[2:]
fifteen=sixteen or '--trial15' in sys.argv[2:]
fourteen=fifteen or '--trial14' in sys.argv[2:]
revised=fourteen or '--trial13' in sys.argv[2:]
m={'prayer':0,'street':78,'net':126 if revised else 123}
total=181
parts=['market','cut','grill','ending']
if sixteen:
    m={}
    total=0
    parts=['intro','market','head','carve','grill','ending']
for part in parts:
    marks=json.loads((folder/(part+'.json')).read_text())
    n=marks.pop('end')
    m.update({k:total+t for k,t in marks.items()})
    total+=n
m['end']=total
(folder/'cues.json').write_text(json.dumps(m,indent=2))
bus=np.zeros((2000*total,2))
offset=0
def clock(d):return np.arange(round(R*d))/R
def air(t,l,h):
 q=sosfilt(butter(2,[l,h],fs=R,btype='band',output='sos'),rng.normal(size=len(t)))
 return q/np.std(q)
def pan(f,v,p=0):
 i=round((offset+f)*R/24);n=min(len(v),len(bus)-i)
 if np.isscalar(p):p=np.full(n,p)
 bus[i:i+n]+=v[:n,None]*np.stack([np.sqrt(.5-p[:n]*.47),np.sqrt(.5+p[:n]*.47)],axis=1)
def swirl(f,d,vol,lo,hi,p1,p2,power=1.8):
 t=clock(d);q=t/d
 env=np.sin(q*np.pi)**power
 pan(f,air(t,lo,hi)*env*vol,p1+(p2-p1)*q)
def note(f,freq,vol,decay,pos=0,attack=.001):
 t=clock(decay*6)
 pan(f,vol*(1-np.exp(-t/attack))*np.exp(-t/decay)*np.sin(2*np.pi*freq*t),pos)
def pop(f,hz,v,p=0,d=.065,bend=1.1):
 t=clock(5*d);ph=2*np.pi*hz*(t+bend*.022*(1-np.exp(-t/.022)))
 pan(f,v*np.exp(-t/d)*(1-np.exp(-t/.002))*(np.sin(ph)+.16*np.sin(ph*2)),p)
def board(f,v,p=0,scale=1):
 for hz,w,d in [(173,.72,.075),(368,.5,.053),(610,.42,.038),(937,.19,.06),(1860,.17,.034),(3772,.08,.022)]:
  note(f,hz*scale,v*w,d,p)
 t=clock(.19)
 pan(f,(air(t,230,820)*.39+air(t,2200,9900)*.17)*v*np.exp(-t/.016),p)
def splash(f,v,p=0,k=1):
 t=clock(.25);pan(f,v*(air(t,130,900)*.5*np.exp(-t/.032)+air(t,2400,5600)*.22*np.exp(-t/.017)),p)
 pop(f,132*k,v*.92,p,.037)
 for _ in range(8):
  pop(f+rng.uniform(0,1.68),rng.uniform(470,1530)*k,v*rng.uniform(.03,.16),p+rng.uniform(-.12,.12),.011,-.51)
def silks(f,d,v,p1,p2):
 swirl(f,d,v*.31,170,1250,p1,p2)
 swirl(f,d,v*.44,4300,12200,p1,p2,1.1)
 t=clock(d);q=t/d
 pan(f,air(t,1630,4500)*v*.47*np.sin(q*np.pi)**1.3*(1+.21*np.sin(t*321)),p1+(p2-p1)*q)
 for i in range(26):
  u=rng.random()
  pop(f+24*d*u,rng.uniform(650,2570),v*np.sin(u*np.pi)*rng.uniform(.35,1.24),p1+(p2-p1)*u,.008,-.42)
def bell(f,hz,v,d=.3,p=0):
 for ratio,vol in [(1,1),(2.02,.33),(3.02,.14),(4.23,.095)]:
  note(f,hz*ratio,v*vol,d/ratio,p,.004)
# The jars make a small D major pentatonic figure. A wrong way
# glissando before the fourth lid is the purple fish's false start.
def pluck(f,hz,vol,p=0,decay=.32):
 for ratio,w in [(1,1),(2,.46),(3.008,.25),(4.013,.09),(5.034,.055)]:
  note(f,hz*ratio,vol*w,decay/ratio**.65,p,.002)
 swirl(f,.052,vol*.12,800,4400,p,p)
if sixteen:
 # A short koto-like flourish for the painted title. Keep a breath before the bow.
 offset=m['title']
 for f,hz,x in [(1,293.66,-.37),(6,440,-.12),(9,587.33,.08),(12,740,.22),(20,880,.31)]:
  pluck(f,hz,.171 if f!=20 else .152,x,.40)
 board(1,.123,-.23,.8)
 bell(21,1174.66,.059,.56,.25)
 pop(34,382,.088,-.12,.05,-.55)
 pop(38,493,.082,.19,.04,-.48)
 offset=m['wish']
 for hit in (2,8,16):pop(hit,236,.123,.36,.056,.54)
 note(7,880,.056,.17,.46)
 pop(21,540,.19,.56,.065,-.85)
 bell(22,1318.51,.057,.31,.37)
 swirl(26,.63,.022,470,2700,.52,.2)
 pluck(32,739.99,.08,.23)
 offset=m['tip']
 board(0,.071,-.54,1.44)
 swirl(1,.42,.036,350,3200,-.52,.02)
 pop(9,320,.127,-.12,.074,-.55)
 swirl(10,.4,.035,520,1950,-.14,-.23)
for j,(beat,lid,hz) in enumerate([(21,27,370),(15,18,440),(14,17,587.33),(28,32,293.66)]):
 offset=m['jar'+str(j)]
 if sixteen and j==0:
  splash(5,.129,-.09,1.36)
  pop(6,334,.231,-.09,.055,-.62)
  bell(7,740,.069,.2,-.08)
  board(13,.24,-.08,2.36);note(13,2051,.049,.11,-.04)
  swirl(16,.72,.017,240,1620,.33,.03)
  bell(21,987.77,.067,.43,.32)
  continue
 if fifteen:
  # Each new thought has half a second before the old flight phrase.
  if j==0:
   for hit in [1,5]:pop(hit,256,.12,.24,.047,.77)
   note(4,880,.048,.16,.19)
  elif j==1:
   for hit,pitch in [(0,230),(2,248),(4,208),(6,226),(8,176)]:
    pop(hit,pitch,.082,.28,.049,.40)
  elif j==2:
   for hit,pitch in [(0,1397),(3,1568),(6,2093)]:
    note(hit,pitch,.087,.116,-.06)
    note(hit,pitch*2.36,.027,.066,-.06)
  else:
   for t0 in [3,26]:
    note(t0,988,.054,.083,.49)
    note(t0+2,1318.5,.058,.085,.49)
  offset+=12
  beat,lid=[(21,24),(13,16),(12,14),(27,29)][j]
 pluck(0,hz,.135,.27)
 swirl(2,(beat-2)/24,.023,340,2500,.55,-.10)
 if j==3:
  pop(12,396,.16,.3,.065,-.55)
  swirl(14,.31,.033,620,2050,-.1,.53)
  pluck(18,659.26,.11,.35)
 pop(beat,hz*.9,.24,-.07,.055,-.62)
 bell(beat+.8,hz*2,.069,.20,-.08)
 board(lid,.21 if fifteen else .12,-.08,2.36);note(lid,2051,.049,.11,-.04)
offset=m['wicker']
for i,hz in enumerate([587.3,440,370,293.66]):
 pluck(3*i,hz,.113,.37-i*.19)
 board(3*i,.069,-.3+i*.15,1.36)
swirl(16,.36,.039,510,2750,0,-.3)
pop(22,309,.12,.1,.067,-.7)
splash(27,.16,-.1)
offset=m['tie']
swirl(6,.26,.059,560,2800,-.37,.33)
board(13,.23,.08,1.23)
bell(14,880,.10,.38)
offset=m['stone']
for k in ([0,6,12,18] if revised else [0,5,9,14]):
 swirl(k,.19,.061,760,5300,-.41,.42)
 note(k+1,2580,.021,.08)
bell(24 if revised else 19,1479.98,.07,.18,-.18)
offset=m['fish']
# little tail, paw, stubborn look
swirl(0,.24,.021,100,780,.37,.63)
splash(4,.21,.53,1.4)
swirl(6,.23,.058,245,1550,-.13,0)
board(12,.29,0,.78);splash(12,.23,0)
pop(14,360,.105,-.43,.049,-.55)
splash(18,.085,.52,1.3)
splash(26,.10,.56,1.4)
pop(30,574,.23,-.38,.073,-.58);bell(31,1175,.075,.126,-.34)
offset=m['scale']
for k in (0,10):
 silks(k,.32,.096,.44,-.29)
 for j in range(6):board(k+1.15*j,.03,.31-.1*j,3.21+j*.16)
offset=m['neck']
if revised:
 swirl(0,.39,.042,490,3600,.14,-.05)
 note(10,2170,.034,.11)
else:
 silks(2,.26,.142,.27,.17);board(8,.16,.23,1.3)
offset=m['chop']-36
if not revised:swirl(36,.33,.061,580,4400,-.5,-.17)
note(42,2755,.048,.128,-.24);note(42,4100,.023,.07,-.25)
silks(48,.21,.215,-.32,-.39)
board(54,.60,-.27);splash(54,.24,-.27)
board(56.6,.087,-.59,1.12)
if fourteen:
 # Blink to crosses. A descending squeak leaves space before the next cut.
 t=clock(.31)
 pan(56,.146*np.sin(np.pi*t/.31)**.74*np.sin(2*np.pi*(904*t-1020*t*t)),-.64)
 pop(63,205,.116,-.65,.067,-.68)
offset=m['rinse']
silks(0,.36,.13,.21,-.43)
swirl(12 if revised else 10,.71,.066,860,6900,-.18,.18,.47)
for j in range(4):splash((14 if revised else 12)+j*3.7,.097,.05,1+j*.16)
offset=m['side']-66
# two crossing strokes
for start,d,v,p1,p2 in [(68,.645,.234,-.46,.52),(87,.58,.208,-.46,.48)]:
 if revised and start==87:p1,p2=p2,p1
 silks(start,d,v,p1,p2)
 note(start+.8,2860,.035,.093,p1)
 swirl(start+3,d*.89,.048,145,385,p1,p2)
 board(start+d*24,.129,p2,1.47)
silks(104,.44,.194,.61,-.52)
splash(110,.13,-.25,1.27)
# peel, series of tiny releases; final tail lets go
swirl(113,.91,.042,260,1800,-.42,.44,.85)
for j in range(46):
 u=j/46;f=113+22*(u**.89)+rng.uniform(-.2,.2)
 pop(f,310+720*u+rng.uniform(-86,102),.029+.028*u,-.31+.63*u,.019,-.5)
 swirl(f,.043,.024,1040,4720,-.33+.65*u,-.32+.65*u)
pop(135,460,.23,.4,.08,-.68)
swirl(135,.23,.073,240,1620,.45,.51)
splash(142,.294,-.14);board(142,.14,-.13,.83)
splash(144,.164,.36,1.5);pop(146,272,.124,.2,.068,-.42)
if fourteen:
 # Light recoil, two different pitches following the two ends of the fillet.
 pop(138,182,.116,-.38,.058,1.06)
 pop(145,375,.17,.39,.054,-.63)
 pop(148,500,.082,.4,.045,-.55)
offset=m['turn']
swirl(0,.58,.053,280,2100,-.22,.38)
board(14 if revised else 12,.16,.09,.85);splash(14 if revised else 12,.25,.12)
offset=m['return']
for k in [1,21]:
 direction=-1 if revised and k==1 else 1
 silks(k,.61,.189,.45*direction,-.53*direction)
 board(k+15,.139,-.37*direction,1.36)
offset=m['release']-152
silks(154,.73,.228,-.49,.51)
board(171,.124,.5,1.32)
swirl(176,.45,.043,240,1450,0,.07)
pop(184,490,.137,.05,.043,-.56)
silks(185,.37,.084,.03,-.2)
splash(198,.275,-.29);board(198,.15,-.25,.86);splash(202,.21,.24,1.15)
swirl(201,.19,.054,270,2180,0,.03)
board(206,.36,.08,1.43);pop(206,321,.215,.06,.057,-.39)
board(209.8,.093,.21,1.78)
bell(211,880,.092,.49,-.1);bell(214,1320,.076,.49,.18)
if fourteen:
 swirl(182,.44,.049,380,2900,-.5,.48)
 pop(188,648,.169,.4,.061,-.78)
 pop(200,244,.15,-.32,.064,-.72)
 pop(204,389,.18,.44,.072,-.78)
offset=m['ribs']
if sixteen:
 silks(5,.77,.129,.36,-.29)
 board(26,.117,-.25,1.58);splash(26,.108,-.24,1.4)
 offset=m['ribs2']
 silks(3,.69,.143,-.34,.36)
 board(22,.146,.26,1.82);splash(22,.105,.25,1.6)
else:
 silks(0,.57,.151,.36,-.29)
 pop(15,560,.089,-.3,.065,-.42)
offset=m['grill']
r,juwa=read('public/audio/juwa.wav')
hot=resample_poly(juwa.astype(float).mean(axis=1),160,147)
assert r==44100
hot=hot[:2000*93]
hot=hot/np.max(np.abs(hot))*.25
hot[:8000]*=np.linspace(0,1,8000)
hot[-24000:]*=np.linspace(1,0,24000)
pan(0,hot,-.07)
swirl(4,.52,.035,380,1530,.43,0)
board(18,.17,.07,.83);splash(18,.15,.13)
swirl(18,2.85,.051,1400,8100,.18,-.32,.42)
for f in [18,22,32,52,64,73,85]:
 for j in range(4):
  t=clock(.14)
  pan(f+j*rng.uniform(.1,1.76),air(t,1900,11100)*rng.uniform(.04,.16)*np.exp(-t/rng.uniform(.004,.021)),rng.uniform(-.5,.5))
for k,hz in [(47,293.66),(66,440),(78,587.3)]:pluck(k,hz,.08,-.25,.52)
offset=m['bite']
swirl(1,.36,.032,430,2900,.35,-.13)
note(9,1046,.04,.15)
board(20,.134,.09,1.81);pop(20,273,.186,.0,.061,-.44)
for f in [20,26,35,44]:
 t=clock(.13)
 pan(f,air(t,800,5440)*np.exp(-t/.04)*(.103 if f==20 else .047),-.12)
 pop(f+1,153,.094,-.15,.04)
offset=m['belly']
for f,hz in [(12,187),(30,212)]:
 board(f,.109,-.29,.8);pop(f,hz,.19,-.26,.082,.86)
swirl(34,.89,.024,520,1480,-.26,-.12,.8)
if fifteen:
 # A second little appetite, with the same heartbeat as the first wish.
 pop(30,282,.118,.11,.054,-.64)
 pop(34,401,.149,.19,.063,-.68)
 bell(36,880,.069,.21,.22)
 note(40,1320,.052,.16,.23)
 pop(55,512,.079,.14,.038,.98)
offset=m['moon']
swirl(0,5.72,.006,118,1100,-.62,.74,.61)
for j,hz in enumerate([293.66,370,440,587.33]):
 pluck(4+12*j,hz,.118,-.3,.63)
 bell(36+12*j,hz*2,.032,.59,.32)
bell(84,880,.084,1.01,.21);bell(85,1320,.021,.58,.32)
pluck(85,146.83,.081,-.3,.67)
# Short wooden room reflections.
for k in range(2):
 t=clock(.39)
 h=air(t,210,6200)*np.exp(-t/.083);h[:830+k*120]=0
 bus[:,k]+=fftconvolve(bus[:,k],h/np.linalg.norm(h))[:len(bus)]*.121
 bus[:,k]+=air(np.arange(len(bus)),105,1040)*.00135
bus=np.tanh(bus*1.49)*.91
if fourteen:winter_open.score(folder/'opening.wav',steps=(78,85,92,99,106,113,120))
else:winter_open.score(folder/'opening.wav')
if sixteen:
 op=read(folder/'opening.wav')[1]/32768.
 for cue,first,last in [('prayer',0,126),('net',126,181)]:
  clip=op[first*2000:last*2000].copy()
  clip[:192]*=np.linspace(0,1,192)[:,None]
  clip[-1100:]*=np.linspace(1,0,1100)[:,None]
  start=m[cue]*2000
  bus[start:start+len(clip)]=clip
else:bus[:362000]=read(folder/'opening.wav')[1]/32768.
bus[-48000:]*=np.linspace(1,0,48000)[:,None]
write(folder/'sound.wav',R,np.int16(bus*32767))
print(m)
