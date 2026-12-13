"""A wish, a pink heart fish, the catch and the same fish tipping into the jar."""
import town as t
import snow,market as jars,wishes as w,titles as txt
from motion import buf,path,line,g,oval,end,white,render
from math import sin,cos,pi
from ending import overlay

def card():
    # The empty right half of the winter prayer cel is the title paper.
    im=t.prayer(0)
    buf.clear()
    g(832,320)
    path('M-222 -148 Q-110 -151 94 -148 L86 -144 Q-82 -144 -222 -148Z','#ae5033')
    path('M116 -206 Q137 -210 223 -207 L221 -156 Q180 -152 115 -156Z','#ae3a24')
    path('M-298 110 Q-31 91 241 103 L229 107 Q-69 101 -272 115Z','#b95130',op=.82)
    line('M-264 119 Q-82 103 139 110',2,'#a14828',.68)
    g(296,102,7)
    path('M-27 -23 Q0 -30 28 -26 L26 25 Q3 30 -26 24Z','#b33723')
    for x,y in [(-15,-5),(-6,-12),(5,-13),(15,-7)]:
        oval(x,y,4,5,white)
    path('M-12 8 Q-3 -9 6 2 Q20 17 8 15 Q1 13 -6 15 Q-18 17 -12 8Z',white)
    end();end()
    overlay(im,0,0,1280)
    def write(s,n,x,y,col=txt.DARK,face='Boku'):
        txt.place(im,txt.lettering(s,n,col,False,face),x,y)
    write('煩悩クッキング',39,767,138,txt.RED,'Syuku')
    write('第4話',33,1001,139,'#fff5dc','Syuku')
    write('さとり猫の',70,832,237)
    write('煩悩',91,571,351,txt.RED)
    write('の三枚おろし',87,920,353)
    for d,y,b in [(3,10,5),(3,4,4),(3,0,0),(3,-4,-4),(3,0,-3),
                                   (3,2,2),(3,0,0),(3,-2,-2),(3,-1,-1),(3,0,0)]*2:
        o=im.copy()
        for j,(x,h,k,s,a) in enumerate([(672,515,1,.46,-6),(834,495,0,.46,4),(997,520,2,.45,-6)]):
            t.paste(o,t.school[k],x,h+(-1 if j==1 else 1)*y,s,a+b)
        yield 'title',o,d

# Fish emerges directly from the heart. The last drawing is registered to
# the sky shot, not to another pose of the woman holding a second fish.
def wish():
    cam=(587,94,760)
    base=t.camera(t.base(4,3),*cam)
    keys=[(3,0,0,0,0)]*6+[
        (3,1159,232,6,.19),(3,1172,231,9,.37),(3,1177,230,4,.48),
        (3,1173,227,1,.49),(3,1160,225,1,.50),(3,1152,207,-10,.48),
        (2,1127,178,-12,.46),(2,1094,165,-6,.45),(2,1076,168,3,.43),
        (2,1070,178,5,.43),(2,1069,186,3,.43),(2,1068,186,0,.43)]
    for i,(d,x,y,a,s) in enumerate(keys):
        o=base.copy()
        buf.clear()
        if i<8:
            z=[.49,.89,1.03,.99,1,1,.82,.45][i]
            if i<7:
                oval(1047,278,9,8,w.PAPER,3,w.SEPIA)
                oval(1028,293,5,5,w.PAPER,2,w.SEPIA)
            w.bubble(0,i,1160,233,z*.94,-6)
        if 7<=i<=10:
            g(1165,229,0,[.98,1,.83,.67][i-7])
            for a0 in [-64,-16,40,128,178,236]:
                g(0,0,a0)
                line(f'M{83+(i-7)*14} 0 h{22-(i-7)*5}',5,'#b75449',.86)
                end()
            end()
        if 10<=i<=15:
            w.heart(x+97,y+38,.25,16)
            if i<14:w.heart(x+124,y+29,.13,-17)
        if buf:overlay(o,*cam)
        if s:t.paste(o,t.school[1],(x-cam[0])*1280/cam[2],(y-cam[1])*1280/cam[2],s*1280/cam[2],a)
        yield 'wish',o,d

def tip():
    # Rim passes in front of the captive fish. Tip the hoop until the
    # little fish flips clear; the close shot ends at the mouth of the jar.
    bg=t.camera(t.base(4,3),490,342,434)
    keys=[(3,264,225,35,266,229,38,.91),(2,281,214,38,284,216,38,.92),
          (2,327,204,46,337,210,29,.91),(2,387,182,64,409,205,17,.83),
          (2,410,169,86,465,193,5,.81),(2,393,145,96,490,224,26,.77),
          (2,315,97,100,480,282,61,.74),(2,180,8,104,462,382,83,.69),
          (2,-96,-120,100,448,510,87,.60)]
    for j,(d,x,y,r,fx,fy,a,s) in enumerate(keys):
        im=bg.copy()
        buf.clear()
        g(x,y,r)
        path('M-24 180 L-20 1010 L24 1010 L19 178Z','#dfad71',8)
        line('M6 213 L7 920',5,'#fff1c9')
        oval(0,0,147,195,'#ffe7cf',op=.83)
        for i in range(2):
            g(0,0,0,-1 if i else 1,1)
            for dx,dy,h in [(-142,20,88),(-136,68,119),(-122,104,151),(-96,145,171),(-58,174,187),(-14,190,188),(47,181,122)]:
                line(f'M{dx} {dy} Q{dx+29} 0 {dx+92} {-h}',3.9,'#9e693c',.67)
            end()
        end()
        overlay(im,0,0,1280)
        if j<4:t.paste(im,t.school[1],fx,fy,s,a)
        buf.clear()
        g(x,y,r)
        oval(0,0,148,195,'none',23,'#472414')
        oval(0,0,148,195,'none',14,'#ebb779')
        for ang in range(0,360,20):
            g(148*cos(ang*pi/180),195*sin(ang*pi/180),ang+9)
            line('M-11 -1 L11 2',5,'#673821')
            end()
        path('M-28 188 L26 188 L24 237 L-26 239Z','#91543c',5)
        line('M-22 205 L24 205 M-23 219 L21 218',5,'#f1d3a2')
        end()
        overlay(im,0,0,1280)
        if j>=4:t.paste(im,t.school[1],fx,fy,s,a)
        yield 'tip',im,d

def intro():
    yield from card()
    first=True
    for name,im,d in snow.seq():
        if name=='net' and first:
            yield from wish()
            first=False
        yield name,im,d
    yield from tip()

def market():
    route=[(2,642,540,88,.44),(2,644,578,79,.38),(2,644,620,45,.29),
           (2,644,642,-6,.25),(2,646,627,-12,.26),(3,653,615,-4,.26),
           (3,641,621,0,.26),(3,641,621,0,.26),(37,641,621,0,.26)]
    # Cap the jar on the first beat. Hold the relaxed expression, with
    # little exhalation marks instead of replaying the heart's birth.
    for j,(im,d) in enumerate(jars.collect(0,view=w.CAM[0],route=route)):
        if j<8:yield 'jar0',im,d
        else:
            for i,n in enumerate([3]*9+[10]):
                o=im.copy()
                buf.clear()
                if i<7:
                    g(866-i*6,470-i*4,12,.46+i*.08)
                    line('M-10 2 Q-32 23 -51 9 Q-64 -4 -47 -8 Q-34 -9 -39 1',5,'#94583b',1-i*.125)
                    end()
                    overlay(o,*w.CAM[0])
                yield 'jar0',o,n
    for n in range(1,4):
        for im,d in w.collect(n):yield 'jar'+str(n),im,d
    for im,d in jars.wicker():yield 'wicker',im,d
    for im,d in w.tie():yield 'tie',im,d
    for i in range(13):
        jars.stone(i)
        start=next(j for j,d in enumerate(buf) if 'M64 583 L189 145' in d)
        buf[start]=buf[start].replace('743','803').replace('739','799')
        buf.insert(start,'<g transform="translate(0 -51)">')
        end()
        yield 'stone',render(),2 if i!=12 else 5
