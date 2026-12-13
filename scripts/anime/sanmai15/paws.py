"""Short foreshortened paws for the board, with a bent wrist at the handle."""
from contextlib import contextmanager,ExitStack
from unittest.mock import patch
import motion as m
from motion import buf,path,line,g,end
from volume import pt
import board13,carve,comedy,market

def palm(x,y,ang=0,s=1,sq=1):
    g(x,y,ang,s*1.10,s*sq)
    # A broad pad and two shallow toe clefts. The wrist curves towards
    # the shoulder instead of continuing as a straight parallel pair.
    path('M-126 -810 Q-128 -286 -83 -156 C-82 -129 -117 -102 -106 -51 Q-99 -7 -62 -12 Q-32 10 2 -4 Q47 9 73 -16 C109 -23 118 -80 98 -116 Q79 -145 86 -190 Q92 -272 142 -808','url(#paw)',7.2)
    path('M-107 -67 Q-100 -27 -67 -30 Q-47 -11 1 -20 Q66 -15 95 -55 Q91 -23 71 -21 Q42 4 2 -9 Q-32 5 -63 -17 Q-94 -12 -107 -67','#c98f69',op=.18)
    line('M-62 -12 Q-74 -36 -57 -61 M2 -4 Q-9 -28 6 -54',5)
    end()

def press(x,y,ang=0,s=1,sq=1):
    if x==0:palm(x,y,ang,1.29,sq)
    elif y>0:palm(x,y*.907,ang,s*1.02,sq)
    else:palm(x,y,ang,s*1.02,sq)

def stone(x,y,ang=0,s=1,sq=1):
    palm(x,y+(6 if x<500 else -14),ang*.6,s*1.08,sq)

def station():
    # Move the near shoulder closer to the left edge. Keep the entire
    # cut and the tail inside the same locked frame throughout the turn.
    g(569,354,0,1.18,.82)
    g(-741,-385)

def hold(p,u=.19,v=-.13,ang=-79,off=0,sq=1,skin=True):
    # Contact is on the actual curved surface even at the apex.
    x,y=pt(p,u-.10,v,skin)
    g(x+24-off*.82,y,-90+(ang+90)*.60,1.01,.84*sq)
    path('M-142 -690 Q-123 -326 -93 -154 C-83 -121 -113 -106 -105 -62 Q-105 -17 -60 -13 Q-24 7 6 -4 Q41 5 72 -17 C109 -33 116 -78 92 -132 Q80 -172 88 -216 Q96 -313 145 -682','url(#paw)',7)
    path('M-101 -73 Q-92 -41 -57 -34 Q-39 -18 6 -22 Q69 -16 99 -63 Q90 -15 69 -21 Q42 0 4 -10 Q-24 0 -60 -18 Q-98 -19 -101 -73','#cca37e',op=.22)
    line('M-60 -13 Q-72 -41 -54 -61 M6 -4 Q-8 -23 10 -48',5)
    end()

def blade(x,y,degrees,size=.82):
    # Keep the stroke. Enter the second seam slightly lower to clear the paw.
    if (x,y,degrees)==(399,411,9):x,y=454,458
    if (x,y,degrees)==(352,483,6):x,y=358,515
    m.knife(x,y,degrees,size)
    assert 'M-231 904' in buf[-3] and buf[-1]=='</g>'
    del buf[-3:]
    # Flex the wrist toward the nearest frame edge as the tip sweeps past.
    bend=min(37,max(4,abs(degrees if degrees>0 else degrees+180)-12))
    if -80<degrees<=0:bend=max(-30,degrees*.74)
    g(-38,558,-bend)
    path('M-149 1210 Q-101 215 -90 85 C-91 38 -128 8 -100 -57 Q-83 -101 -45 -96 Q-15 -124 18 -103 Q51 -115 81 -79 C119 -63 120 -4 103 25 Q84 51 95 148 Q122 321 174 1196','url(#paw)',8)
    path('M-108 -36 Q-85 46 6 25 Q79 18 104 -27 Q114 54 24 56 Q-89 59 -108 -36','#c7906a',op=.15)
    line('M-45 -96 Q-62 -71 -46 -53 M18 -103 Q6 -85 21 -64 M81 -79 Q64 -63 79 -41',5)
    end();end()

@contextmanager
def cels():
    with ExitStack() as stack:
        for obj,attr,fn in [(m,'paw',press),(comedy,'paw',press),(board13,'paw',press),
                            (market,'paw',stone),(carve,'paw',palm),(carve,'hold',hold),
                            (carve,'station',station),(board13,'blade',blade)]:
            stack.enter_context(patch.object(obj,attr,fn))
        yield
