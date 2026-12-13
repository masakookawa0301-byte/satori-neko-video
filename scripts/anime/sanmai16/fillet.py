"""One backbone. The two soft rib flaps stay on the fillets until trimmed."""
from unittest.mock import patch
from contextlib import contextmanager
from math import sin,pi
import carve as c
from volume import (geometry, Pose, cast, draw_piece, board, path, line, pts, g, end,
                    oval, render, white, spark)
import board13

def spine():
    # c.rack has already put the origin at the collar, x-axis along the tail.
    # Leave a hint of flesh under the vertebrae. Short neural processes
    # dorsally, haemal processes ONLY caudal to the abdominal cavity.
    path('M364 380 Q501 351 716 380 L963 388 L968 415 Q646 421 534 427 Q438 438 368 420Z',
         '#df8674',3,'#90574b',.85)
    path('M370 392 Q662 383 971 398 L967 409 Q613 399 371 415Z','#ffc9a2')
    for j in range(18):
        x=389+j*32
        for side in (-1,1):
            if side==1 and j<9:continue
            h=side*((61 if side<0 else 46)*(1-(j/18)**1.7)+8)
            path(f'M{x-5} 400 q9 {h*.42} 28 {h} q-6 {-h*.58} -18 {-h}Z',
                 '#fff1d0',2.8,'#865550')
    line('M370 400 Q569 398 975 400',15,'#784437')
    line('M370 400 Q569 398 975 400',9,'#f3cca6')
    for j in range(18):
        x=372+33*j
        h=14-.48*j
        path(f'M{x} {400-h} q14 {h*.7} 30 0 q4 {h} 0 {2*h} q-16 {-h*.63} -30 0 q4 {-h} 0 {-2*h}Z',
             white,2.5,'#744038')
    oval(373,400,7,14,'#ffebc5',3,'#764536')
    oval(374,400,2.8,6,'#c58461')

# Each row lies in the flesh face of the deformed mesh. The ventral margin is
# the near edge of both shots. The sheet narrows towards the end of the cavity.
def membrane(p,cut=0,slip=0,tilt=0):
    mesh=geometry(p)[1,:,:,:2]
    def at(j,v):
        k=12-round((9,10,10,10,9,8,6)[j]*v)
        x,y=mesh[2+2*j+round(3.1*v*(2-v)),k]
        x+=16*sin(v*pi)+v*(11-j*1.5)
        y+=(2,-1,0,2,-2,1,4)[j]
        q=min(1,max(0,(cut-(6-j))*.49))
        return (x+q*tilt*(.65+v*.37), y+q*slip*(1.05-.16*v))
    boundary=[(x-6,y-4) for x,y in (at(j,0) for j in range(7))]
    for j in reversed(range(7)):
        x,y=at(j,1)
        if j==6:boundary+=[(at(6,0)[0]+26,at(6,0)[1]+15),(x+14,y-18)]
        boundary.append((x+4,y+5))
    boundary.append((at(0,.5)[0]-19,at(0,.5)[1]))
    if slip>5:
        path(pts([(x+1,y+6) for x,y in boundary])+'Z','#854331',op=.21)
    path(pts(boundary)+'Z','#ffbb96',3,'#a15041',.93)
    for j in range(7):
        a,b=at(j,0);x,y=at(j,1)
        # The ribs lie in a paper-thin layer of the belly, not a free comb.
        d=f'M{a:.2f} {b:.2f} Q{max(a,x)+28:.2f} {(b+y)*.5:.2f} {x:.2f} {y:.2f}'
        line(d,6.6,'#ae664b')
        line(d,3.9,'#fff8d7')
        oval(a,b,3,2.7,white)

def muscle(p):
    draw_piece(p)
    twist=p.twist[0] if isinstance(p.twist,tuple) else p.twist
    # The first fillet is parked skin-up. Its ribs face the board.
    if twist>=129:
        membrane(p)

@contextmanager
def skeleton():
    with patch.object(board13,'bones_without_tail',spine),patch.object(c,'draw_piece',muscle):
        yield

# Key the edge under the rib roots, then glide along their arc. The shaving
# folds over the flat, follows it onto the board and *stays* there on the hold.
# tip x,y, pitch, freed ribs, distance, lateral sweep
TRIM=[
 (863,671,-52,0,0,0),(747,491,-54,0,0,0),
 (690,415,-59,0,0,0),(664,393,-61,0,0,0),
 (643,384,-63,1,5,0),(607,379,-65,2,12,2),(553,379,-66,4,23,3),
 (498,378,-65,6,36,5),(455,384,-63,7,47,4),
 (425,407,-62,8,64,0),(415,451,-64,8,88,-9),
 (402,506,-67,8,115,-17),(417,568,-64,8,145,-20),
 (491,630,-57,8,166,-21),(658,729,-50,8,159,-22),(905,801,-49,8,160,-22)]
def trim(i,other):
    board()
    g(640,323,0,1.36,1.32)
    # Opposite fillet, turned over from its skin-up position on the board.
    if other:g(0,0,0,-1,1)
    g(-648,-406)
    p=Pose(424,0,180,turned=True)
    cast(p);draw_piece(p)
    x,y,a,cut,slip,tilt=TRIM[i]
    if cut:
        # A shallow, pale plane is uncovered under the sheet.
        line('M457 392 Q551 376 650 395',4,'#b76c56',.9)
        path('M458 400 Q558 379 653 398 L693 455 Q574 460 469 487 Q481 426 458 400Z',
             '#ffe3ba',op=.57)
        line('M477 474 Q593 440 675 450',3,'#fff2d3')
    c.paw(642,346,11,.83,.97 if 3<=i<=11 else 1)
    if not cut:membrane(p)
    if i<15:board13.blade(x,y,a,.97)
    if cut:membrane(p,cut,slip,tilt)
    if i in (11,12,13):spark(406,508,1+2*(i-11),.54)
    end()
    if other:end()
    end()

def sequence():
    with skeleton():
        for name,im,d in c.run():
            if name=='ribs':break
            yield name,im,d
    for other,ii in [(False,range(16)),(True,[0,2,3,4,6,7,8,9,10,11,12,13,14,15])]:
        for i in ii:
            trim(i,other)
            yield ('ribs2' if other else 'ribs'),render(),(4 if i==15 else 2)
