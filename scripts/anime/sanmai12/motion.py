"""10秒試作の作画をもとに、三枚おろしの動きと骨の描写を調整。"""
import ctypes as C, math,random
from math import sin,cos,pi,sqrt
import numpy as np
from PIL import Image,ImageFilter
from pathlib import Path
P,I,S=C.c_void_p,C.c_int,C.c_char_p
def fn(lib,name,rt,*arg):
 f=getattr(lib,name); f.argtypes=arg; f.restype=rt;return f
r=C.CDLL('librsvg-2.so.2'); c=C.CDLL('libcairo.so.2')
load=fn(r,'rsvg_handle_new_from_data',P,S,C.c_size_t,P)
draw=fn(r,'rsvg_handle_render_cairo',I,P,P)
surface=fn(c,'cairo_image_surface_create_for_data',P,P,I,I,I,I)
create=fn(c,'cairo_create',P,P)
drop=fn(c,'cairo_destroy',None,P)
clear=fn(c,'cairo_surface_destroy',None,P)
unref=fn(r,'g_object_unref',None,P)
def raster(buf):
 b=buf.encode();o=load(b,len(b),None); assert o
 a=np.zeros((1440,2560,4),np.uint8)
 sf=surface(a.ctypes.data,0,2560,1440,10240);cr=create(sf)
 assert draw(o,cr)
 drop(cr);clear(sf);unref(o)
 return a
def field(w,h):
 a=np.random.default_rng(w+h).normal(size=(h,w)).astype('f')
 return np.asarray(Image.fromarray(a).resize((2560,1440),Image.Resampling.BILINEAR))
def paper():
 global yy,xx,noise
 y,x=np.indices((1440,2560),dtype=np.int16)
 def fibers(q,s,n):
  k=np.rint(field(640+s,360)*1.16+field(130+s,74)*1.28+field(1920+s,1080)*.68)
  return np.clip(q+k,0,n-1).astype(np.int16)
 yy=fibers(y,1,1440);xx=fibers(x,5,2560)
 noise=field(1600,950)*2+field(350,200)*2+field(80,48)*1.5+field(30,850)*.9
 noise=noise[::2,::2].astype('int16')
def render():
 svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2560" height="1440" viewBox="0 0 1280 720" stroke-linecap="round" stroke-linejoin="round">'+''.join(buf)+'</svg>'
 a=raster(svg)[yy,xx]
 # dry ink broken by paper tooth
 im=np.array(Image.frombytes('RGB',(2560,1440),a.tobytes(),'raw','BGRX').resize((1280,720),Image.Resampling.LANCZOS),dtype='int16')
 tooth=(im[:,:,0]<116)*np.maximum(0,noise-1)*17
 return Image.fromarray(np.clip(im+(noise+tooth)[:,:,None],0,255).astype('uint8'))
buf=[];add=buf.append
ink='#342219';white='#fff6df';sepia='#784136';light='#ffefd5'
def path(d,f='none',w=0,col=ink,op=1):
 add(f'<path d="{d}" fill="{f}" stroke="{col if w else "none"}" stroke-width="{w}" opacity="{op}"/>')
def line(d,w=4,col=ink,o=1):path(d,'none',w,col,o)
def oval(x,y,rx,ry,f=ink,w=0,col=ink,op=1):
 add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{col if w else "none"}" stroke-width="{w}" opacity="{op}"/>')
def g(x=0,y=0,ang=0,s=1,v=None):add(f'<g transform="translate({x} {y}) rotate({ang}) scale({s} {v if v is not None else s})">')
def end():add('</g>')
def grad(name,*cs):
 add('<linearGradient id="'+name+'" x2="0" y2="1">'+''.join(f'<stop offset="{i/(len(cs)-1)}" stop-color="{x}"/>' for i,x in enumerate(cs))+'</linearGradient>')
def pts(ps):return 'M'+' '.join(f'{x:.2f},{y:.2f}' for x,y in ps)
def board():
 buf.clear();add('<defs>')
 grad('wood','#f8d5a7','#ffe7c5','#ffe2ba','#f9d5a6')
 grad('skin','#ba94cd','#d3afdb','#edd0e2','#f8dfe2','#fff0d9')
 grad('flesh','#de8478','#f6b295','#ffd4ae','#ef9d89')
 grad('paw','#fff9e9','#fff6e4','#ffefdb')
 grad('metal','#9e9896','#c3bdb4','#dfdcd0','#fef9ea')
 grad('fin','#ad8ab2','#f3c8be')
 add('</defs><rect width="1280" height="720" fill="#fce8c8"/>')
 path('M-80 58 Q-40 16 85 27 Q850 17 1265 27 L1400 688 Q520 709 -40 695Z','#cb9061',7)
 path('M-80 28 Q530 12 1350 25 L1355 662 Q740 650 -100 665Z','url(#wood)',7)
 rng=random.Random(953)
 for i in range(100):
  x,y=rng.randrange(-400,1300),rng.randrange(34,650)
  l=rng.randrange(50,540)
  line(f'M{x} {y} q{l*.4} {rng.randrange(-8,7)} {l} {rng.randrange(-6,7)}',rng.choice([1.3,1.8,2.8]),'#ba7042',rng.uniform(.08,.32))
 for x,y in [(52,521),(1190,143),(748,617),(170,114)]:
  g(x,y);line('M-254 5 C-112 5 -65 -29 4 -12 S87 4 224 8 M-175 15 Q-75 8 -24 15 T190 18 M-46 -2 Q-20 -11 30 3 Q-9 6 -46 -2',2,'#b97749',.48);end()
 for i in range(24):
  x,y=rng.randrange(1280),rng.randrange(670,690)
  line(f'M{x} {y} l{rng.randrange(14,100)} -1',2,'#7b4426',.6)
def paw(x,y,ang=0,s=1,sq=1):
 g(x,y,ang,s,s*sq)
 path('M-76 -540 Q-60 -173 -81 -119 C-127 -58 -93 -9 -57 -15 C-36 6 -7 3 4 -5 C42 6 68 -3 82 -30 Q98 -64 78 -125 L94 -540','url(#paw)',8)
 line('M-58 -16 Q-73 -46 -51 -65 M4 -6 Q-9 -23 5 -51',5)
 path('M-83 -94 Q-117 -24 -57 -15 Q-33 9 4 -5 Q58 11 80 -30 Q44 -9 7 -21 Q-38 -13 -46 -34 Q-83 -32 -83 -94','#bd8862',0,ink,.16)
 end()
def tail(angle,bridge=True):
 g(964,400,angle)
 path('M-18 -17 C7 -24 40 -137 116 -136 C178 -133 158 -57 107 -18 C195 2 199 99 129 103 Q64 110 -8 19','url(#fin)',8,'#71415f')
 end()
def fins():
 path('M492 281 Q530 243 585 246 Q624 244 646 291 M503 510 Q552 550 590 537 L594 504 M750 467 Q818 509 840 426','url(#fin)',4,'#966683')
 for i in range(3):
  line(f'M{536+i*23} 266 l{36-i*14} -24 M{532+i*14} 521 l19 18',2.8,sepia,.56)

# These are the actual ink & wash cels from the dream. Register all parts
# once in camera coordinates, with two overlapping cuts at the tail joint.
from functools import lru_cache
@lru_cache(None)
def sprite(n):
 import io,base64,town
 data=io.BytesIO()
 town.school[n].save(data,format='PNG')
 return base64.b64encode(data.getvalue()).decode()
def whole(face,angle,delta=0,split=False):
 # A light gill arc and a tucked pectoral fin leave the expression unobscured.
 add('<defs><image id="bonno" x="65" y="168" width="1102" height="454" preserveAspectRatio="none" xlink:href="data:image/png;base64,'+sprite(0)+'"/>')
 for name,x,w in [('left',0,562),('back',562,343),('fluke',876,358)]:
  add(f'<clipPath id="{name}"><rect x="{x}" width="{w}" height="720"/></clipPath>')
 add('</defs>')
 g(903,376,angle*.64);g(-903,-376)
 add('<use xlink:href="#bonno" clip-path="url(#fluke)"/>')
 end();end()
 add('<use xlink:href="#bonno" clip-path="url(#back)"/>')
 if split:
  oval(562,382,33,200,'#fbbaa1',5,'#86516a')
  oval(560,383,10,14,white,3,sepia)
  line('M565 212 Q531 277 555 354 M555 414 Q535 497 565 561',3,sepia,.8)
 g(-delta,delta*.17,-delta*.025)
 add('<use xlink:href="#bonno" clip-path="url(#left)"/>')
 line('M494 290 Q551 364 493 463',5,'#95638d',.62)
 path('M513 424 Q547 388 566 398 Q559 437 542 442Z','#ecc7db',4,'#966085',.8)
 if split:line('M562 187 L562 583',6,'#784562')
 end()
def knife(x,y,ang,scale=1):
 # tip is the pivot, wrist continues off bottom of the composition
 g(x,y,ang,scale)
 path('M0 0 Q32 186 15 389 L-92 389 Q-99 146 0 0Z','url(#metal)',7)
 path('M-2 15 Q-9 197 -19 381 L-84 382 Q-83 142 -2 15','#9b918c',0,ink,.52)
 line('M-2 55 Q8 244 -1 374',5,white)
 line('M-68 301 L-64 218 M-65 206 l4 -26',3,white,.8)
 path('M-70 394 L-60 698 Q-18 718 16 699 L12 395Z','#d99251',7)
 line('M-41 445 L-32 659 M-22 448 l6 113',3,sepia)
 path('M-75 390 L12 389 L10 438 L-72 438Z','#4a3831',5)
 line('M-68 404 L-3 403',4,'#b2a189')
 path('M-231 904 L-151 543 Q-137 468 -74 466 Q-31 436 7 468 Q48 482 27 518 Q48 548 21 570 Q26 622 -50 627 L-66 952','url(#paw)',8)
 line('M27 518 Q5 497 -31 516 M21 570 Q-3 552 -33 570 M-76 467 Q-49 460 -21 483',5)
 end()
def shape(u):
 return (1-.90*u**1.45)*(1+.20*sin(pi*u*1.35))*(1-.17*math.exp(-32*u))
def Pnt(u,v,lift,tip,bend,roll=0):
 x=370+610*u+30*v*v*(1-u)**2
 arc=sin(pi*u)
 y=400-lift*(1-u)-tip*u-bend*arc
 h=135*shape(u)
 x+=42*arc*roll+18*roll*(1-u)
 y+=h*v*(1-.29*roll*(1-u)) + 14*roll*sin(2*pi*u+.7)*v
 return x,y
def fillet(lift=0,tip=0,bend=0,roll=0,skin=True,a=0,b=0):
 def p(u,v):return Pnt(u,v,lift,tip,bend,roll)
 us=[i/36 for i in range(37)]
 def ribbon(v,w):
  return pts([p(u,v) for u in us]+[p(u,w) for u in us[::-1]]+[p(0,w+(v-w)*i/16) for i in range(17)])+'Z'
 outer=ribbon(-1,1)
 path(outer,'url(#flesh)',6.7)
 line(pts([p(u,.02) for u in us]),5,'#c46557')
 for j in range(12):
  u=.02+j*.078
  for d in [1,-1]:
   ps=[p(u+.095*sin(i*pi/24)*(1-u*.4),d*(.04+.07*i)) for i in range(13)]
   line(pts(ps),5.6,white,.75)
   line(pts([(x+5,y) for x,y in ps]),2.4,'#bd6759',.72)
 if skin:
  def edge(u):
   return .97-.105*(u<a)-(.01+roll*.95)*(1-u)**.7
  def top(u):
   return -.99+.10*(u>1-b)
  boundary=[p(u,top(u)) for u in us]+[p(u,edge(u)) for u in us[::-1]]
  boundary+=[p(0,edge(0)+(top(0)-edge(0))*i/18) for i in range(19)]
  path(pts(boundary)+'Z','url(#skin)',5.7)
  add('<clipPath id="surface"><path d="'+pts(boundary)+'Z"/></clipPath><g clip-path="url(#surface)">')
  line(pts([p(u,top(u)+.13) for u in us[2:25]]),8,'#866897',.54)
  line(pts([p(u,top(u)+.22) for u in us[4:14]]),5.8,white,.89)
  for j in range(3):
   for i in range(6-j):
    u=.15+i*.105+j*.034
    v=top(u)+.4+j*.266
    line(pts([p(u+.025*sin(pi*z/8),v+z*.027) for z in range(9)]),4,'#70475e',.62)
  line(pts([p(u,edge(u)-.13) for u in us[6:29]]),3,'#9d5050',.64)
  end()
  line(pts([p(u,edge(u)+.05) for u in us[1:16]]),3.4,light,.76)
  path(pts([p(0,-.97)]+[p(.045*sin(i*pi/16),-.97+i*.12) for i in range(17)]+[p(0,.95-i*.12) for i in range(17)]),'#f5aa92',4)
  if roll>.10:
   for i in range(4):
    u=.05+.08*i
    line(pts([p(u+.03*j/6,edge(u)+.035+(1-edge(u)-.07)*j/6) for j in range(7)]),4,white,.85)
def bones(k=0,wave=0):
 g(0,-k)
 tail(wave*.75,False)
 # Short neural spines dorsally, curved ribs around the abdominal cavity,
 # smaller haemal spines along the tail end. Taper towards the caudal fin.
 for j in range(16):
  t=.045+.058*j; x=370+598*t
  for d in [-1,1]:
   rib=d>0 and j<7
   h=(116 if rib else 72 if d<0 else 53)*shape(t)
   y=400+d*h+wave*sin(t*pi*2)*.24
   slide=24 if rib else 33 if j<12 else 18
   arc=52 if rib else slide*.62
   path(f'M{x-6} 400 Q{x+arc} {400+d*h*.5} {x+slide} {y} Q{x+slide-5} {y+2*d} {x+slide-6} {y-d*6} Q{x+arc-10} {400+d*h*.48} {x-13} 400Z',white,3)
 path('M381 382 Q718 390 969 391 Q994 402 967 411 Q611 410 381 419 Q357 410 370 388Z',white,5)
 for i in range(16):
  x=389+i*36;line(f'M{x} {386+i*.62} q10 12 0 {29-i*1.1}',3.6,sepia)
 end()
def shadow(x,y,rx=360,ry=120):
 for i in range(4):
  oval(x,y+i*6,rx-i*9,ry-i*4,'#8f4c28',op=.033)
def spark(x,y,t,s=1):
 if t<=0:return
 g(x,y,0,s)
 for a in [0,120,240]:
  g(0,0,a);oval(0,-18-t*9,max(1,7-t),max(1,18-t*2),white,2.6,sepia,.98);end()
 end()
def fishshot(i):
 # one's expression changes in a held pose
 a=[-5,5,15,8,-10,-26,-15,9,19,14,7,12,4,-11,6,0][i]
 px=[-155,-120,-50,86,205,323,286,302,300,298,297,300,303,311,294,300][i]
 dy=[0,0,-5,-8,-3,12,-3,1,0,0,0,0,0,9,-2,0][i]
 sq=[1,1,1.04,1.05,1,.86,1.06,.97,1,1,1,1,1,.9,1.025,1][i]
 shadow(605,470,474,113)
 g(620,400+dy,0,1+(1-sq)*.5,sq);g(-620,-400)
 whole(1,a);end();end()
 paw(672,px,7,1.05,sq)
 if 13<=i<=15:
  spark(153,302,1+2*(i-13),1.13)
  for j in range(3):
   oval(310-j*65-(i-13)*16,235-j*34-(i-13)*34,21-(i-13)*6,15-(i-13)*4,white,3,sepia,.84)
def chop(i):
 x,y,rot=[(510,-182,20),(491,-89,19),(461,44,15),(434,176,11),(426,223,8),(425,226,8),(425,200,9),(421,276,6),(419,391,4),(418,512,2),(411,560,-2),(406,577,-3),(387,627,-3),(355,729,-5),(316,867,-7)][i]
 d=[0]*9+[18,54,78,86,82,82]
 shadow(613,460,487,113)
 whole(1,[-1,0,0,0,0,0,2,-3,-11,-21,10,6,-3,0,0][i],d[i],i>=9)
 paw(747,313 if i<9 else 322,9,1.02)
 g(166,0)
 if 7<=i<9:
  path('M395 258 Q390 277 407 298 L420 290 Q393 276 402 258Z' if i==7 else 'M392 259 Q377 321 395 414 L418 415 Q392 320 403 257Z','#eead95',4)
 knife(x,y,rot)
 if 9<=i<=11:spark(359,559,1+2*(i-9))
 end()
def shot(f):
 board()
 if f<36:
  g(640,360,0,1.02);g(-640,-370);fishshot(pick(f,[0,3,6,8,10,12,14,16,18,21,24,26,28,30,32,34]))
 elif f<66:
  i=(f-36)//2;g(640,360,0,1.13);g(-590,-376+(12 if i==9 else -5 if i==10 else 0));chop(i)
 elif f<104:
  # each successive stroke opens one more little band of pink
  i=(f-66)//2
  g(640,360,0,1.33 if i<10 else 1.32);g(-687,-406 if i<10 else -363)
  shadow(708,465,360,105)
  if i>=10:g(1380,768,180)
  tail(0);fins();fillet(skin=False)
  if i<10:
   u=[-.18,-.06,.005,.06,.18,.36,.59,.8,.97,1.19][i]
   fillet(a=max(0,u))
   paw(622+38*max(u,0),330,9)
   x,y=Pnt(u,.93,0,0,0) if 0<u<1 else (370+610*u,514 if u<0 else 421)
   knife(x+5,y+3,[52,52,51,48,45,40,33,26,18,12][i],.84)
  else:
   u=[1.16,1.03,.97,.85,.63,.36,.14,.02,-.25][i-10]
   fillet(a=1.1,b=max(0,1-u))
   end()
   paw(694,290,8,1)
   x,y=Pnt(u,-.91,0,0,0) if 0<u<1 else (370+610*u,387 if u>1 else 287)
   knife(1380-x,768-y,[47,44,40,33,27,20,15,9,4][i-10],.81)
 else:finish(f)
 end();end()
def pick(f,keys):return sum(f>=k for k in keys)-1
# Lift-off, the first fillet releases with its narrow end trailing.
# Entries are exposed drawings, in frames at 24 fps.
peel=[
(0,0,0,0),(0,0,0,0),(0,0,0,0),(0,0,0,0),
(6,0,0,.04),(18,0,0,.14),(32,0,2,.26),(57,0,6,.39),
(89,0,12,.51),(127,0,20,.65),(166,0,34,.82),(201,0,48,.94),
(229,2,63,1),(245,13,71,.92),(256,38,71,.76),(262,94,59,.59),
(271,194,41,.46),(278,290,13,.28),(257,327,-15,.16),(223,289,-20,.07),
(230,210,-8,0),(251,229,6,0),(246,254,3,0),(241,243,0,0)]
def finish(f):
 if f<152:
  i=(f-104)//2
  h,t,flex,roll=peel[i]
  g(640,360,0,1.065);g(-715,-315)
  shadow(686,468,335,101);fillet(skin=False);bones()
  if i>=11:shadow(666,400-.45*(h+t)+75,285,75)
  if i<10:
   x=[1134,980,809,641,474,363,312,281,260,205][i]
   knife(x,396+max(0,36*(i-5)),-65,.78)
  fillet(h,t,flex,roll,True,1.1,1.1)
  if i<21:
   px,py=Pnt(.16,-.36,h,t,flex,roll)
   extra=[-57,-28,-9,0]+[0]*13+[-10,-44,-123,-210]
   paw(px,py+extra[i],-10,.94,1.0 if i!=3 else .9)
  if 16<=i<=18:spark(970,326,1+2*(i-16))
 elif f<176:
  i=(f-152)//2
  g(640,360,0,1.39);g(-720,-418)
  shadow(692,483,350,110)
  fillet(skin=False)
  u=[-.19,-.08,-.01,.05,.14,.27,.47,.69,.87,.98,1.11,1.36][i]
  x=370+610*u
  knife(x,403+max(0,(i-8)*32),[46,44,40,37,33,29,25,23,20,17,10,6][i],.81)
  bones([0,0,0,2,4,5,6,8,12,12,4,0][i])
  paw(617,389,10,.9)
 else:
  i=min(27,(f-176)//2)
  g(640,360,0,1);g(-640,-360)
  # space the two fillets above and below the spine
  g(-77,62,0,1,.745)
  shadow(675,221,320,110)
  fillet(261,249,0,0)
  drop=[0,0,0,0,1,4,12,37,85,165,234,281,270,248,256,259]
  j=min(i,len(drop)-1)
  a=drop[j];b=drop[max(0,j-2)]
  shadow(677,488+.5*(a+b),334,97)
  fillet(-a,-b,[0,0,0,0,0,0,5,13,20,20,5,-6,-9,0,0,0][j],0,False)
  high=[0,0,0,2,9,28,37,41,43,44,45,42,39,33,20,4,-11,12,0,-4,0][min(i,20)]
  w=[0,0,0,0,2,5,8,12,7,0,-4,-5,0,2,3,-8,14,-8,3,0,0][min(i,20)]
  if i>=8:shadow(680,435,313,53)
  bones(high,w)
  if i<17:
   paw(681,395-high-max(0,i-12)**2*31,6,.95)
  if 15<=i<=17:
   spark(1010,398,1+2*(i-15),1.1);spark(340,390,1+2*(i-15),.85)
  end()
