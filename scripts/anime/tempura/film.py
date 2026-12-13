"""煩悩の天ぷら • on twos and threes. Local frame numbers at 24 fps."""
import sys, random, math, subprocess, json
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi,sqrt,atan2,hypot,degrees
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageChops
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'sanmai12'))
import motion as m
from motion import buf,add,oval as O,g as G,end as E,line as L,path as P,grad,pts,ink as K
W='#fffaf0'; R='#d86040'; S='#76442a'; A='#ad6223'; H='#ffefbd'
def pose(t, *keys):
    # held levels, no inbetweens
    return next(v for f,v in reversed(keys) if f<=t)
def seq(t,start,values,step=3):
    return values[min(len(values)-1,max(0,(t-start)//step))]
def init():
    buf.clear()
    add('<defs>')
    grad('cat','#fffef8',W,'#fff6e7')
    grad('fish','#cfabda','#ebd4ee','#fae8ee','#fff5e4','#f0cce1')
    grad('tub','#f8dfab','#e6b379','#ad6735')
    grad('coat','#fffef1','#fff6db','#ffebbc')
    grad('oil','#c8873e','#f9c55f','#ffdf94','#c27526')
    grad('iron','#72513a','#493731','#231c1c','#904124')
    grad('plate','#ffe7be','#f3c395','#ffdab3')
    grad('crisp','#ffd079','#ffe6a3','#ffda78','#ed9e3d')
    grad('inside','#62311a','#8f481f','#d18a3a','#ffca6a')
    add('</defs>')
def shade(x,y,w,h):
    for a in (1,.81,.63):O(x,y,w*a,h*a,'#673112',0,K,.095)
def steam(x,y,u,s=1,night=False):
    # alternating brush profiles
    G(x,y,0,s)
    a,b,c=[(-8,9,16),(-10,5,22),(-7,-6,23),(0,-13,16),(6,-16,6),(10,-12,-7),(9,-5,-11),(0,8,-2)][u%8]
    d=f'M0 0 C{a*2} -35 {b*3} -43 {b} -69 S{c} -103 {c} -138 Q{c+8} -104 {b+12} -81 C{b} -55 {b*3+9} -42 0 0'
    P(d,'#fffef5',0,K,.74 if night else .9)
    if not night:L(f'M0 0 C{a*2} -35 {b*3} -43 {b} -69 S{c} -103 {c} -138',1.9,'#804621',.60)
    E()
def blink(t,*marks):
    for i in marks:
        if 0<=t-i<15:return [0,-5,-8,-3,0][(t-i)//3]
    return 10
def face(angle=0,lids=10,turn=0,nod=0,chew=0,sweat=0):
    G(0,5+nod,angle)
    # two low ears, rounded cheek line. The white circle is about 10% of the head width
    P(f'M-147 -51 Q-145 -100 -125 -136 Q-118 -149 -103 -141 Q-82 -131 -54 -107 Q-6 -121 54 -108 Q85 -135 105 -143 Q124 -154 130 -132 Q146 -98 145 -56 C{199+chew} 35 147 121 29 122 Q-44 126 -88 109 C-158 85 -190 19 -147 -51Z','url(#cat)',6)
    for k in [-1,1]:
        G(0,0,0,k,1)
        P('M95 -96 L117 -113 L126 -86 Q115 -97 95 -96','#ffd9c4')
        L('M123 -96 l-7 -17 -18 16 21 4',2.3)
        for i in range(3):L(f'M147 {7+i*24} q25 {i*3-4} {46-i*3} {i*12-4}',3.6)
        E()
    G(turn,0)
    O(0,-71,16.3,14.4,'#fffefa',3.1)
    for side in [-1,1]:
        G(side*69,-6,0,side,1)
        P(f'M-32 0 Q-3 {lids*1.60} 30 -2 Q23 {lids*1.48+5} -6 {lids+3} Q-27 {lids*.65+5} -32 0',K,1.8)
        for i in range(3):L(f'M{10+13*i} 43 l10 -10',2.6,'#ef926c')
        E()
    O(0,24,3.7,2.6)
    if chew<0:O(0,34,8,-chew,'#ac5b48',2.6)
    else:L('M-10 31 C-9 39 -2 38 0 31 C3 38 10 38 11 31',3.1)
    E()
    if sweat:
        G(-119,-64+sweat,8)
        P('M0 0 Q-19 35 -3 38 Q14 39 0 0','#c0d6de',3)
        L('M-5 29 l2 -8',3,'#fff');E()
    E()
def cat(ang=0,eyes=10,turn=0,nod=0,chew=0,sweat=0):
    P('M-86 86 C-130 132 -177 244 -156 311 C-142 362 -48 378 0 344 C41 377 140 366 157 309 Q179 214 84 88Z','url(#cat)',6)
    P('M-101 109 Q0 134 102 108 L107 122 Q3 151 -106 123Z',R,4)
    G(turn,123,ang*.45)
    for k in [-1,1]:
        G(0,0,0,k,1);P('M0 0 C22 12 48 65 29 81 Q-3 80 0 0Z',R,4);E()
    E()
    face(ang,eyes,turn,nod,chew,sweat)
def pray(spread=0):
    for k in [-1,1]:
        G(0,0,0,k,1)
        P(f'M107 185 Q{58+spread} 141 {46+spread} 119 C{36+spread} 95 {1+spread} 96 {1+spread} 126 Q{spread} 158 29 189 Q53 216 74 226',W,5)
        E()
def arm(x,y,u,v,r=26):
    # shoulder to the round paw
    G(x,y,degrees(atan2(v-y,u-x)))
    h=hypot(v-y,u-x)
    P(f'M0 {-r} Q{.4*h} {-r-6} {h} {-r} C{h+r*1.36} {-r} {h+r*1.34} {r} {h} {r} Q{h*.5} {r+4} 0 {r}',W,4.8)
    E()
def intro(t):
    steam(90,382,t//6,.64)
    shade(640,581,180,18)
    nod=seq(t,18,[0,4,15,27,34,35,35,34,25,14,6,0,-3,0])
    h=seq(t,0,[40,39,24,10,0,0])
    G(640,239+nod,0,.97,.96-nod*.0024)
    cat(0,blink(t,60),0,nod*.27)
    pray(h);E()
    if t>86:
        for x,y in [(85,395),(109,402)]:L(f'M{x} {y} l-5 -11',2.2,S)
def fish(sag=0,eye=0):
    # coordinates in the c02 board. The tail continues moving after the belly lands.
    P(f'M390 478 Q433 360 587 305 C697 173 774 146 972 {195+sag*.46} C1086 {221+sag*.5} 1055 {159+sag} 1022 {134+sag} C934 {58+sag} 1134 {-50+sag} 1202 {62+sag} C1116 {14+sag} 1085 {114+sag} 1135 {167+sag} C1191 {250+sag*.75} 1118 {289+sag*.7} 1028 {311+sag*.6} Q962 332 1014 384 C1061 476 968 532 841 544 Q777 558 766 591 Q762 617 808 611 Q726 657 591 635 C469 634 359 586 390 478Z','url(#fish)',6)
    L('M680 249 Q775 181 869 208 M889 211 l19 4',10,'#fff7fc',.87)
    for side in [-1,1]:
        G(503,477,0,side,1)
        L('M22 -35 q16 24 47 24',8)
        if eye==1:L('M31 4 l25 11 -24 8',6)
        else:O(53,14,9,16 if eye==0 else 5)
        E()
    O(503,545,13,16 if not eye else 8,W,6)
    G(844,386,-18)
    for i in range(8):
        G(26*sin(i*3.1),24*cos(i*2.3),i*47)
        L('M-108 0 C-116 -69 71 -95 108 -21 S-51 91 -97 42 Q-123 15 -101 -10',4.2,'#494673',.82);E()
    E()
def garden(t):
    # 2-frame exposure. Contact at local F18
    j=t//2
    rise=seq(t,18,[0,22,48,57,50,33,5,-4,0,2,0],2)
    lid=seq(t,18,[0,30,90,147,179,182,164,132,76,5,0,24,21,4,0],2)
    G(1204,534-lid,lid*.04)
    P('M-71 -11 Q-54 -11 -13 -40 Q-7 -66 8 -41 Q44 -16 68 -12 L67 0 Q0 10 -71 0Z','#c6ab8c',3.6)
    L('M-56 -9 Q-33 -16 -18 -26 M-2 -27 L5 -12 M19 -23 l19 11',2,S)
    E()
    shade(155,610,66,6)
    G(155,498-rise,0,.31,.31);cat(4,10,15);pray();E()
    if t>=6:shade(748,638,min(370,40*(j-1)),28)
    if t<10:return
    y,w,h,tail=seq(t,10,[(-610,.85,1.2,-50),(-510,.88,1.25,-55),(-378,.90,1.19,-50),(-215,.92,1.22,-32),(0,1.13,.68,-72),(0,1.17,.63,36),(-14,.99,.95,104),(-55,.93,1.04,77),(-71,.94,1,23),(-59,.99,.96,-19),(-24,1,.96,-40),(0,1.09,.82,-26),(0,1,.98,12),(0,.975,1.018,41),(0,1.024,.936,18),(0,1,.976,-8),(0,1,1,4),(0,1,.99,12),(0,1,1,3),(0,1,1,0)],2)
    if t<=22:
        for x in (323,350,440,463,628,792,890,1124,1220,1248):
            L(f'M{x} -10 l-42 {140+x%213}',3 if x%2 else 1.7,S,.75)
    G(746,638+y,0,w,h);G(-746,-638)
    fish(tail,1 if t in (18,20,32,40) else 2 if t in (54,56) else 0)
    E();E()
    rng=random.Random(39)
    if 18<=t<=46:
        for side in [-1,1]:
            G(738,637,0,side,1)
            q=(t-18)/28
            for i in range(14):
                x=110+rng.random()*235+q*290
                v=25+rng.random()*155
                if q<.8:
                    r=(1-q)*rng.uniform(17,71)
                    O(x,-v*q**.64,r,r*.76,'#ffe6c4',1.8,'#946746',.97-q*.82)
                if t<=36:
                    L(f'M{x-86} 0 l{64+rng.random()*118} {-v*.62}',2.6,S,.6)
            for i in range(11):
                u=(t-18)/(14+i)
                if u<1:
                    G(225+i*12+150*u,-4*u*(1-u)*rng.uniform(50,320),i*60+t*12,rng.uniform(.3,1))
                    P('M-12 0 L-7 -12 10 -8 13 7 0 12Z','#b89c82',2.7);E()
            E()
    if t in [42,44,46]:
        L('M1168 492 l19 -13 M1230 499 l21 -20',3)

def wood(diag=False):
    rng=random.Random(3)
    if diag:
        P('M-80 670 L972 239 L1430 263 1399 501 927 881 -90 809Z','url(#plate)',4,S)
    else:
        P('M-20 508 Q600 500 1310 510 L1310 682 Q644 691 -20 681Z','url(#plate)',4,S)
        L('M-10 653 Q500 650 1290 657',4,S)
        for x in [48,1150]:P(f'M{x} 685 l0 70 h85 v-70Z','#bb8050',4,S)
    for i in range(125):
        x=rng.randint(0,1280);y=rng.randrange(273,745) if diag else rng.randrange(521,674)
        if diag and (y<655-.4*x or y>1150-.49*x):continue
        G(x,y,-24 if diag else 0)
        L(f'M0 0 q52 {rng.randint(-6,6)} {rng.randint(24,218)} 0',rng.choice([1,1.6,2.1]),'#b4612a',.33);E()
def bucket(x,y,angle):
    G(x,y,angle)
    P('M-76 -52 Q0 -89 76 -52 L64 58 Q-4 90 -67 55Z','url(#tub)',4)
    for i in range(-60,70,20):L(f'M{i} -35 l{-i*.18} 98',2,S,.67)
    for v in (-26,40):
        P(f'M-71 {v} q64 31 142 0 l0 8 q-71 29 -142 0Z','#d99c5d',2,S)
    O(0,-52,77,33,'#ffdda1',4)
    O(0,-52,69,26,'#a46a42',2.7,S)
    L('M-52 -44 Q2 -25 55 -45',2,'#754324')
    E()
def drop(x,y,angle,s=1,col='#fff7dc'):
    G(x,y,angle,s)
    P('M0 0 Q-21 -48 0 -46 Q19 -43 0 0',col,2.4,'#a65d22')
    L('M-5 -32 l2 -6',3,W);E()
def coat(t):
    # Crown impact, spreading film, long drip followed by a small after-drip
    if t<42:return
    a=seq(t,42,[.17,.43,.68,.8,.87,.91,.93,.95,.96,.97,.98,.99,1])
    b=seq(t,51,[0,.08,.17,.25,.4,.56,.78,.96,1,.92,.93,.95,.97,.998,1])
    G(677,385,0,a,a)
    P(f'M-327 41 Q-280 -10 -211 0 Q-128 -30 -73 -30 Q-12 -65 73 -47 Q135 -70 177 -47 Q257 -78 331 -52 Q369 -46 346 -27 Q318 -15 303 -15 Q280 -12 291 {15+34*b} Q294 {53+33*b} 273 {44+30*b} C252 {34+21*b} 287 -18 223 2 Q178 -19 165 20 Q157 53 146 24 C122 -12 93 22 84 36 C60 68 34 31 13 43 C-22 60 11 {65+98*b} -21 {65+98*b} C-52 {65+98*b} -16 32 -57 44 Q-87 84 -125 38 Q-151 19 -191 53 Q-208 64 -218 39 Q-257 19 -274 80 Q-299 123 -296 72 Q-295 40 -327 56Z','url(#coat)',2.9,'#ab713b')
    L('M-270 18 Q-207 4 -176 16 M119 -30 Q161 -46 193 -34 M223 -33 l29 -5',5,'#fff')
    E()
    if 90<=t<105:drop(658,550+((t-90)//3)**2*7,180,.46)
    if t>=105:O(661,687,seq(t,105,[16,38,33]),8,W,1.8,A)
    for mark in (42,57,75):
        if not mark<=t<mark+30:continue
        rng=random.Random(mark)
        for i in range(18):
            u=(t-mark+3)/30
            v=rng.uniform(74,310)
            dx=rng.uniform(-450,460)
            drop(677+dx*u,383-4*v*u*(1-u)+u*132,dx*.24-165*u+80,rng.uniform(.32,1.11)*(1-u*.55))
def prep(t):
    for x in [60,181]:P(f'M{x} 478 l-25 119 h30 l30 -113Z','url(#tub)',4)
    P('M34 475 L202 411 L268 453 L97 522 L34 503Z','url(#tub)',4)
    L('M35 477 l62 19 169 -43',3,S)
    wood(True)
    shade(726,632,420,34)
    # beat by beat weight shifts, before and after the throw
    tilt,y,lean=pose(t,(0,(0,307,0)),(9,(-7,335,4)),(15,(-12,352,6)),(18,(-7,302,3)),(21,(2,274,0)),(24,(15,247,-3)),(27,(37,220,-6)),(30,(68,212,-10)),(33,(86,216,-12)),(36,(97,230,-9)),(39,(104,241,-5)),(45,(93,235,-6)),(54,(90,225,-8)),(60,(101,238,-6)),(69,(105,246,-4)),(72,(96,219,-7)),(78,(117,246,-2)),(84,(106,254,0)),(90,(98,253,0)),(96,(91,245,0)),(99,(73,248,0)),(102,(54,255,0)),(105,(35,279,0)),(108,(16,303,0)),(111,(0,321,0)),(114,(-5,327,0)),(117,(0,321,0)))
    x=303+round(tilt*.27)
    G(156,454,lean,.65)
    G(0,-363)
    cat(-7,blink(t,12,105),23,6 if t<18 else 0)
    E();E()
    arm(204,330,x-44,y+10,22)
    bucket(x,y,tilt)
    arm(136,371,x-61,y+42,25)
    G(675,690,0,1.14,.93);G(-766,-641)
    fish(seq(t,33,[0,9,23,61,96,23,-18,25,51,46,12,8,23,39,46,12,12,14,18,20,14,15]),1 if t in (42,45,48,75,78) else 2 if t in (9,12,105,108) else 0)
    E();E()
    coat(t)
    if 33<=t<90:
        r=math.radians(tilt)
        sx=x+52*sin(r);sy=y-52*cos(r)
        k=seq(t,33,[.12,.43,.75,1])
        width=seq(t,33,[27,46,60,62,54,55,51,57,53,44,45,42,35,24,33,25,16,10,4])
        dx=(677-sx)*k;dy=(380-sy)*k*k
        G(sx,sy)
        P(f'M-4 {-width*.58} Q{dx*.49} {-66*k-width*.6} {dx+width} {dy} Q{dx} {dy+24} {dx-width*.68} {dy+14} Q{dx*.48} {width-31*k} -6 {width*.6}Q-24 1 -4 {-width*.58}','url(#coat)',2.1,'#ce9756')
        L(f'M0 0 Q{dx*.45} {-63*k} {dx*.89} {dy*.83}',width*.12,'#fffded')
        E()
    if t in (90,93,96):drop(523+(t-90)*18,290+(t-90)*17,136,.49)
    if t>=48:
        for x,y,w in [(981,546,31),(783,666,23),(996,569,13),(222,618,41),(262,586,15),(1063,495,32)]:
            O(x,y,w*seq(t,48,[.17,.7,1]),w*.28,W,1.7,A)
def tray():
    wood()
    shade(763,604,483,48)
    O(758,556,490,124,'url(#tub)',4,S)
    O(758,541,489,116,'#efd09d',4,S)
    O(758,541,472,105,'#f5d7a4',3,S)
    for i in range(56):
        a=2*pi*i/56
        x=758+481*cos(a);y=541+111*sin(a)
        L(f'M{x-9*cos(a)} {y-5*sin(a)} l{18*cos(a)+3} {11*sin(a)}',2,S)
    P('M307 537 L785 445 L1198 514 L1111 598 L613 642Z','#fff9ee',2,'#bf9570')
    shade(764,569,396,40)

# A scalloped outer contour and little clusters of fried batter.
@lru_cache(None)
def frill(d):
    rng=random.Random(103)
    a=[]
    for i,(x,y) in enumerate(d):
        v,w=d[(i+1)%len(d)]
        n=max(1,round(hypot(v-x,w-y)/10))
        for j in range(n):a.append((x+(v-x)*j/n+rng.uniform(-4,4),y+(w-y)*j/n+rng.uniform(-4,4)))
    return 'M%.1f %.1f'%a[0]+''.join(' q%.1f %.1f %.1f %.1f'%((v-x)*.5+(w-y)*.39,(w-y)*.5-(v-x)*.39,v-x,w-y) for ((x,y),(v,w)) in zip(a,a[1:]+a[:1]))+'Z'
front=[(344,505),(374,449),(455,394),(541,354),(618,335)]
back=[(690,319),(788,313),(920,295),(1012,265),(1062,222),(1068,174),(1044,152),(1010,161),(1038,106),(1092,71),(1151,67),(1184,84),(1207,127),(1160,117),(1137,145),(1158,198),(1166,249),(1150,306),(1103,372),(1045,443),(982,498),(892,550),(797,576),(716,591)]
base=[(592,601),(482,604),(395,577),(356,553)]
@lru_cache(None)
def flakes():
    rng=random.Random(525);b=[]
    for i in range(1980):
        x=rng.uniform(333,1200);y=rng.uniform(59,604)
        if x<970 and y<277:continue
        r=rng.randrange(4,18)
        color=rng.choice(['#ffefac','#fff7d6','#fff2cd','#e8891d','#f4a637','#ffda83'])
        b.append(f'<path d="M{x:.1f} {y:.1f} q{-r} {-r} 1 {-r} q{r*.65} {-r} {r} 0 q{r} {r} {-r} {r}" fill="{color}" fill-opacity="{rng.choice([.27,.44,.63])}" stroke="#b45d1c" stroke-opacity=".28" stroke-width="1.3"/>')
    return ''.join(b)
def crust(p,tag):
    d=frill(tuple(p))
    P(d,'url(#crisp)',5,'#9b511e')
    add(f'<clipPath id="{tag}"><path d="{d}"/></clipPath><g clip-path="url(#{tag})">')
    add(flakes())
    L(d,29,'#df7e1f',.26);E()
    L(d,2.6,'#95531d')
def hole(cx,cy,w,h,dx):
    G(cx,cy,dx)
    edge=frill(tuple((w*cos(i*pi/14),h*sin(i*pi/14)) for i in range(28)))
    P(edge,'url(#inside)',10,'#ffefb4')
    L(edge,2,'#b97430')
    for i in range(4):
        L(f'M{-w*.54+i*7} {-h*.52-i*4} q{w*.41} {-h*.36} {w*.93-i*12} {-h*.18}',2.6,'#502914',.55)
    E()
def crumb(x,y,a,s):
    G(x,y,a,s)
    P('M-17 3 l6 -10 10 2 5 -7 9 5 0 6 7 4 -8 6 -10 -2 -4 4 -12 -3Z','#ffdb84',2.8,'#9a5620')
    L('M-8 2 l6 -3 3 2 6 -5',3,W);E()
def fried(t):
    # fast entry, foam covers the surface, crust emerges
    off=seq(t,0,[-330,-249,-115,4,40,12,-11,1,9,1,-3,0])
    G(171,159,0,.77)
    cat(3,blink(t,12,78),16,seq(t,6,[0,1,16,19,12,4,0]),0,seq(t,42,[0,1,5,8,10,14,19,22,31,42,56,83,0]))
    pray();E()
    P('M-40 402 Q592 151 1380 250 L1381 779 L92 757Z','url(#iron)',6)
    for i in range(20):
        x=i*68
        G(x,747,0,.84,.56+.39*sin(i+t))
        P('M-25 0 Q-21 -58 0 -112 Q10 -66 27 -47 L39 0Z','#e97436')
        P('M-18 0 L2 -58 Q8 -26 26 0Z','#ffe19b');E()
    O(790,466,770,228,'url(#iron)',8)
    O(790,465,744,201,'url(#oil)',6,'#492619')
    O(790,465,734,187,'none',3,'#ffefbe')
    G(-128,off+22+seq(t%18,0,[0,-3,-5,-2,0,3]),0,1.12,.99)
    crust(front+back+base,'fried');E()
    rng=random.Random(779)
    for i in range(355):
        x=rng.uniform(51,1336)
        b=187*sqrt(max(0,1-((x-790)/738)**2))
        y=rng.uniform(465-b,465+b)
        if abs(y-458)<min(135,(x-240)*.4,(1190-x)*.6) and t>24:continue
        v=(t//3+rng.randrange(7))%7;r=rng.uniform(5,24)*(1+.36*sin(v))
        if v<5:
            O(x,y,r,r*.9,'#f4bb54',2.6,'#fff6cb',.84)
            L(f'M{x-r*.72} {y} q1 {-r*.64} {r*.64} {-r*.63}',3.2,W)
        else:O(x,y,r*1.2,r*.37,'none',2,'#ffeed2',.73)
    if t>=9:
        for i in range(37):
            p=((t-9)//3+i*5)%13/13
            x=rng.randint(70,1290);h=rng.randint(54,246)+(100 if t<33 else 0)
            y=rng.randrange(324,527)
            drop(x+p*rng.uniform(-75,75),y-4*p*(1-p)*h,100*p-53,rng.uniform(.22,.78),'#ffc24b')
    for i,x in enumerate([89,392,531,820,1051,1220]):
        steam(x,360-(i*53)%150,t//6+i,1.28+(i%3)*.44)
    P('M-37 399 Q157 745 699 663 Q1128 689 1413 560 L1380 654 Q720 897 123 680Z','url(#iron)',6)
    L('M-20 442 Q254 834 1290 615',8,'#ad7954')
    L('M12 498 Q-30 380 66 404 Q126 428 128 564',30,K)
    L('M12 498 Q-30 380 66 404 Q126 428 128 564',15,'#795443')

@lru_cache(None)
def plate(n):
    im=Image.open(HERE/f'bg{n if n in (1,2,8) else 5}.png').convert('RGB')
    if n==7:im=im.crop((0,0,490,276)).resize(im.size)
    if n==4:im=im.crop((118,22,1174,616)).resize(im.size)
    if n in [3,4,5,6,7]:
        im=Image.blend(im,Image.new('RGB',im.size,'#fff3e1'),.62 if n==7 else .31)
    return im
@lru_cache(None)
def lettering(txt):
    a=Image.new('RGBA',(2560,208))
    d=ImageDraw.Draw(a)
    f=ImageFont.truetype(str(HERE/'Syuku.ttf'),94)
    d.text((1280,98),txt,font=f,anchor='mm',fill=K,stroke_width=10,stroke_fill='#fff5de')
    return a.resize((1280,104),Image.Resampling.LANCZOS)
def render(n,t):
    init()
    funcs[n](t)
    data='<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1440" viewBox="0 0 1280 720" stroke-linecap="round" stroke-linejoin="round">'+''.join(buf)+'</svg>'
    a=m.raster(data)[m.yy,m.xx]
    im=Image.frombytes('RGBa',(2560,1440),a.tobytes(),'raw','BGRa').resize((1280,720),Image.Resampling.LANCZOS).convert('RGBA')
    out=plate(n).copy()
    out.paste(im,(0,0),im)
    if n==2 and 18<=t<=34:
        y=seq(t,18,[16,-12,7,-5,4,-2,0,4,-2],2)
        out=out.crop((5,18-y,1275,702-y)).resize((1280,720))
    a=np.array(out,dtype='int16')
    tooth=(a[:,:,0]<122)*np.maximum(0,m.noise-2)*13
    out=Image.fromarray(np.clip(a+(m.noise+tooth)[:,:,None],0,255).astype('uint8'))
    sub=None
    if n==1:sub='はじめまして、さとりねこです。' if t<51 else '煩悩を料理しています。'
    if n==7 and t>=30:sub='煩悩なんて、だいたい衣です。'
    if sub:
        label=lettering(sub)
        out.paste(label,(0,596),label)
    return out
funcs={1:intro,2:garden,3:prep,4:fried}

lengths=[4,3,6,6,4,3,5,9]
def export(folder,n):
    dur=lengths[n-1]*24
    step=2 if n in [2,6] else 3
    ff='ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an -c:v libx264 -tune animation -threads 2 -crf 14 -preset veryfast -g 48'.split()
    p=subprocess.Popen(ff+[str(folder/f'{n}.mp4')],stdin=subprocess.PIPE)
    for t in range(0,dur,step):
        im=render(n,t)
        if t%(6 if n!=8 else 18)==0:
            im.resize((384,216)).save(folder/f'{n}_{t:03}.jpg',quality=92)
        b=im.tobytes()
        for _ in range(step):p.stdin.write(b)
    p.stdin.close()
    assert p.wait()==0
    print('complete',n,flush=True)
def run():
    folder=Path(sys.argv[1])
    m.paper()
    for n in map(int,sys.argv[2:]):export(folder,n)

def sticks(x,y,a,spread=0):
    G(x,y,a)
    for k in (-1,1):
        G(0,k*12,-k*(1.35-spread))
        P('M-93 -10 L342 -3 Q350 0 342 3 L-93 10 Q-101 0 -93 -10Z','url(#tub)',3.3)
        L('M-89 -9 v18 M-85 -9 v18',2.5,S)
        L('M-54 -4 L275 -1',2.2,H)
        E()
    E()
def chop(t):
    tray()
    after=t>=96
    j=t-96
    if not after:
        x,y,a,tilt=pose(t,(0,(240,388,9,2)),(21,(235,399,8,3)),(24,(233,402,8,5)),(27,(247,370,6,3)),(30,(253,308,5,-2)),(33,(257,249,7,-7)),(36,(255,229,8,-9)),(39,(256,232,11,-9)),(42,(257,247,12,-7)),(48,(257,242,11,-7)),(63,(257,240,9,-5)),(78,(251,232,7,-6)),(84,(245,217,4,-9)),(87,(237,205,1,-10)),(90,(253,223,7,-8)),(93,(269,273,15,-2)))
        steam(668,296,t//6,.87)
        steam(934,251,t//6+2,.59)
    else:
        x,y,a,tilt=pose(j,(0,(285,322,23,7)),(2,(288,338,25,10)),(4,(270,327,22,8)),(6,(241,305,18,4)),(8,(221,306,16,2)),(10,(210,310,17,2)),(12,(201,343,18,4)),(14,(195,390,18,5)),(16,(188,437,19,7)),(18,(188,448,18,6)),(20,(188,440,17,5)),(24,(188,438,17,5)),(40,(188,438,17,4)),(42,(188,438,17,0)),(44,(188,438,17,-7)),(46,(188,438,17,-12)),(50,(188,438,17,-9)))
    shade(170,578,133,14)
    G(166,300,0,.77)
    cat(tilt,blink(t,9,123),23,5 if 96<=t<103 else 0)
    E()
    if j<2:
        crust(front+back+base,'whole')
        if j==0:
            L('M620 335 l-13 59 31 25 -9 24 27 32 -12 49 16 67',6,'#65301e')
            for i in range(6):
                G(629,399,20+i*24);P('M7 -43 L-4 -129 -2 -40Z',W,2,S);E()
    else:
        q=seq(j,2,[.08,.35,.79,1.02,1.09,1.05,.99,.96,1],2)
        G(-45*q,-seq(j,2,[0,20,45,57,53,34,9,0,7,0],2))
        left=front[:-1]+[(606,333),(635,345),(665,406),(661,511),(634,570)]+base
        crust(left,'left')
        hole(592,472,63*q,116,16)
        E()
        G(19*q,seq(j,2,[0,-13,-21,-17,0,4,0,-2,0],2))
        right=back+[(667,582),(641,527),(631,445),(654,377)]
        crust(right,'right')
        hole(667+110*q,460,125*q,115,-10)
        E()
        rng=random.Random(53)
        for i in range(20):
            f=min(1,(j-2)/(16+i*.69))
            xx=623+rng.uniform(-269,285)*f
            yy=411-4*f*(1-f)*rng.uniform(66,206)+f*rng.uniform(130,213)
            if f<1 or i%4==0:crumb(xx,yy,i*65+f*155,rng.uniform(.24,.81))
    # Hands stay on the two bamboo chopsticks through contact and recoil.
    u,v=cos(math.radians(a)),sin(math.radians(a))
    if not after:
        y=353+int((y-247)*.60)
        x=300+int((x-257)*.46)
        a=round((a-12)*1.08-6-0.08*(y-354)) if t<93 else 3
    elif j<=10:
        x,y,a=seq(j,0,[(302,379,10),(302,407,13),(295,396,10),(282,379,6),(265,374,2),(242,390,4)],2)
    elif j==12:x,y,a=222,397,8
    elif j==14:x,y,a=203,422,13
    if j>=16:y+=30
    u,v=cos(math.radians(a)),sin(math.radians(a))
    arm(222,432,x+8*u,y+8*v,24)
    sticks(x,y,a,6 if j in (2,4) else 0)
    arm(145,446,x-58*u,y-58*v,26)
    if t==93:
        L('M352 133 Q477 177 524 232 M426 130 Q542 199 565 255',3.5,S,.78)
def bite(t):
    # Cropped close, a single crisp bite followed by two small chews
    lift=seq(t,3,[0,3,16,42,74,102,117,121,115,94,66,53,48,45,45,47,48])
    phase=seq(t,15,[0,-4,-8,-10,0,9,6,3,1,4,9,5,1,0,3,7,4,0])
    ang=seq(t,12,[0,-1,0,2,4,0,-2,-5,-4,-3])
    nod=seq(t,15,[0,-3,-7,0,10,5,0,-3,0,4,6,3,0,-2,2,5,1,0])
    G(489,273,0,1.99)
    cat(-6+ang,blink(t,69),34,nod,phase)
    E()
    fx=560+lift*.06;fy=552-lift*1.6
    G(fx,fy,-32,1.8)
    if t<=24:
        P('M-44 10 L-38 -10 -22 -11 -12 -18 7 -13 20 -18 31 -9 45 -6 41 14 21 12 7 18 -10 12 -31 20Z','url(#crisp)',2.5,A)
    else:
        P('M-44 10 L-38 -10 -22 -11 -12 -18 4 -13 Q0 0 16 1 L10 13 -10 12 -31 20Z','url(#crisp)',2.5,A)
    L('M-30 3 l6 -6 5 4 5 -5 11 2',4,'#fffacb')
    E()
    arm(346,620,fx-84,fy+64,55)
    arm(679,613,fx+26,fy+56,53)
    if t>=27:
        for i in range(12):
            q=(t-27)/24
            if q<1:
                crumb(594+sin(i*17)*q*235,350-4*q*(1-q)*(66+i*4)+q*q*424,90*i+t*6,.22+.14*(i%4))
        q=max(0,(t-84)//3)
        if q<=6:crumb(690+q*3,342+q*q*10,27+q*11,.58)
def tea(t):
    shade(240,613,77,10)
    shade(347,611,39,4)
    O(347,606,39,9,'#fff0cd',2.5)
    O(347,605,31,5,'#edcea1',1.4,S)
    crumb(358,602,9,.84);crumb(340,597,-19,1.1)
    # two soft sips inside a held end screen
    d=seq(t,18,[0,2,6,12,19,26,30,31,31,31,32,32,31,30,26,17,10,5,2,0])
    if t>=138:d=seq(t,138,[0,1,5,14,22,29,31,31,31,32,30,27,20,14,6,3,0])
    breath=seq(t%48,0,[0,-1,-2,-3,-3,-2,-1,0],6)
    G(234,468,0,.40)
    cat(2-d*.23,blink(t,87,192),22,breath)
    E()
    x=262-d*.25;y=525-d
    G(x,y,-d*.52)
    P('M-18 -14 Q-20 15 -8 18 L9 18 Q20 14 18 -14Z','#f7e5c3',2.1)
    O(0,-14,18,5,W,1.7)
    O(0,-13,14,3,'#8b874d')
    L('M-6 10 l9 -11 m-5 7 l-3 -7 m7 4 l6 -2',1.9,'#918b5d');E()
    arm(208,533,x-15,y+3,11)
    arm(273,535,x+16,y+3,10)
    steam(x+12,y-17,t//6,.54,True)
funcs.update({5:chop,6:lambda t:chop(t+96),7:bite,8:tea})
if __name__=='__main__':run()
