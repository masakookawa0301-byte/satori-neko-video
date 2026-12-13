"""Town: separate the lid, inked paw, glass, old drawing and flying fish."""
import town as t
from PIL import Image, ImageDraw, ImageFilter
from motion import *
import kitchen

# Local xy relative to the centre of the glass. Stop the net and lid from
# swapping the incoming drawing back to an older version of the fish.
jars=[(641,622),(685,681),(630,580),(652,675)]
interiors=[
    [(107,154),(126,135),(188,136),(208,152),(209,188),(191,208),(139,209),(132,194),(120,186),(107,184)],
    [(120,151),(139,144),(192,144),(201,151),(206,194),(197,213),(143,214),(135,196),(120,188),(110,185)],
    [(102,145),(121,130),(190,130),(219,150),(216,200),(181,223),(145,222),(138,194),(108,180)],
    [(118,150),(133,137),(184,137),(202,150),(202,186),(187,201),(151,204),(146,186),(135,172),(117,169)]
]
def collect(n, *, view=None, route=None):
    x0,y0,w=[(167,208,1040),(125,120,1184),(120,55,1152),(182,122,1144)][n]
    if view is not None:x0,y0,w=view
    fx,fy=[(471,487),(515,543),(451,448),(498,531)][n]
    cx,cy=jars[n]
    old=t.base(n+4,1)
    filled=t.base(n+4,4)
    bg=t.base(n+4,3).copy()
    box=(cx-158,cy-172,cx+100,cy+97)
    clear=old.crop(box)
    # Clean water within a traced glass contour. Leave the paw, rim and
    # outer ink untouched, even when the jar closes.
    mask=Image.new('L',clear.size)
    ImageDraw.Draw(mask).polygon(interiors[n],255)
    mask=mask.filter(ImageFilter.GaussianBlur(1.5))
    if n==3:
        clear.paste(t.base(5,1).crop((648,646,722,705)).resize((101,82),t.L),(108,130))
    # Keep the rim and the foreground paw opaque.
    rows=t.jars[n] if route is None else route
    for j,(d,x,y,r,s) in enumerate(rows):
        left=len(rows)-j-1
        im=(filled if left<=2 else bg).copy()
        t.mark(im,fx,fy,20)
        if n==0 and left<=2:
            # The old capped drawing still showed a third arm below the jar.
            # Switch that part to the snowy background when the far paw rises.
            m=Image.new('L',(118,52))
            ImageDraw.Draw(m).polygon([(4,36),(26,27),(44,14),(54,5),(113,5),(111,48),(9,48)],255)
            im.paste(old.crop((581,726,699,778)),(562,668),m.filter(ImageFilter.GaussianBlur(.85)))
        if n in [0,2] and left>=2:
            ex,ey=[(904,380),(892,242)][n//2]
            p=t.layer(old,(ex-80,ey-92,ex+80,ey+69),8)
            im.paste(p,(ex-80,ey-92),p)
        im.paste(clear,box[:2],mask)
        if left<=2:
            x=cx+[6,3,9,5][n]
            y=cy+([1,3,0,0][n] if left!=2 else 7)
            s=[.264,.25,.284,.225][n]
            if left==2:r=-36
        if s:t.paste(im,t.school[[1,3,2,0][n]],x,y,s,r)
        if n==3:
            # Topmost layer: retain the opaque ink edge over the glass.
            edge=Image.new('L',clear.size)
            ImageDraw.Draw(edge).polygon([(0,169),(124,169),(136,174),(144,181),(149,193),(149,205),(142,221),(0,244)],255)
            im.paste((filled if left<=2 else bg).crop(box),box[:2],edge)
        yield t.camera(im,x0,y0,w),d

def wicker():
    # Draw the bamboo once, then use individual beats for the four fish.
    kitchen.wicker(0)
    basket=render()
    impulses=[(0,-3),(3,4),(6,-3),(9,6)]
    for i in range(15):
        im=basket.copy()
        for j,(x,y,a,s) in enumerate([(686,176,8,1.58),(446,321,-5,1.51),(858,361,12,1.48),(556,516,0,1.78)]):
            at,ang=impulses[j]
            k=min(5,max(0,i-at+1))
            dy=[0,6,-31,-15,4,0][k]*(1.64 if j==3 else .71)
            t.paste(im,t.school[[3,1,2,0][j]],x,y+dy,s,a+ang*[0,-.42,1,.5,-.18,0][k])
        yield im,2 if 7<=i<=12 else 3

def stone(i):
    board()
    # Draw the stone, bevel, reflections and the joint action of the paws on
    # independent layers. Keep the contact point over the wet surface.
    path('M64 583 L189 145 Q190 128 221 128 L762 128 Q793 128 796 157 L947 576 L943 743 L69 739Z','#918370',7)
    path('M64 577 L189 145 Q190 128 221 128 L762 128 Q793 128 796 157 L947 576 Q956 596 924 598 L88 599Z','#b9ac90',7)
    line('M82 575 Q481 581 918 578',5,'#efe1c3')
    for x,y in [(228,494),(384,228),(610,504),(709,262),(552,470)]:
        oval(x,y,21,9,'#a79883',2,'#877762');oval(x-5,y-2,10,4,pale)
    dx=[0,49,116,138,97,22,0,44,105,135,94,21,0][i]
    g(dx,-.91*dx)
    line('M195 506 q47 18 132 2 t82 0 M543 494 q56 -4 78 -18',5,'#fff5d8')
    path('M86 473 Q215 391 851 284 L873 373 L819 388 L830 452 Q356 509 86 473Z','url(#metal)',7)
    path('M102 472 Q299 434 812 404 L816 444 Q370 497 102 472Z','#f9f0db')
    line('M366 456 l85 -6 M485 447 l23 -2',5,white)
    g(855,330,-11)
    path('M-2 -41 L358 -54 Q390 0 358 57 L-3 44Z','#cb925c',7)
    path('M-7 -49 L37 -49 L44 50 L-5 47Z','#524038',6)
    line('M56 -12 h271 M187 27 h128',3,'#9d643a')
    end()
    paw(305,429,18,1.14)
    paw(1022,352,23,1.17)
    for j in range(len(buf)-12,len(buf)):
        buf[j]=buf[j].replace("-540","-970")
    if i in [3,9,12]:spark(245,465,2,.68)
    end()
pale='#fff1d4'

def seq():
    for n in range(4):
        for im,d in collect(n):yield 'jar'+str(n),im,d
    for im,d in wicker():yield 'wicker',im,d
    for im,d in t.tie():yield 'tie',im,d
    for i in range(13):
        stone(i)
        yield 'stone',render(),2 if i!=12 else 5
