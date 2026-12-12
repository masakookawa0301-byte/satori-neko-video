"""Impact drawing, followed by a held comic reaction on the head cel only."""
import board13
from motion import *

import motion
from contextlib import contextmanager

# Section from nape to the ventral rim. The paths on both sides of the
# separation and the path of the nib share one curve.
def cheek(y):
    v=(y-180)/412
    return 503+4*v+364*v*(1-v)

def curve(stop=592):
    return pts([(cheek(y),y) for y in np.linspace(180,stop,36)])

def body(angle=0):
    add('<defs><image id="painted" x="65" y="168" width="1102" height="454" preserveAspectRatio="none" xlink:href="data:image/png;base64,'+sprite(0)+'"/>')
    for key,close in [('left','L0 592 V0 H503Z'),('right','L507 660 H904 V0 H503Z')]:
        add(f'<clipPath id="{key}"><path d="{curve()} {close}"/></clipPath>')
    add('<clipPath id="tail14"><rect x="874" y="115" width="319" height="532"/></clipPath></defs>')
    g(903,376,angle*.64);g(-903,-376)
    add('<use xlink:href="#painted" clip-path="url(#tail14)"/>')
    end();end()
    add('<use xlink:href="#painted" clip-path="url(#right)"/>')

def section():
    path(curve()+' Q806 380 503 180Z','#f8b398',5,'#92514e')
    for y in [245,290,334,425,468,511]:
        x=cheek(y)
        d=51*sin(pi*(y-180)/412)
        line(f'M{x+5} {y} q{.5*d} -4 {d-6} {9 if y<390 else -9}',4,white)
    oval(623,383,10,15,white,3,sepia)

def fish(face,angle,delta=0,split=False):
    body(angle)
    if split:section()
    g(-delta,delta*.17,-delta*.025)
    add('<use xlink:href="#painted" clip-path="url(#left)"/>')
    if split:line(curve(),7,'#764160')
    end()

@contextmanager
def newcel():
    saved=(motion.whole,board13.whole)
    motion.whole=board13.whole=fish
    try:yield
    finally:motion.whole,board13.whole=saved

def prep(i):
    t=i+6
    board()
    recoil=[0,6,20,33,37,35,34][max(0,t-14)]
    g(640+recoil,360,0,1.02);g(-640,-370)
    shadow(607,470,474,111)
    gap=[0]*15+[14,47,76,83,79,78]
    fish(0,([0]*10+[1,4,-3,-9,-15,-21,14,6,-6,2,0])[t],gap[t],t>=15)
    paw(794,312+([0,7,16,9,2][t-13] if 13<=t<=17 else 0),9,.95)
    y=[841,708,534,376,263,208,184,181,181,177,182,198,229,303,437,584,652,735,812,842,865][t]
    a=[-23,-19,-11,-7,-12,-21,-24,-25,-26,-27,-26,-22,-19,-12,13,30,37,38,38,38,38][t]
    x=[742,702,671,625,567,533,508,504,504,501][t] if t<10 else cheek(min(592,y))-max(0,y-592)*.49
    if 11<=t<15:
        line(curve(y),12,'#994e54')
        line(curve(y),5,'#ffc6a5')
    if t<18:
        g(x,y,a,.9)
        path('M0 0 Q-11 194 0 415 L102 415 Q116 128 0 0Z','url(#metal)',7)
        path('M2 14 Q29 194 24 410 L1 410Z',white)
        line('M74 220 L84 305 M86 322 l0 27',5,white)
        path('M12 416 h71 v326 H15Z','#d19257',7)
        path('M6 415 h84 v39 h-84Z','#48362f',5)
        g(50,491,180,.84);paw(0,0);end();end()
    if 15<=t<=17:spark(514,592,1+2*(t-15),.92)
    end();end()
    if i<9:return
    # The eyes are attached to the head, not to the board.
    j=next(k for k,x in enumerate(buf) if 'clip-path="url(#left)"' in x)
    rest=buf[j+1:];del buf[j+1:]
    add('<defs>')
    for name,color in [('eyeL','#e2c9e5'),('eyeR','#dcbadf'),('lip','#ebcce4')]:
        add(f'<radialGradient id="{name}"><stop offset="0.72" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    add('</defs>')
    oval(225,371,83,75,'url(#eyeL)')
    oval(448,377,98,76,'url(#eyeR)')
    oval(318,444,104,47,'url(#lip)')
    color='#542543'
    for sign in (-1,1):
        g(332+sign*113,375+sign*3,sign*6,[.69,1.22,.94,1.03,1][min(i-9,4)])
        line('M-29 -26 Q-6 -5 28 24',14,color)
        line('M-26 27 Q-1 4 25 -26',15,color)
        end()
    g(322,443,-1,[.65,1.1,.83,1,1][min(i-9,4)])
    path('M-23 -3 C-22 -26 18 -23 22 -5 Q29 24 -2 21 Q-27 21 -23 -3Z','#893e60',7,color)
    path('M-17 8 Q-3 -3 17 7 Q11 20 -3 17 Q-15 17 -17 8Z','#f29a99')
    end()
    buf.extend(rest)
    if i in (9,10,11,12):
        k=i-9
        g(224-19*k,224-28*k,-17)
        for a in [-24,7,41]:
            g(0,0,a)
            line(f'M0 {-16-8*k} l0 {-40+10*k}',9-k*2,'#875279')
            end()
        end()

def rinse(i):
    if i>=7:
        board13.rinse(i);return
    board()
    g(640,360,0,1.14);g(-801,-377)
    shadow(784,478,273,98)
    body();section()
    paw(746,333,9,.92)
    track=[(814,709),(780,549),(755,498),(720,526),(645,559),(509,587),(361,692)]
    x,y=track[i]
    if i>=3:
        line(pts(track[2:min(i+1,6)]),12,'#ba6155')
    board13.blade(x,y,[-46,-47,-52,-57,-64,-59,-49][i],.91)
    end();end()

def run():
    from contour import collar
    with newcel(),collar():
        for f in [0,3,6,8,10,12,14,16,18,21,24,26,28,30,32,34]:
            shot(f)
            yield 'fish',render(),3 if f in (0,3,18,21) else 2
        for i in range(10):
            board13.prep('scale',i)
            yield 'scale',render(),2
        for i in range(-6,15):
            prep(i)
            yield 'neck' if i<0 else 'chop',render(),10 if i==14 else 2
        for i in range(14):
            rinse(i)
            yield 'rinse',render(),2
