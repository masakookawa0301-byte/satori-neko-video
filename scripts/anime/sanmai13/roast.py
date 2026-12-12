"""Use the exact same cut contour for both the board and shichirin."""
from board13 import *
from fire import brazier, smoke

def side(n,x,y,a,stretch,bend,cooked):
    g(x,y,a,1.075,.545*stretch)
    g(-676,-400)
    piece(0,0,bend,0,n==1,1.1,1.1,cooked)
    if cooked>1:
        for k in range(6):
            u=.09+.148*k
            def p(j):return point(u+.067*j/8,-.79+.18*j,0,0,bend)
            line(pts([p(j) for j in range(9)]),15-1.14*k,'#743726',.82)
            line(pts([p(j) for j in range(3,8)]),8-k*.7,'#482820',.91)
            for j in [2,5,7]:
                cx,cy=p(j)
                oval(cx+11,cy,3,5,'#944523')
                oval(cx-14,cy,3,2,white)
    end();end()

def grill(i):
    brazier(i)
    # First piece is flesh up, the skin of the second piece remains visible.
    b=0 if i<13 else 1 if i<21 else 2
    side(0,625,212,-3,1,0,b)
    y=[-142,-111,-82,-24,73,163,238,294,351,409,380,395,389][min(12,i)]
    a=[-6,-9,-12,-15,-12,-6,0,6,7,-4,1,-1,0][min(12,i)]
    flex=[98,107,118,151,164,179,156,136,86,-29,33,-9,0][min(12,i)]
    x=660+max(0,8-i)**2*3
    side(1,x,y,a,.91 if i==9 else 1,flex,0 if i<18 else 1 if i<24 else 2)
    if i<16:
        sx=x-32+max(0,i-11)**2*20
        sy=y-flex*.545-max(0,i-11)**2*22
        g(sx,sy)
        for d in [-1,1]:
            g(d*12,d*15,-41+d*4)
            path('M-8 -7 L880 -20 L880 20 L-8 7 Q-17 0 -8 -7Z','#d9954f',5)
            line('M46 -3 L826 -10',4,'#ffdda0')
            end()
        end()
    smoke(i)
    for k,(x,y,t) in enumerate([(292,352,9),(513,441,11),(953,226,16),(735,414,22),(419,192,26),(787,373,29),(339,319,33)]):
        if 0<=i-t<4:spark(x,y,1+2*(i-t),.88)

def cook():
    for i in range(37):
        grill(i)
        yield 'grill' if i<16 else 'toast',render(),2 if i<17 else 3
