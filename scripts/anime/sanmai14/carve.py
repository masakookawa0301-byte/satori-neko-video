"""A pair of cuts either side of the spine. Times are exposure numbers, at 2s."""
from volume import *
import board13 as b

PARK=Pose(152,edge=1.1,far=1.1)
BASE=Pose(427,0,180)
THICK=(62,49,14)

def hold(p,u=.19,v=-.13,ang=-79,off=0,sq=1,skin=True):
    x,y=pt(p,u,v,skin)
    n=len(buf)
    paw(x+23-off,y,ang,.86,sq)
    for j in range(n,len(buf)):buf[j]=buf[j].replace('-540','-1210')

def station():
    # Room for all three pieces inside the edges of the cutting board.
    g(640,354,0,1.07,.82)
    g(-741,-385)

def rack(p,angle=0,turn=False,flatten=1,bones=True):
    # Both ends of the spine follow the actual cut face. Even in the
    # narrowest drawing the caudal fin has to stay on the peduncle.
    x,y=pt(p,0,0,False)
    tx,ty=pt(p,1,0,False)
    if not bones:
        tx,ty=(pt(p,1,0)+pt(p,1,0,False))*.5
    g(tx-5,ty,0,1,flatten)
    g(-964,-400)
    b.fan(angle,turn)
    end();end()
    if bones:
        a=np.degrees(np.arctan2(ty-y,tx-x))
        sy=.74*flatten*(-1 if turn else 1)
        g(x,y,a,np.hypot(tx-x,ty-y)/607,sy)
        g(-370,-400)
        b.bones_without_tail()
        end();end()

def resting(p):
    cast(p)
    draw_piece(p)

def setup(second=False,angle=0):
    board();station()
    if second:
        resting(PARK)
        rack(Pose(427),angle,True)
    else:
        resting(BASE)
        rack(BASE,angle)

def finish():
    end();end()

# Catch at the shoulder, take up tension, accelerate, sweep through the tip.
# The opposite edge is traversed in reverse without reflecting the fish.
def side(i,second=False):
    setup(second,[0,0,1,2,3,2,0,-3,-7,4,1,-1,-3,-2,0,1,3,1,0][i])
    near=i<10
    j=i if near else i-10
    us=([-.19,-.06,.007,.055,.148,.325,.63,.898,1,1.14] if near else
        [1.19,1.03,.98,.877,.635,.32,.074,.005,-.23])
    u=us[j]
    force=[1,.98,.91,.88,.9,.93,.95,.99,1.045,1][j]
    p=Pose(427,0 if second else THICK,0,force,0,second,
           max(0,u+.02) if near else 1.1,0 if near else max(0,1.02-u))
    if second:cast(p,.5)
    draw_piece(p)
    v=[-.13,-.13,-.10,-.08,-.07,-.05,-.02,.03,.12,.23,.34,.39,.43,.46,.49,.49,.49,.44,.28][i]
    hold(p,v=v,ang=-79-24*(v+.13),sq=force,off=[458,232,47,0,0,0,0,0,0,0][j] if near and not second else 0)
    x,y=pt(p,max(0,min(u,1)),.907 if near else -.922)
    if near:
        y+=[267,91,5,2,0,0,2,6,180,469][j]
        x+=[-55,-24,0,0,0,0,0,0,42,221][j]
        ang=[-9,0,10,17,24,31,39,47,54,58][j]
    else:
        y-=[340,147,6,0,0,1,6,21,344][j]
        x+=[246,91,0,0,0,0,0,-37,-170][j]
        ang=[-164,-160,-154,-146,-139,-135,-128,-122,-117][j]
    b.blade(x,y,ang,.87)
    if j in [4,5,6]:
        a,bx=pt(p,.059 if near else .86,.92 if near else -.92)
        spark(a,bx,1+2*(j-4),.58)
    finish()

# Three independently keyed cross sections. The thin tip is still pinned to
# the backbone four drawings after the thick end has started to lift.
PEEL=[
 (427,THICK,0,1),(427,THICK,0,.96),(427,THICK,0,.93),(427,THICK,0,.96),
 (427,THICK,0,.97),(427,THICK,0,.99),((422,427,427),(68,48,14),(5,1,0),1),
 ((404,425,427),(80,49,14),(14,4,0),1),
 ((373,413,427),(98,54,14),(27,9,0),1),
 ((328,386,427),(115,70,14),(40,17,0),1),
 ((289,357,427),(123,80,14),(46,24,0),1),
 ((277,341,427),(127,85,14),(48,28,0),1),
 ((273,335,428),(129,91,14),(49,30,0),1),
 ((265,322,428),(118,108,14),(46,33,2),1),
 ((234,289,418),(108,125,14),(41,41,6),1),
 ((192,220,363),(74,129,64),(27,43,28),1),
 ((170,168,261),(21,80,135),(9,25,51),1),
 ((159,143,151),(0,11,99),(0,7,35),(.79,.94,1)),
 ((161,161,120),(15,0,43),(3,0,14),(1.16,.78,.96)),
 ((151,154,172),(3,13,0),0,(.96,1.13,.66)),
 ((152,152,138),(0,0,24),(0,0,6),(1.02,.93,1.24)),
 ((152,152,159),0,0,(1,1.04,.87)),
 ((152,152,150),(0,0,5),0,(1,1,1.04)),(152,0,0,1)]
def peel(i):
    setup(False,{14:2,15:9,16:-6,17:3,18:-1}.get(i,0))
    p=Pose(*PEEL[i],slide=[0,1,4,10,12,16,20,24,28,27,24,23,12,0][max(0,i-3)] if i<=16 else 0,edge=1.1,far=1.1)
    cast(p,.72)
    if i<10:
        x,y,a=[(1011,701,9),(952,535,17),(930,434,22),(798,415,14),(618,394,1),
               (495,389,-14),(429,400,-22),(376,479,-31),(332,628,-35),(271,806,-42)][i]
        b.blade(x,y,a,.88)
    draw_piece(p)
    if i<19:hold(p,v=[.19,.075,-.04,-.13][min(3,i)],ang=-79-i*.87,off=[0,61,245,466][max(0,i-15)])
    if 15<=i<=17:spark(942,390,1+2*(i-15),1)
    if 19<=i<=21:spark(968,187,1+2*(i-19),.6)
    finish()

def turn(i):
    board();station()
    resting(PARK)
    p=Pose([427,438,471,508,531,509,467,427,427][i],
           [0,6,24,35,36,20,9,0,0][i],
           [180,169,(141,152,169),(100,112,134),(71,80,95),(34,44,63),(10,13,22),0,0][i],
           [1,1,1,1,1,1,1,.82,1.06][i],turned=True)
    cast(p)
    front=i<4
    if front:draw_piece(p)
    rack(p,[0,0,1,5,2,-9,6,-3,1][i],
         not front,[1,.98,.87,.57,.34,.75,.94,1.07,1][i],front)
    if not front:draw_piece(p)
    hold(p,.19,[-.35,-.32,-.23,-.17,-.13,-.12,-.12,-.12,-.12][i],-79,
         [491,266,41,0,0,0,0,0,0][i],skin=not front)
    finish()

def release(i):
    setup(True,[0,0,0,1,2,0,-2,-4,2,3,1,0][i])
    p=Pose(427,
           [0,0,0,0,(8,0,0),(16,5,0),(32,12,0),(51,22,0),(64,33,2),(72,47,8),(76,49,9),(78,50,10)][i],
           [0,0,0,0,1,3,(7,3,0),(12,6,0),(17,9,0),(21,12,2),(22,13,3),(23,14,4)][i],
           [1,.98,.91,.92,.95,.98,1,1,1,1,1,1][i],turned=True,edge=1.1,far=1.1)
    cast(p)
    if i<11:
        x,y,a=[(267,773,-16),(303,588,-7),(352,483,6),(399,411,9),(463,392,18),(554,388,28),
               (691,389,40),(844,395,49),(946,419,53),(990,584,54),(1122,851,62)][i]
        b.blade(x,y,a,.87)
    draw_piece(p)
    hold(p,v=[.17,.04,-.08,-.13][min(i,3)])
    finish()

# Second side rolls toward the viewer. Show the changing cut plane even
# edge-on. The thin end lands three drawings after the collar.
ROLL=[
 (427,(78,50,10),(23,14,4),1),
 ((442,431,427),(91,61,10),(32,20,4),1),
 ((465,447,427),(118,77,10),(44,28,4),1),
 ((494,463,427),(139,104,10),(59,36,4),1),
 ((525,478,427),(150,118,10),(74,44,4),1),
 ((549,504,433),(137,126,18),(94,60,16),1),
 ((573,530,458),(116,135,54),(122,89,39),1),
 ((589,565,497),(78,122,103),(149,124,78),1),
 ((604,594,548),(53,104,117),(168,155,121),1),
 ((615,614,596),(19,69,108),(177,173,148),1),
 ((617,619,638),(5,27,70),(180,178,165),1),
 ((620,624,657),(0,0,30),(180,180,171),(.72,.96,1)),
 ((617,615,630),(24,0,5),180,(1.19,.74,.94)),
 ((620,618,648),(0,18,0),180,(.91,1.14,.59)),
 ((619,620,605),(4,0,33),(180,180,175),(1.04,.96,1.24)),
 ((619,619,630),0,180,(1,1.03,.84)),
 ((619,619,613),(0,0,8),180,(1,1,1.08)),
 (619,0,180,1)]
def three(i):
    setup(True,{5:-4,6:11,7:-7,8:3,9:-1}.get(i,0))
    p=Pose(*ROLL[i],turned=True,edge=1.1,far=1.1)
    resting(p)
    if i<10:hold(p,v=-.13,ang=-79-i*1.93,off=[0,21,83,232,501,781][max(0,i-4)])
    if i in (6,7,8):spark(950,420,1+2*(i-6),.875)
    if i in (11,12,13):spark(300,640,1+2*(i-11),.83)
    if i in (13,14,15):spark(960,629,1+2*(i-13),.72)
    finish()

def ribs(i):
    board()
    g(640,350,0,1.46,1.42);g(-648,-396)
    p=Pose(424,0,180,turned=True)
    resting(p)
    paw(661,352,13,.89)
    # The small curved sheet departs in one piece. No disconnected rib tips.
    x=[936,801,721,666,558,458,378,319,265,169][i]
    y=[629,523,439,403,393,396,463,564,721,842][i]
    b.blade(x,y,-49,.96)
    if i<9:
        rib=[]
        for k in range(7):
            a,bx=pt(p,.052+.065*k,-.08,False)
            dy=[0,0,0,3,24,43,80,145,268][i]
            dx=[0,0,0,1,6,21,44,79,121][i]
            lift=min(1,max(0,(a-x+90)/175))
            rib.append((a+dx*lift,bx+dy*lift,92-k*6))
        d=pts([(a,y) for a,y,h in rib]+[(a+44,y+h) for a,y,h in rib[::-1]])+'Z'
        path(d,'#ffc493',2,'#bb6e55',.8)
        for a,y,h in rib:
            line(f'M{a} {y} q75 {h*.57} 44 {h}',11,'#955856')
            line(f'M{a} {y} q75 {h*.57} 44 {h}',6,white)
    end();end()

def run():
    for name,f,n in [('side',side,19),('peel',peel,24),('turn',turn,9),
                     ('return',lambda i:side(i,True),19),('release',release,12),
                     ('three',three,18),('ribs',ribs,10)]:
        for i in range(n):
            f(i)
            yield name,render(),12 if name=='three' and i==17 else 2
