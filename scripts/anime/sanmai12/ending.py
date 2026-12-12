"""箸のひと口、おなか、四匹の帰り道。"""
from motion import *
import town
from town import winter,school,paste,camera,L
meal=Image.open(winter/'meal.png').convert('RGB')
moon=Image.open(winter/'moon.png').convert('RGB').resize((1280,720),L)
def overlay(base,x=0,y=0,w=1672):
    # Cairo stores premultiplied alpha. Keep the wash in the original art.
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1440" viewBox="{x} {y} {w} {w*9/16}" stroke-linecap="round" stroke-linejoin="round">'+''.join(buf)+'</svg>'
    a=raster(svg)
    import motion
    a=a[motion.yy,motion.xx]
    fg=Image.frombytes('RGBA',(2560,1440),a.tobytes(),'raw','BGRa').resize((1280,720),L)
    base.paste(fg,(0,0),fg)
    return base
dark='#492713'
def eating(i):
    buf.clear()
    x,y,a=[(885,510,2),(815,427,8),(722,351,15),(630,307,18),(570,290,23),(555,285,25),(554,284,25),(572,287,24),(516,279,27),(482,276,30),(470,272,30),(484,273,30),(516,293,25),(607,366,18),(747,470,12),(867,580,5)][min(i,15)]
    if 5<=i<=10:
        g(443,275,-11)
        oval(0,0,40,19,'#ffebcd')
        oval(0,4,29,10 if i<7 else 23,'#813a32',5,dark)
        if i>=7:path('M-18 15 Q0 -2 18 15 Q0 32 -18 15','#ef9983')
        end()
    if i>=11:
        # Small cheek puffs, then a swallow.
        p=[1,4,5,3,1,4,5,3,2,1,0,0][min(i-11,11)]
        if p:
            for k in [-1,1]:
                g(436+k*114,293-k*18,0,k,1)
                line(f'M16 -14 q{p*5} 12 -1 32',4,'#c67146',.72)
                end()
    if i<=15:
        g(x,y,a)
        for k in [-1,1]:
            if k>0 and i<10:
                g(-13,0,-8,1 if i<9 else .67)
                path('M-62 11 Q-50 -21 -16 -23 L33 -22 L49 1 Q23 23 -62 11Z','#ffdb96',4,dark)
                path('M-48 -6 Q-23 -34 32 -24 L36 -11 Q-20 -18 -48 -6Z','#c0793c',3,dark)
                line('M-16 -24 l6 10 M6 -26 l8 12',5,dark)
                line('M-18 -10 l-10 15 M4 -10 l-10 15 M24 -8 l-9 14',3,white)
                end()
            g(-6,k*(10 if i<10 else 5),k*4)
            path('M-7 -3 L384 -10 L385 10 L-7 4 Q-12 0 -7 -3Z','#c98940',4,dark)
            line('M23 -1 L376 -5',2,'#ffe7ad')
            end()
        g(231,-1,math.degrees(math.atan2(x+231*cos(a*pi/180)-591,581-y-231*sin(a*pi/180)))-a)
        path('M-54 475 Q-38 116 -62 31 Q-73 -15 -48 -35 Q-38 -55 -15 -51 Q10 -66 29 -48 Q67 -47 62 28 L53 478','#fff0d6',7,dark)
        line('M-12 -51 Q-24 -42 -19 -21 M29 -47 Q17 -38 21 -20',4,dark)
        end();end()
    if i in [10,11,12]:spark(555,137,(i-10)*2+1,.70)
    x0,y0,w=17,13+[0,3,5,-2,0][max(0,min(i-9,4))],925
    return overlay(camera(meal,x0,y0,w),x0,y0,w)

def belly(i):
    buf.clear()
    for k in range(2):
        u=(i+8*k)%16
        g(1320+111*k,527-u*16,0,(-1)**k,1)
        line('M0 0 Q38 -30 0 -72 T28 -151',6,'#9f6147',.5*sin(pi*u/16))
        end()
    if i in (4,5,6,10,11,12):
        q=(i-4)%6
        g(212,592,14)
        for a in [-1,1]:
            line(f'M{-16-q*16} {a*9} l{-33+q*10} {a*14}',7,'#90401f',1-q*.26)
        end()
    # Discrete exposures for the head rocking backwards on the sigh.
    out=meal.copy()
    rise=[0,0,0,2,8,6,0,0,0,2,6,4,1,0,0,0,0,0,0,0][i]
    if rise:
        p=town.layer(meal,(22,17,738,444),14)
        paste(out,p,380,231+rise,1,-rise*.16)
    return overlay(out.resize((1280,720),L))

def night():
    sprites=[p.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for p in school]
    for j in range(43):
        im=moon.copy()
        for n,k in enumerate([2,3,1,0]):
            t=j-4*n-1
            if t<0:continue
            u=min(t/30,1)
            x=476+u*892
            y=476-363*u+52*sin(u*pi*3+.5+n*.42)-n*14
            s=min(.54,.1+.12*t)*(.92+.15*sin(u*pi))*(1-.43*u)
            a=18-18*cos(u*pi*3+.5)+[0,4,0,-4][(j+n)%4]
            p=sprites[k].copy()
            p.putalpha(p.getchannel('A').point(lambda v:round(v*max(0,min(1,(30-t)/6)))))
            paste(im,p,x,y,s,a)
        yield 'moon',im,3
    yield 'moon',moon.copy(),15

def seq():
    for i in range(22):yield 'bite',eating(i),2 if i<14 else 3
    for i in range(20):yield 'belly',belly(i),3
    yield from night()
