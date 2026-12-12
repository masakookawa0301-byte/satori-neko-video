"""Cut 11-15. x increases from the collar to the tail in every single shot.
The only turnover is about the long axis, with the depth of the fish visible.
All indices refer to exposed drawings, not interpolated frames.
"""
from motion import *
import motion as old

dark='#563043'
pale='#ffeddb'

def prep(name,i):
    board()
    g(640,360,0,1.02);g(-640,-370)
    # All three poses share registration with the board landing.
    shadow(607,470,474,111)
    if name=='scale':
        whole(1,[0,-2,-6,5,4,2,-2,-7,3,0][i])
        paw(612,296,8,.96)
        # Two short scrapes towards the collar; the tool never crosses the eye.
        x=[1000,876,789,680,611,926,869,813,683,589][i]
        y=[577,425,395,377,375,520,424,406,410,522][i]
        g(x,y,-28)
        path('M-44 6 L-39 -28 Q-32 -48 3 -44 L38 -20 L42 86 L-39 87Z','url(#metal)',5)
        for j in range(4):line(f'M-29 {j*21-5} l51 -2',5)
        path('M-19 88 h40 l4 255 h-44Z','#d7914c',5)
        g(0,139,180,.67);paw(0,0);end();end()
        if i not in [0,1,5,6]:
            for j in range(4):
                g(x+56+j*28,y-52-(j*21+i*25)%123,33*j+i*24)
                path('M-7 -6 Q-20 9 2 10 Q13 5 9 -9Z','#fff2e5',2.5,'#976e82');end()
    else:
        t=i if name=='neck' else i+6
        # A single downward draw right behind the pectoral fin. Keep the
        # expression upright and the board stationary on the impact drawing.
        gap=[0]*15+[10,47,81,94,91,90]
        whole(1,([0]*12+[2,-3,-7,-14,9,4,-3,0,0])[t],gap[t],t>=15)
        paw(720,295+([0,7,12,6,2][t-13] if 13<=t<=17 else 0),8)
        y=[798,678,531,388,269,207,183,176,178,175,178,169,172,213,329,499,590,631,711,805,852][t]
        r=[-19,-18,-14,-11,-9,-7,-6,-5,-5,-5,-5,-5,-6,-6,-5,-4,-3,-2,-2,-2,-2][t]
        if 12<=t<15:
            line(f'M561 190 L562 {y+16}',8,sepia)
        if t<19:
            g(563,y,r,.97)
            # Bright cutting edge lies on x=0. Back and handle stay on the right.
            path('M0 0 Q-8 203 0 410 H98 Q105 151 0 0Z','url(#metal)',6)
            path('M3 11 Q34 196 26 404 L1 404Z',white)
            line('M69 196 L82 316 M82 339 l2 27',4,white)
            path('M9 411 h76 l-8 329 h-63Z','#d49151',7)
            path('M6 411 h84 v39 h-84Z','#4b3531',4)
            line('M16 426 h65',4,'#ad9991')
            g(42,471,180,.84);paw(0,0);end();end()
        if 15<=t<=17:spark(542,573,1+2*(t-15),.88)
    end();end()

# Follow the two lobes of the reference with one continuous outline.
# A square sprite crop at this joint used to leave a straight edge.
def fan(a=0,turned=False):
    if turned:g(0,800,0,1,-1)
    g(964,400,a)
    add('<defs>');grad('fluke','#eed1e6','#f4dbec','#e4beda','#f9e3eb','#f3d3db');add('</defs>')
    path('M-9 -16 C11 -18 39 -94 116 -118 C195 -145 223 -82 119 -25 C179 -13 247 69 169 93 C98 113 47 77 12 26 L-9 18Z','url(#fluke)',6,'#764967')
    path('M4 -6 C31 -31 73 -81 119 -80 Q153 -66 105 -29 Q96 -21 127 -13 Q187 26 164 51 Q138 70 108 46 Q63 11 22 13Z','#c68dc0',op=.15)
    line('M29 -46 Q72 -104 131 -113 M160 -107 Q192 -88 156 -59 M152 -8 Q224 45 181 80',5,'#95547f',.61)
    line('M106 -89 Q116 -96 132 -94',6,white,.66)
    end()
    if turned:end()

def bones_without_tail():
    # bones() emits <g>, tail group (open, path, close), then the spine.
    n=len(buf)
    bones()
    assert buf[n+1].startswith('<g ') and buf[n+3]=='</g>'
    del buf[n+1:n+4]

def skeleton(angle=0,turned=False):
    # Re-use the 16 articulated vertebrae. Drop the old triangular fin.
    fan(angle,turned)
    bones_without_tail()
    line('M950 394 L977 396 M951 408 L977 405',3,sepia)

def point(u,v,h=0,t=0,b=0,roll=0):
    # Round shoulder and caudal peduncle, measured from the purple cel.
    thick=154*(1-.86*(u*u*(3-2*u)))+9*sin(u*pi)
    cx=370+601*u+19*v*v*(1-u)**2
    cy=400-h*(1-u)-t*u-b*sin(u*pi)-8*sin(2*pi*u)
    return cx+17*roll*(1-u),cy+v*thick*(1-.25*roll*(1-u))

def piece(h=0,t=0,b=0,roll=0,skin=True,a=0,back=0,heat=0,turned=False):
    def p(u,v):return point(u,v,h,t,b,roll)
    us=[i/40 for i in range(41)]
    def band(top,btm):
        return pts([p(u,top(u)) for u in us]+[p(u,btm(u)) for u in us[::-1]]+
                   [p(0,btm(0)+(top(0)-btm(0))*j/20) for j in range(21)])+'Z'
    color=['url(#flesh)','url(#warm)','url(#gold)'][heat]
    path(band(lambda _: -1,lambda _:1),color,6,dark)
    if not skin or roll>.04:
        line(pts([p(u,0) for u in us]),5,'#ac5940')
        for j in range(10):
            u=.015+j*.089
            for s in (-1,1):
                line(pts([p(u+.103*sin(k*pi/22),s*(.045+k*.081)) for k in range(12)]),5,pale,.83)
    if not skin:return
    top=lambda u:-.992+.105*(1-u<back)
    bottom=lambda u:.987-.107*(u<a)-(.01+roll*.96)*(1-u)**.8
    if turned:
        add('<defs>')
        grad('backside','#fff0d9','#f8dfe2','#edd0e2','#d3afdb','#ba94cd')
        add('</defs>')
    path(band(top,bottom),['url(#backside)' if turned else 'url(#skin)' ,'url(#warm)','url(#gold)'][heat],6,dark)
    if not heat and turned:
        line(pts([p(u,bottom(u)-.15) for u in us[2:13]]),7,white,.84)
        line(pts([p(u,bottom(u)-.15) for u in us[14:17]]),5,white,.8)
    if not heat and not turned:
        # Wash follows the same contour through bending and release.
        for k in range(3):
            path(band(lambda u:top(u)+.018,lambda u:top(u)+(.29+.184*k+.062*sin(34*u+2*k))*(1-u*.65)),'#a467b2',op=.105)
        line(pts([p(u,top(u)+.15) for u in us[2:13]]),7,white,.84)
        line(pts([p(u,top(u)+.15) for u in us[14:17]]),5,white,.8)
    for j in range(2):
        for i in range(5-j):
            u=.14+i*.105+j*.046
            v=bottom(u)-.65-j*.28 if turned else top(u)+.39+j*.28
            line(pts([p(u+.022*sin(pi*z/8),v+z*.026) for z in range(9)]),3.6,'#874961',.43)
    path(pts([p(0,-.966)]+[p(.049*sin(i*pi/16),-.966+i*.12) for i in range(17)]+[p(0,.946-i*.12) for i in range(17)]),'#fec59f',4,dark)
    if a==back==0 and h==t==0 and not heat:
        oval(389,400,6,10,pale,2,sepia)

def blade(x,y,degrees,size=.82):
    # Draw from the contact point. Extend the sleeve completely off camera.
    n=len(buf)
    knife(x,y,degrees,size)
    for j in range(n,len(buf)):
        buf[j]=buf[j].replace('M-231 904','M-381 1620').replace('L-66 952','L-188 1620')

def rinse(i):
    board()
    if i<7:
        # Keep the same painting all the way through opening the belly.
        g(640,360,0,1.14);g(-832,-377)
        shadow(784,478,273,98)
        add('<defs><clipPath id="torso"><rect x="561" y="110" width="655" height="540"/></clipPath></defs>')
        add('<image x="65" y="168" width="1102" height="454" preserveAspectRatio="none" clip-path="url(#torso)" xlink:href="data:image/png;base64,'+sprite(0)+'"/>')
        oval(562,382,33,200,'#fbbaa1',5,'#86516a')
        oval(560,383,10,14,white,3,sepia)
        paw(709,327,8)
        x=[815,779,755,709,639,557,428][i]
        y=[678,542,496,524,556,572,673][i]
        if i>=2:
            line(pts([(X,Y) for X,Y in [(760,497),(709,524),(639,556),(557,572)] if X>=x]),13,'#b4594f')
        blade(x,y,-40,.9)
        end();end()
    else:
        oval(630,400,561,391,'#c79258',9)
        oval(630,400,522,358,'#adced0',7)
        # Into the basin: first keep the short, deep outline from the collar
        # cut. Settle the fish flat under the water before the board cut.
        sx,sy=[(.68,1.21),(.73,1.17),(.84,1.05),(.965,.91),(1.025,.89),(1,.94),(1,.94)][i-7]
        g(626,390,0,sx,sy);g(-732,-400);fan();piece(a=.48);end();end()
        for j in range(5):
            q=(i+j*3)%7
            oval(426+119*j,315+49*(j%3),55+q*18,18+q*9,'none',5,white,.8)
        path('M330 -10 Q375 154 520 357 L561 352 Q429 140 400 -10Z','#d8e8e3',4,'#608791')
        line('M360 -10 Q409 155 541 343',8,'#fffaf0')
        for j in range(11):
            t=(i+j)%5
            oval(419+j*24,340-12*t*(1+sin(j)),6,9,white,2,'#6c8b94')
        paw([761,766,787,811,834,827,827][i-7],372,15,.96)

def station():
    g(640,382,0,1.07,.965)
    g(-741,-400)

def idle():
    # The first fillet stays visible at the back of the board.
    g(0,63,0,1,.69)
    piece(300,300,0,0,True,1.1,1.1)
    end()

def cuts(i,second=False):
    board()
    station()
    if second:idle()
    cy=451 if second else 403
    z=.79 if second else 1
    g(0,cy-z*400,0,1,z)
    shadow(689,468,341,90)
    down=i<10
    k=i if down else i-10
    # Out, accelerate, then clear the tip. The return stroke comes in from
    # above. No image flip and no blade travelling across the holding hand.
    if down:
        u=[-.23,-.091,.0,.066,.196,.408,.682,.89,1.01,1.19][k]
    else:
        u=[1.19,1.04,.954,.816,.592,.304,.104,.016,-.19][k]
    fan(turned=second)
    piece(a=max(0,u) if down else 1.1,back=0 if down else max(0,1-u),turned=second)
    if down:
        x,y=point(min(1,max(0,u)),.938)
        y+=[224,81,6,0,0,0,0,0,38,370][k]
        blade(x+min(u,0)*337+max(u-1,0)*616,y,[35,42,46,52,53,54,53,49,42,33][k])
        paw(622+21*max(u,0),(341 if second else 334)-[0,0,0,0,0,0,0,14,118,410][k],7)
    else:
        x,y=point(min(1,max(0,u)),-.943)
        y-=[500,120,15,0,0,0,0,24,443][k]
        blade(x+max(0,u-1)*431+min(u,0)*461,y,[212,221,225,228,231,229,224,220,211][k])
        # Forepaw reaches from the near edge as the blade takes the far edge.
        g(554,473+[437,131,34,0,0,0,0,97,413][k],184);paw(0,0,-4,1);end()
    end();end();end()

def side(i):cuts(i)
def reverse(i):cuts(i,True)

def lift(i):
    board()
    station()
    _,_,b,r=old.peel[i]
    shadow(675,486,342,105)
    piece(skin=False);skeleton()
    if i<8:
        x=[1177,1049,898,727,526,362,262,115][i]
        blade(x,400+max(0,i-5)*65,-61,.84)
    # Expose the pale belly edge as the shoulder leaves the board.
    # The fillet arcs toward the back, then briefly overshoots on impact.
    stretch=[1]*8+[.99,.98,.94,.9,.85,.81,.78,.76,.75,.73,.71,.67,.73,.695,.686,.69]
    z=stretch[i]
    top=[0]*5+[4,12,24,39,62,86,114,141,171,195,214,229,243,264,282,260,263,271,268]
    tip=[0]*11+[1,5,15,43,93,172,255,286,290,246,261,273,268]
    g(0,400-z*400,0,1,z)
    piece(top[i]/z,tip[i]/z,b,r,True,1.1,1.1)
    if i<21:
        px,py=point(.16,-.36,top[i]/z,tip[i]/z,b,r)
        paw(px,py+([-68,-37,-12,0]+[0]*13+[-11,-40,-99,-210])[i],-8,.98)
    end()
    if 16<=i<=18:spark(970,328,1+2*(i-16))
    end();end()

def turn(i):
    board()
    station()
    idle()
    y=[400,398,379,349,320,327,378,457,451][i]
    z=[1,.97,.80,.46,.09,-.38,-.69,-.83,-.79][i]
    shadow(680,488,341,99)
    # Cross-section is visible even in the edge-on drawing.
    if 1<=i<=6:
        g(0,y)
        path('M371 1 Q384 -36 476 -40 Q673 -47 959 -5 L959 16 Q518 65 391 36Z','#f2a38c',6,dark)
        line('M411 12 Q629 24 909 5',8,pale)
        end()
    g(0,y-z*400,0,1,z)
    if i<=4:
        piece(skin=False);skeleton()
    else:
        g(0,800,0,1,-1)
        fan(turned=True);piece(turned=True)
        end()
    end()
    paw(603,y-28-[378,141,41,0,0,0,0,0,0][i],8)
    end();end()

def free(i):
    board()
    station()
    idle()
    g(0,135,0,1,.79)
    shadow(672,471,314,90)
    skeleton(turned=True)
    u=[-.24,-.09,0,.046,.133,.26,.48,.69,.86,.99,1.1,1.26][i]
    # Slide between the second fillet and the skeleton, keeping the skin up.
    blade(370+601*u,399+max(0,i-8)*83+max(0,2-i)**2*81,[44,48,53,54,54,55,55,52,45,41,34,28][i],.85)
    h=[0,0,1,6,16,27,40,48,50,47,41,38][i]
    piece(h,0,0,h/90,True,1.1,1.1,turned=True)
    paw(556,365-.71*h-[464,125,19,0,0,0,0,0,0,0,0,0][i],-4)
    end();end();end()

def arrange(i):
    board()
    station()
    idle()
    k=min(i,17)
    # Roll the second fillet over the near edge. Its tail end follows later.
    y=[438,432,412,390,384,392,410,441,472,508,543,585,610,597,588,593,596,595][k]
    z=[.79,.78,.74,.66,.52,.4,.22,.08,-.21,-.39,-.53,-.62,-.69,-.72,-.69,-.67,-.69,-.69][k]
    cy=[451,451,448,439,424,410,391,377,368,362,361,364,361,357,363,360,360,360][k]
    g(0,cy-316,0,1,.79)
    skeleton([0,-2,-3,-2,0,3,7,9,8,6,0,-6,-12,7,-4,3,0,0][k],turned=True)
    end()
    if k in range(5,11):
        g(0,y)
        path('M372 0 Q392 -44 609 -25 L959 0 Q654 44 399 34Z','#ffb18c',5,dark)
        line('M417 8 Q614 14 861 0',5,pale)
        end()
    g(0,y-400*z,0,1,z)
    piece([38,49,61,68,55,39,15,0,0,0,0,0,0,0,0,0,0,0][k],
          [0,-11,-27,-43,-48,-55,-52,0,-54,-61,-42,-31,-21,8,-6,4,0,0][k],
          8*sin(k*.9) if k<15 else 0,.42*max(0,1-k/6),k<8,1.1,1.1,turned=k<8)
    end()
    if k<14:
        # Paw follows the lifted corner and clears the board after the release.
        g(548,y-90*abs(z)-[0,0,0,0,0,0,0,26,86,194,343,493,596,661][k],-5)
        paw(0,0,-2,.97)
        end()
    if k in (12,13,14):spark(938,559,1+2*(k-12),.91)
    end();end()

def trim(i):
    board()
    g(640,368,0,1.38,1.28);g(-661,-405)
    piece(skin=False)
    paw(585,333,6)
    x=[865,815,766,674,553,464,382,320,256][i]
    blade(x,440+max(i-6,0)*52,-53,.93)
    for j in range(7):
        a=396+j*43
        h=max(0,min(282,(a-x)*1.1))
        line(f'M{a} {422+h} q47 49 21 104',9,'#bd7953')
        line(f'M{a} {422+h} q47 49 21 104',5,white)
    end();end()

def run():
    for f in [0,3,6,8,10,12,14,16,18,21,24,26,28,30,32,34]:
        shot(f)
        yield 'fish',render(),3 if f in (0,3,18,21) else 2
    for name,n in [('scale',10),('neck',6),('chop',15)]:
        for i in range(n):
            prep(name,i)
            yield name,render(),2
    for name,func,n in [('rinse',rinse,14),('side',side,19),('peel',lift,24),('turn',turn,9),
                         ('return',reverse,19),('release',free,12),('three',arrange,22),('ribs',trim,9)]:
        for i in range(n):
            func(i)
            yield name,render(),22 if name=='three' and i==21 else 2
