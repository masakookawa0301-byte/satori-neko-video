"""40 seconds, 48 kHz stereo. Original score and Foley. Times in seconds or local frames."""
from pathlib import Path
import sys
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
R=48000
rng=np.random.default_rng(510)
mix=np.zeros((R*40,2))
music=np.zeros_like(mix)
def t(d):return np.arange(round(R*d))/R
def noise(x,lo,hi):
    y=signal.sosfilt(signal.butter(2,(lo,hi),fs=R,btype='bandpass',output='sos'),rng.normal(size=len(x)))
    return y/(y.std()+1.e-9)
def pan(start,y,level,p=0,dst=mix):
    ix=round(start*R)
    n=min(len(y),len(dst)-ix)
    if n<2:return
    dst[ix:ix+n]+=level*y[:n,None]*np.sqrt([1-p,1+p])
def swell(x,r,d):
    return np.minimum(1,x/r)*np.minimum(1,(x[-1]-x)/d)
def sine(phase):return np.sin(2*np.pi*phase)
def env(x,a,b):return (1-np.exp(-x/a))*np.exp(-x/b)
def ping(start,f,volume,length=.17,p=0,wood=0):
    x=t(6*length)
    y=sine(f*x)+.36*sine(f*1.99*x)*np.exp(-x*17)+.28*sine(f*3.12*x)*np.exp(-x*30)
    if wood:y+=noise(x,510,2800)*np.exp(-x*140)*wood
    pan(start,env(x,.0015,length)*y,volume,p)
def gust(start,d,lo,hi,v,p=0):
    x=t(d)
    pan(start,noise(x,lo,hi)*np.sin(np.pi*x/d)**1.5,v,p)
def plop(start,f,d,v,p=0):
    x=t(d)
    y=sine(f*x*(.62+.57*x/d))
    pan(start,y*env(x,.002,d*.21)*swell(x,.001,.01),v,p)
def ring(start,tone,v,dec=1,p=-.18):
    f=440*2**((tone-69)/12)
    x=t(4.3*dec)
    ph=f*(x+.00096*(1-np.exp(-x/.035))+.00007*np.sin(x*26))
    y=sum(a*sine(ph*k*(1+.00026*k*k)+.03*k)*np.exp(-x*(.8+k*.68)/dec)
          for k,a in enumerate([0,1,.45,.235,.29,.09,.055,.09,.046],0) if k)
    y+=.32*noise(x,800,5500)*np.exp(-x*170)
    pan(start,y*swell(x,.002,.25),v,p,music)
def flute(at,key,dur,level):
    x=t(dur)
    f=440*2**((key-69)/12)
    ph=f*(x+.00026*np.sin(30*x)*np.minimum(1,x*2)+.0028*np.exp(-27*x))
    y=sine(ph)+.22*sine(2*ph)+.08*sine(3*ph)+noise(x,700,3300)*.095
    pan(at,y*swell(x,.32,.33)*(.9+.1*sine(4.6*x)),level,.21,music)

# Sparse D minor pentatonic response. Give the two punch lines room.
for at,key,amp in [
 (.06,50,63),(.19,57,56),(.68,65,50),(1.15,69,57),(2.17,67,43),(2.78,62,56),
 (3.65,57,34),(6.29,74,39),(7.08,50,50),(7.39,57,39),(7.84,62,51),
 (8.17,65,35),(9.87,57,49),(10.28,65,44),(10.48,67,45),(11.54,62,45),
 (12.12,57,37),(12.34,62,32),(13.33,50,42),(14.10,57,51),(14.35,62,52),
 (14.62,65,45),(15.47,67,46),(16.16,69,49),(16.96,72,46),(17.46,69,40),
 (18.02,65,42),(18.30,67,40),(19.06,50,55),(19.18,57,42),(19.32,65,44),
 (20.04,69,41),(20.36,72,42),(20.64,74,47),(21.6,69,31),
 (27.67,57,42),(28.04,62,32),(28.67,65,43),(29.41,62,48),(30.24,57,41),
 (31.06,50,47),(31.39,57,35),(32.01,65,33),(32.81,67,42),(33.36,69,36),
 (34.76,67,30),(35.16,65,30),(36.26,62,39),(37.12,57,36),(37.29,62,33),(37.52,69,33),(38.05,74,28)]:
    ring(at,key,amp/1000,1.28 if key<60 else .92)
for at,k,d in [(1.51,57,1.84),(7.4,50,1.35),(11.52,57,1.24),(14.22,62,2.29),(16.45,60,1.46),(19.5,57,1.85),(28.98,57,1.47),(31.32,62,1.65),(33,60,1.85),(34.94,57,1.24),(36.2,50,2.98)]:
    flute(at,k,d,.019)
for ms,a in [(89,.14),(135,.11),(239,.09),(381,.064),(518,.046)]:
    n=ms*48;music[n:]+=a*music[:-n,::-1]
mix+=music*.91
for start in [0,6.3,23.8,31.1,35.2]:gust(start,5,120,490,.004)
# Greeting, tremor, the fall, first squash and rebound
gust(.25,.36,520,2700,.023);ping(.5,830,.04,.04,0,.32)
gust(.89,.46,230,1200,.013)
x=t(1.7);pan(3.46,swell(x,.85,.61)*noise(x,30,87),.035)
for at in (3.66,3.83,4.02,4.12):
    ping(at,1250,.027,.03,-.55,.72)
gust(4.19,.57,130,2450,.073,.32)
x=t(.46)
pan(4.29,sine(842*x-830*x*x)*swell(x,.09,.08),.049,.15)
for at,amp in [(4+18/24,1),(4+32/24,.41)]:
    x=t(.98)
    pan(at,env(x,.002,.2)*sine(46*x+4*(1-np.exp(-x*29))),.41*amp)
    pan(at,env(x,.001,.089)*noise(x,75,1110),.18*amp)
    pan(at,env(x,.008,.26)*noise(x,32,117),.082*amp)
    ping(at,122,.14*amp,.12,0,.48)
    x=t(.59)
    pan(at+.075,env(x,.012,.18)*sine(251*x-76*x*x-2*np.cos(37*x)*np.exp(-x*4)),.141*amp,.17)
for i in range(26):
    ping(4.84+rng.random()*.81,rng.uniform(300,1450),rng.uniform(.01,.031),rng.uniform(.009,.028),rng.uniform(-.8,.8),1.5)
for j in [36,44]:ping(4+j/24,368,.097 if j==36 else .05,.046,.74,1.1)
plop(6.28,1320,.104,.071,.29)
# Lift the tub, pour two arcs of batter with a last drop
for f in (9,17,24):
    ping(7+f/24,310+f*4,.078,.044,-.52,.52)
gust(7.63,.93,75,1060,.038,-.4)
gust(8.26,.53,230,940,.073,-.27)
def spill(at,v):
    x=t(.78)
    pan(at,env(x,.004,.13)*noise(x,145,2350),v)
    pan(at,env(x,.005,.08)*sine(90*x+2.3*(1-np.exp(-x*56))),v*1.47)
    for j in range(54):
        plop(at+.62*rng.random()**2,rng.uniform(310,1660),rng.uniform(.027,.115),rng.uniform(.14,.48)*v,rng.uniform(-.65,.79))
spill(8.75,.125);spill(9.38,.066);spill(10.125,.08)
gust(8.52,2.31,320,1760,.035)
plop(11.375,765,.13,.116);ping(11.75,283,.079,.055,-.55,.7)
# Oil bath at F9, steadily receding crackle
at=13+9/24
gust(12.93,.45,140,960,.038)
ping(13.04,272,.067,.25,.4,.15);spill(at,.12)
x=t(19-at)
y=(noise(x,1500,7300)*.53+noise(x,220,1160)*.44+noise(x,6000,12300)*.21)
pan(at,y*swell(x,.045,.54)*(.040+.115*np.exp(-1.8*x)+.01*sine(x*1.75)),1)
for i in range(760):
    a=rng.uniform(at,18.92)
    v=rng.uniform(.011,.069)*(1 if a<18.4 else .44)
    x=t(.025)
    pan(a,noise(x,1000,9500)*env(x,.00025,rng.uniform(.0009,.004)),v,rng.uniform(-.72,.72))
    if i%7==0:plop(a,rng.uniform(270,1260),rng.uniform(.035,.105),v*.77)
plop(15.98,1130,.16,.081,-.6)
# Basket, bamboo, silence then fracture
ping(19,173,.147,.09,0,.58);gust(18.96,.29,180,2800,.046)
for a in [19.84,20.47,22.53]:
    ping(a,646,.081,.039,-.38,1.12);ping(a+.039,926,.041,.025,-.36,.49)
gust(19.95,.57,240,1800,.032,-.28)
gust(22.73,.28,380,2210,.044)
def crunch(at,amp,n):
    for offset in [0,.009,.031,.068,.142]:
        x=t(.096)
        pan(at+offset,env(x,.00049,.011)*noise(x,630,10600),amp*rng.uniform(.38,1))
        ping(at+offset,rng.uniform(450,1510),amp*.31,.012,0,.93)
    for i in range(n):
        a=at+.37*rng.random()**1.8
        x=t(.041)
        pan(a,noise(x,810,12500)*env(x,.00023,.0053),rng.uniform(.1,.49)*amp,rng.uniform(-.46,.46))
crunch(23,.18,59)
ping(23.01,224,.136,.086,.17,.41)
ping(23.26,392,.059,.11,.28,.26)
for a in (23.67,23.89,24.14):ping(a,1482,.032,.024,.28,.76)
ping(24.92,592,.064,.26,.42,.21);ping(24.93,1186,.022,.27,.27)
crunch(27.125,.125,34)
for f in [36,48,60]:
    crunch(26+f/24,.040*(70-f)/34,13)
ping(29.97,1677,.026,.039,.17,.42)
# Night garden, alternating insects and tea
for a in [31.1,32.34,33.21,34.87,36.25,37.04,38.53,39.16]:
    p=rng.choice([-.63,.72])
    freq=3700 if p>0 else 3140
    for i in range(5 if p>0 else 3):
        x=t(.088)
        pan(a+.113*i,sine(freq*x-1060*x*x+.12*sine(55*x))*np.sin(x*np.pi/.088)**2,.009,p)
for a in [32.12,37.05]:
    gust(a,.76,410,2900,.014,-.47)
    plop(a+.52,468,.089,.028,-.5)
    ping(a+.92,1625,.023,.128,-.43)
gust(34.62,1.24,120,660,.013,-.4)
mix*=swell(t(40),.04,.81)[:,None]
# Small room early reflections, no samples or external recordings.
for d,g in [(.033,.12),(.061,.078),(.112,.041)]:
    k=int(R*d);mix[k:]+=mix[:-k,::-1]*g
mix=np.tanh(mix*2.2)*.81
write(Path(sys.argv[1])/'sound.wav',R,(mix*32767).astype('int16'))
