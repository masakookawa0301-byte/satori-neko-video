"""Hand exposures for the creel, preparation, two sides and charcoal grill."""
from motion import *

def wicker(i):
    board()
    oval(653,390,581,341,'#995d34',8)
    oval(641,359,570,334,'#a96937',9)
    for j in range(18):
        oval(641,359,552-28*j,324-17*j,'none',9,'#d4924d')
        oval(641,359,542-28*j,316-17*j,'none',4,'#613420')
    for j in range(44):
        a=j*pi/22
        line(pts([(641+f*540*cos(a),359+f*315*sin(a)) for f in [.36,1]]),6,'#77401d')
    oval(641,359,551,317,'none',31,'#4d2d1c')
    oval(641,359,551,317,'none',21,'#e2a655')
    for j in range(46):
        a=j*pi/23
        g(641+551*cos(a),359+317*sin(a),math.degrees(math.atan2(551*sin(a),317*cos(a))))
        line('M-17 -4 L17 1 M-17 3 L17 8',3.5);end()
    # Coloured fish are nested like the storyboard; the purple fish is on top.
    kick=[-12,1,15,6,-5,-13,-6,6,9,0,-5,3,0,0,0][i]
    hop=[-16,-9,0,-4,0,0,0,-5,-14,-37,-50,-20,6,-5,0][i]
    import town
    im=render()
    for j,(x,y,angle,sc) in enumerate([(686,176,8,1.58),(446,321,-5,1.51),(858,361,12,1.48),(556,516,0,1.78)]):
        town.paste(im,town.school[[3,1,2,0][j]],x,y+(hop if j==3 else 0),sc,angle+kick*(-1)**j*.43)
    return im

def scales(i):
    board()
    g(640,360,0,1.13);g(-620,-394)
    shadow(600,470,477,110);whole(1,[0,-6,8,5,-5,7,3,0,0,0][i])
    paw(351,317,7,.93)
    x=[953,884,753,635,471,811,718,578,430,361][i]
    y=[402,398,390,382,368,458,454,446,427,458][i]
    g(x,y,-34)
    path('M-52 9 L-45 -32 Q-41 -67 12 -54 L43 -22 L46 99 L-49 97Z','url(#metal)',6)
    for j in range(4):line(f'M-31 {j*24-7} l53 -1',5)
    path('M-27 95 L25 95 L29 416 L-23 416Z','#cf9053',6)
    g(-2,154,180,.63);paw(0,0);end();end()
    for j in range(5):
        g(x+28+j*32,y-34-(j*38+i*18)%148,54*j+i*23)
        path('M-9 -9 Q-23 11 4 11 Q16 7 11 -10Z','#fff0ec',2.5,'#9c7897');end()
    end();end()

def neck(i):
    # The opposite side of the collar, before the through stroke.
    board()
    g(640,360,0,1.09);g(-754,-370)
    g(1386,0,0,-1,1);whole(1,-3);end()
    paw(665,304,5)
    knife([794,802,812,822,828,804][i],[99,193,239,312,431,104][i],[-19,-16,-13,-9,-6,-17][i])
    end();end()

def clean(i):
    # Open the belly, cut away to cool rinse water; return to the dry board.
    board()
    if i<6:
        g(640,360,0,1.26);g(-700,-389)
        tail(0);fins();fillet(a=.03+.071*i)
        paw(698,343,10)
        knife([688,659,585,498,404,310][i],[509,505,520,534,541,565][i],-43,.86)
        end();end()
    else:
        oval(630,400,561,391,'#c79258',9)
        oval(630,400,522,358,'#adced0',7)
        g(-58,0);tail(0);fillet(a=.48);end()
        for j in range(5):
            q=(i+j*3)%7
            oval(426+119*j,315+49*(j%3),55+q*18,18+q*9,'none',5,white,.8)
        path('M330 -10 Q375 154 520 357 L561 352 Q429 140 400 -10Z','#d8e8e3',4,'#608791')
        line('M360 -10 Q409 155 541 343',8,'#fffaf0')
        for j in range(11):
            t=(i+j)%5
            oval(419+j*24,340-12*t*(1+sin(j)),6,9,white,2,'#6c8b94')
        paw(827,372,15,.96)

def flip(i):
    board()
    # Reverse the remaining side so skin faces up. Hold the skeleton beneath it.
    g(640,360,0,1.22);g(-690,-385)
    shadow(707,455,380,93)
    y=[0,41,79,109,90,49,8,-8,0][i]
    g(0,400-y,0,1,[1,.8,.47,.18,-.29,-.69,-.91,-1.05,-1][i]);g(0,-400)
    if i<4:fillet(skin=False);bones()
    else:bones();fillet()
    end();end()
    paw(620,372-y,4,.92)
    end();end()

def trim(i):
    board()
    g(630,373,0,1.48);g(-664,-410)
    fillet(skin=False)
    paw(621,345,8,.94)
    x=[788,743,697,645,586,533,464,395,312][i]
    knife(x,451,-64,.9)
    for j in range(7):
        a=380+j*47
        h=max(0,min(127,(a-x)*.9))
        line(f'M{a} {420+h} q47 44 19 95',9,'#ba7a62')
        line(f'M{a} {420+h} q47 44 19 95',5,white)
    end();end()

def cutseq():
    def run(name,func,ticks,d=2):
        for t in ticks:
            func(t)
            yield name,t,render(),d
    for t in [0,3,6,8,10,12,14,16,18,21,24,26,28,30,32,34]:
        shot(t)
        yield 'fish',t,render(),3 if t in (0,3,18,21) else 2
    yield from run('scale',scales,range(10))
    yield from run('neck',neck,range(6))
    yield from run('chop',shot,range(36,66,2))
    yield from run('rinse',clean,range(14))
    yield from run('side',shot,range(66,104,2))
    yield from run('peel',shot,range(104,152,2))
    yield from run('turn',flip,range(9))
    # The second skin side has dorsal and ventral strokes in reverse order.
    for t in range(66,104,2):
        shot(t)
        yield 'return',t,render().transpose(Image.Transpose.FLIP_LEFT_RIGHT),2
    yield from run('release',shot,range(152,176,2))
    yield from run('three',shot,range(176,218,2))
    yield 'three',218,render(),20
    yield from run('ribs',trim,range(9))
