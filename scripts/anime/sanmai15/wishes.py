"""Four small attachments on a snowy day. All timed on held drawings."""
import town as t
import market,meal
from ending import overlay
from motion import *

# Positions are in full-resolution art coordinates in each shot.
CAM=[(134,111,1120),(125,120,1184),(120,55,1152),(182,122,1144)]
CLOUD=[(621,264),(597,281),(582,201),(1187,235)]
PAPER='#fff0d7'
SEPIA='#5c3826'
PINK='#ae4646'
COLS=['#d75c61','#367570','#ac5b16','#704776']
def glint(x,y,k,color):
    g(x,y,5,k)
    path('M-4 -5 L1 -26 L5 -6 L20 0 L4 4 L-2 23 L-6 6 L-21 2Z','#fffcd4',2.8,color)
    end()

def heart(x,y,s=1,a=0):
    g(x,y,a,s)
    path('M0 -24 C-18 -67 -76 -38 -48 6 Q-34 26 0 50 C103 -14 29 -77 0 -24Z','#ffc4ac',5,PINK)
    path('M-45 1 C-24 11 -18 20 31 12 Q20 32 0 44Z','#ed806f',op=.54)
    line('M-38 -20 Q-33 -33 -22 -31',7,white)
    end()

def stack(x,y,num):
    for j in range(num):
        g(x+[0,1,0,-2,1][j],y-j*13)
        path('M-30 1 L-30 -9 Q-3 -26 29 -10 L30 2 C31 20 -33 20 -30 1Z','#f2a637',3.5,'#7d4015')
        oval(0,-9,30,12,'#ffda6c',3.3,'#874b1c')
        oval(0,-9,13,4,'none',2.5,'#bc701e')
        line('M-17 3 l-1 5 M-12 4 v5 M17 3 v5 M23 2 v4',2.4,'#a96625')
        line('M-26 -10 Q-15 -19 2 -18',3,white)
        end()

def star(x,y,k):
    g(x,y,5,k)
    path('M-7 -7 L-1 -22 L7 -7 L23 -7 L11 4 L15 19 L0 12 L-17 21 L-12 3 L-23 -8Z','#ffdb6d',2.4,'#895734')
    end()

def emblem(n,i):
    beat=[.84,1.08,.98,1,1.01,.98,1.05,1.01,1,.98,1,1][min(11,i)]
    if n==0:
        heart(-12,3,beat,-12)
        if i>=1:heart(49,[-12,-17,-21,-19,-15][min(i-1,4)],.47*beat,19)
        if i>=2:heart(-67,18,.29,5)
    elif n==1:
        # Anxiety knots up, then its trailing end springs loose.
        g(-4,0,[-5,4,0,-2,3,0,-3,0][min(i,7)],beat)
        oval(0,0,73,42,'#bad5c7',op=.66)
        knots=['M-72 35 C-30 28 -32 -76 38 -28 C85 15 -5 60 -34 31 C-96 -36 -8 -76 50 -9 Q78 40 15 41',
               'M-59 -7 C-51 -74 40 48 -9 44 C-84 37 14 -84 47 -26 C88 32 -77 71 -52 -7 C-36 -52 80 -34 47 21',
               'M-36 -31 C-96 59 77 -18 7 -36 C-56 -50 14 81 38 7 Q46 -61 -30 17 Q-75 48 13 32 Q55 31 74 -31']
        for a,d in enumerate(knots[:min(3,i+1)]):line(d,4.5,['#39545a','#4b6865','#382d26'][a])
        end()
    elif n==2:
        stack(-43,25,min(3,i+2))
        stack(5,32,min(5,i+2))
        stack(49,33,min(2,i+1))
        if i>=1:glint(54,-29,[.51,.96,.66,.44,.53,.88,.51][min(6,i-1)],'#ba671c')
    elif n==3:
        path('M-53 8 Q-73 -16 -41 -37 Q-32 -70 0 -54 Q45 -66 53 -34 Q91 -23 64 16 Q69 42 30 40 Q4 72 -21 46 Q-77 54 -53 8Z','#615575')
        path('M-17 -38 C-34 -4 -12 19 25 9 C-13 61 -70 -4 -17 -38Z','#ffda79',2,'#39304b')
        star(23,-20,.54*beat);star(42,2,.39);star(1,25,.35)
    else:
        # The cat is full but is already thinking of one more helping.
        oval(0,24,83,22,'#fcf0d9',3,SEPIA)
        oval(0,23,70,15,'none',2.5,'#58737a')
        g(-4,7,-9)
        path('M-65 -27 Q-44 -6 -64 17 Q-13 10 62 16 L63 2 Q-9 -21 -65 -27Z','#dd8d40',4,'#834020')
        line('M-54 11 Q-1 7 58 13',5,'#ffdb85')
        for x in [-34,-12,12,32]:line(f'M{x} {-14+x*.18} q9 10 6 19',5,'#814121')
        end()
        line('M-30 -25 q-8 -7 -1 -14 t-4 -12 M-4 -20 q-9 -7 1 -16',3,'#b37643')
        heart(49,-29,.34*beat,11)

def bubble(n,i,x,y,z,angle=0):
    g(x,y,angle,z)
    path('M-109 -3 C-130 -38 -94 -61 -68 -59 Q-56 -92 -17 -76 Q9 -98 35 -72 C67 -80 83 -63 86 -48 Q125 -44 111 -5 C139 22 108 49 88 45 C84 72 58 78 37 69 Q2 91 -20 72 C-57 84 -80 70 -83 48 Q-124 40 -109 -3Z',PAPER,4.8,SEPIA)
    line('M-99 24 Q-107 15 -102 4 M56 -64 Q72 -60 76 -46',2.6,'#d3945c')
    emblem(n,i)
    end()

def seed(n):
    # Anticipation, caught between the wish and the jar. Exposures total
    # 12 frames per person. The old lid hits and final holds stay intact.
    sx,sy=[(832,552),(802,393),(953,361),(985,458)][n]
    poses=[(3,sx,sy,0,0),(3,sx,sy,0,0),(2,sx,sy,12,.20),
           (2,sx-36,sy-20,11,.39),(2,sx-49,sy-21,8,.53)]
    if n==1:poses[-2:]=[(2,776,414,12,.38),(2,743,422,9,.48)]
    if n==2:poses[-2:]=[(2,968,376,4,.38),(2,1011,389,-2,.49)]
    if n==3:poses[-2:]=[(2,1022,448,1,.39),(2,1045,450,4,.52)]
    return poses

def collect(n):
    route=seed(n)+list(t.jars[n])
    # The little pink fish checks its flight, then is pulled free.
    if n==0:route[5:6]=[(3,838,565,-9,.64),(3,862,577,-4,.66)]
    if n==1:route[5:6]=[(2,790,435,-13,.55),(2,876,481,0,.6)]
    if n==2:route[5:9]=[(4,1051,396,0,.58),(2,994,405,18,.61),(2,855,404,17,.58),(2,739,374,-7,.54)]
    if n==3:route[5:12]=[(5,1059,447,6,.59),(3,965,445,12,.57),(3,866,450,-15,.55),
        (3,793,481,-34,.49),(3,826,457,-13,.54),(3,932,446,5,.55),(3,917,452,0,.56)]
    x0,y0,w=CAM[n]
    for i,(im,d) in enumerate(market.collect(n,view=CAM[n],route=route)):
        buf.clear()
        x,y=CLOUD[n]
        _,fx,fy,_,s=route[i]
        sign=-1 if n==3 else 1
        if n==3 and i in (1,2,3,4,9,10,11,12):
            # The second ping pulls the purple fish back to the handset.
            g(1001,440,7,1 if i in (2,10,11) else .73)
            line('M-48 -21 l-10 -18 M-28 -35 l-2 -17 M-7 -34 l9 -17',5,'#c46c49')
            end()
        duration=[9,8,7,12][n]
        if i<duration:
            k=duration-1-i
            z=[.54,.91,1.03,.98,1][min(i,4)]*[.46,.79,1][min(k,2)]
            if k<2:
                x+=(fx-x)*(.05 if k else .14)
                y+=(fy-y)*(.07 if k else .25)
            if k>=2:
                for j,(a,b,r) in enumerate([(137,36,13),(166,57,7)]):
                    oval(x+sign*a,y+b,r,r*.9,PAPER,3.4,SEPIA)
            bubble(n,i,x,y,z,[-4,3,0,-2][n])
        # A small echo travels *behind* the tail into the open bottle.
        a=i-duration+2
        if 0<=a<=3 and s>0:
            g(fx+min(121,112*s*2)+[59,48,32,5][a],fy-[45,56,43,39][a],-15,[.28,.23,.15,.08][a])
            if n==0:heart(0,0)
            elif n==1:line('M-39 24 C-64 -72 86 -30 21 16 Q-33 46 1 -48',11,COLS[n])
            elif n==2:stack(0,0,1)
            else:star(0,0,1.8)
            end()
        if buf:overlay(im,x0,y0,w)
        yield im,d

def ending():
    for i in range(22):yield 'bite',meal.eating(i),2 if i<14 else 3
    for i in range(20):
        im=meal.belly(i,breath=False)
        buf.clear()
        if i>=10:
            k=i-10
            z=[.36,.75,1.10,1.03,1,1.03,1,1,.79,.27][k]
            if k<9:
                oval(786,291,11,10,PAPER,4,SEPIA)
                oval(830,247,19,16,PAPER,4,SEPIA)
            bubble(4,k,1014,185,z*1.34,-4)
            overlay(im)
        yield 'belly',im,3
    yield from meal.night()

def seq():
    for n in range(4):
        for im,d in collect(n):yield 'jar'+str(n),im,d
    for im,d in market.wicker():yield 'wicker',im,d
    for im,d in tie():yield 'tie',im,d
    for i in range(13):
        market.stone(i)
        # Elevate the stone and BOTH paws together to preserve contact.
        start=next(j for j,d in enumerate(buf) if 'M64 583 L189 145' in d)
        buf[start]=buf[start].replace('743','803').replace('739','799')
        buf.insert(start,'<g transform="translate(0 -51)">')
        end()
        yield 'stone',render(),2 if i!=12 else 5

def tug():
    # Keep the original head and body. Re-ink the pull with bent elbows,
    # a paw on either side of the ears and a shorter span of cloth.
    im=t.mark(t.cel(9,1).copy(),767,559,22).crop((306,338,1234,860))
    paper=im.crop((50,270,165,442)).resize((242,192),t.L)
    buf.clear()
    for side in [-1,1]:
        m=Image.new('L',im.size)
        outline=[(213,239),(294,238),(310,230),(312,259),(302,266),(302,289),
                 (302,294),(310,325),(341,342),(349,348),(303,360),(297,402),
                 (287,420),(223,394),(176,343),(175,276),(212,270)]
        t.ImageDraw.Draw(m).polygon([(460+side*(460-x),y) for x,y in outline],255)
        off=154 if side<0 else 524
        im.paste(paper,(off,228),m.crop((off,228,off+242,420)))
        g(460,0,0,-side,1)
        path('M-177 424 L-172 416 Q-247 384 -257 295 L-201 279 Q-174 320 -111 349 Q-84 372 -37 383 L-55 404Z','#ffefda')
        line('M-177 424 L-172 416 Q-247 384 -257 295 M-201 279 Q-174 320 -111 349',6.6,'#342010')
        path('M-146 224 L-280 270 L-314 275 L-306 309 L-240 280 L-139 241Z','#fff3df',4.7,'#462616')
        line('M-200 247 l18 -16 M-277 282 l-29 6 M-277 287 l-20 9',2.5,'#cb9971')
        path('M-210 290 Q-223 300 -235 295 Q-247 306 -259 297 C-287 292 -256 239 -227 244 Q-192 242 -197 275 Q-198 292 -210 290Z','#ffefda',6,'#342010')
        line('M-210 290 q4 -16 -3 -20 M-235 295 q4 -13 -2 -20',4.5,'#342010')
        end()
    return overlay(im.resize((1280,720),t.L),0,0,928)

def tie():
    for i,(im,d) in enumerate(t.tie()):
        yield (tug() if i==1 else im),d
