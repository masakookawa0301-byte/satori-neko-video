"""七輪に二枚を移す。まな板と共通の身の曲線・弾力を使用。"""
from motion import *

def brazier(i):
    board()
    add('<defs>')
    grad('ceramic','#c18a5a','#e4b88e','#ffdfaf','#f8d1a4','#c5875c')
    grad('heat','#632e25','#d75826','#ffab38','#8e3c27')
    grad('gold','#6c3d30','#b66c3f','#e69646','#f7bd62','#fff0b7')
    grad('warm','#926482','#ce9b92','#ecb480','#f8ce91','#ffdfbb')
    add('<clipPath id="rack"><ellipse cx="640" cy="300" rx="533" ry="250"/></clipPath></defs>')
    shadow(640,637,527,63)
    path('M106 331 Q148 636 303 687 Q590 764 977 683 Q1112 611 1175 319Z','url(#ceramic)',9)
    for k in range(2):
        for j in range(7-k):
            x=256+128*j+64*k
            g(x,621-(640-x)**2*.00072+40*k,-(x-640)*.085,.97,.91)
            for r in [61,42,23]:
                line(f'M{-r} 0 Q0 {-1.8*r} {r} 0',10,'#555877',.86)
            end()
    oval(640,311,567,272,'#d6a676',8)
    oval(640,298,567,272,'#fff1cf',8)
    oval(640,299,537,250,'url(#heat)',6)
    add('<g clip-path="url(#rack)">')
    rng=random.Random(741)
    for y in range(65,601,89):
        for x in range(75,1255,156):
            g(x+rng.randrange(-35,36),y+rng.randrange(-17,18),rng.randrange(-24,25))
            path('M-75 21 L-59 -32 L4 -46 L74 -19 L61 33 L19 50 L-47 42Z',rng.choice(['#52382f','#573d38','#41282a','#674139']),5)
            path('M-75 21 L-59 -32 L-41 -3 L-18 17 L59 23 L61 33 L19 50 L-47 42Z','#982e1e',3)
            line('M-59 27 L-43 11 L-29 27 L25 38 M-43 11 L-38 -7 M-57 28 L-41 37',8,'#ffa031',.74+.21*sin(i*.87+x))
            line('M-37 -28 L-18 -29 M6 -33 l36 12 M41 -13 l15 5',4,'#e2bea0',.63)
            end()
    for rev in [-1,1]:
        for x in range(-360,1640,75):
            p=f'M{x} 0 l{rev*710} 650'
            line(p,8,'#36272a')
            line(p,3.8,'#c7b6a3')
    end()
    oval(640,299,535,251,'none',7)

def side(n,x,y,a,stretch,bend,cooked):
    g(x,y,a,1.075,.60*stretch)
    g(-676,-400)
    start=len(buf)
    fillet(0,0,bend,0,n==1)
    for k in range(start,len(buf)):
        buf[k]=buf[k].replace('surface','skinarea'+str(n))
        if cooked:
            buf[k]=buf[k].replace('url(#skin)','url(#gold)' if cooked>1 else 'url(#warm)').replace('url(#flesh)','url(#gold)' if cooked>1 else 'url(#warm)').replace('#f5aa92','#ffcf96').replace('#866897','#734329')
    if cooked>1:
        for k in range(6):
            u=.09+.148*k
            p=lambda j:Pnt(u+.067*j/8,-.79+.18*j,0,0,bend)
            line(pts([p(j) for j in range(9)]),15-1.14*k,'#743726',.82)
            line(pts([p(j) for j in range(3,8)]),8-k*.7,'#482820',.91)
            for j in [2,5,7]:
                cx,cy=p(j)
                oval(cx+11,cy,3,5,'#944523')
                oval(cx-14,cy-6,3,2,white)
    end();end()

def smoke(i):
    for k,x in enumerate([346,769,594,927]):
        u=(i+7*k)%19
        amp=sin(pi*u/19)
        g(x+20*sin(u*.35),[265,187,420,335][k]-13*u,0,1-2*(k%2),.67+.48*amp)
        p='M0 0 C-78 -65 83 -92 34 -148 C-12 -191 3 -206 25 -226'
        line(p,24,'#fff4db',.35*amp)
        line(p,5,'#fffcf3',.86*amp)
        end()

def grill(i):
    brazier(i)
    # First piece is flesh up, the skin of the second piece remains visible.
    b=0 if i<15 else 1 if i<21 else 2
    side(0,625,212,-3,1,0,b)
    y=[-142,-111,-82,-24,73,163,238,294,351,409,380,395,389][min(12,i)]
    a=[-6,-9,-12,-15,-12,-6,0,6,7,-4,1,-1,0][min(12,i)]
    flex=[98,107,118,151,164,179,156,136,86,-29,33,-9,0][min(12,i)]
    x=660+max(0,8-i)**2*3
    side(1,x,y,a,.91 if i==9 else 1,flex,0 if i<18 else 1 if i<24 else 2)
    if i<16:
        sx=x-32+max(0,i-11)**2*20
        sy=y-flex*.60-max(0,i-11)**2*22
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
