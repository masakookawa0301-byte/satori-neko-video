"""瓶、魚籠、ねじり鉢巻き、砥石。前作と同じ24fpsの手付け。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from winter_open import *
from scipy.ndimage import binary_fill_holes
from PIL import ImageDraw
def fish_layer(n):
    p=fish[n%3][0].copy()
    ar=np.array(p)[:,:,:3].astype(int)
    r,g,b=ar.transpose(2,0,1)
    test=[b-g>4,r-g>34,r-b>71][n%3]
    mask=Image.fromarray(np.uint8(test)*255).filter(ImageFilter.MaxFilter(5))
    mask=Image.fromarray(np.uint8(binary_fill_holes(np.array(mask)>0))*255)
    if n==1: ImageDraw.Draw(mask).rectangle((269,137,310,184),fill=0)
    p.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.9)))
    if n==3:
        r,g,b,a=p.split()
        p=Image.merge('RGBA',(g,r,b,a))
    return p
school=[fish_layer(i) for i in range(4)]
@lru_cache(6)
def base(n,k):
    return Image.open(root/f'cut{n:02}_v2'/f'{k:02}.png').convert('RGB')

# The poses are exposure lengths, position, bank angle and relative size.
# Each little fish dives at a different beat, lined up with the jar.
jars=[
 [(6,843,576,-5,.63),(3,801,536,8,.61),(3,773,495,20,.56),(3,713,478,8,.53),(3,691,454,-23,.51),(2,659,475,-54,.47),(2,644,522,-80,.40),(2,643,588,-84,.32),(3,651,644,-16,.31),(3,651,622,0,.34),(6,651,632,0,.34)],
 [(4,981,502,3,.6),(3,934,476,18,.59),(3,841,466,12,.57),(2,761,484,-26,.52),(2,718,511,-47,.44),(2,691,562,-77,.37),(2,688,626,-76,.29),(3,688,674,-14,.3),(6,688,656,0,.3)],
 [(4,1056,348,0,.58),(2,1004,312,21,.61),(2,851,297,-22,.58),(2,739,338,-32,.54),(2,677,416,-52,.44),(2,637,488,-72,.39),(2,631,571,-70,.31),(2,634,623,-6,.34),(5,634,598,0,.34)],
 [(5,1059,427,6,.59),(3,958,391,17,.59),(3,866,402,-15,.55),(3,793,481,-45,.49),(3,826,437,-33,.54),(3,921,389,5,.55),(3,910,393,0,.56),(2,843,429,-31,.53),(2,724,510,-55,.44),(2,662,582,-71,.39),(2,652,650,-75,.3),(2,653,690,-19,.29),(5,653,677,0,.31)]
]
def collect(n):
    x0,y0,w=[(167,208,1040),(125,120,1184),(120,55,1152),(182,122,1144)][n]
    rows=jars[n]
    for j,(d,x,y,r,s) in enumerate(rows):
        k=4 if j>=len(rows)-2 else 3
        im=base(n+4,k).copy()
        # Register the forehead mark to the character in the opening.
        fx,fy=[(471,487),(515,543),(451,448),(498,531)][n]
        mark=layer(im,(fx-24,fy-22,fx+24,fy+22),3)
        clean=layer(im,(fx-29,fy+19,fx+29,fy+31),2).resize((58,56),L)
        paste(im,clean,fx,fy)
        paste(im,mark.resize((39,32),L),fx,fy)
        cx,cy,rw,h=[(641,622,53,35),(685,681,46,30),(630,580,59,45),(652,675,48,31)][n]
        patch=base(n+4,1).crop((cx-rw,cy-h,cx+rw,cy+h))
        im.paste(patch,(cx-rw,cy-h))
        if k==3 and n in (0,2):
            # Match the expression and pose before the jar closes.
            cx,cy=[(904,380),(902,399),(892,242),(890,326)][n]
            patch=layer(base(n+4,1),(cx-80,cy-92,cx+80,cy+69),8)
            im.paste(patch,(cx-80,cy-92),patch)
        if j>=len(rows)-2:x,y,s=cx,cy,.305
        paste(im,school[[1,3,2,0][n]],x,y,s,r)
        yield camera(im,x0,y0,w),d

def tie():
    for k,d in [(1,7),(2,3),(3,3),(4,4),(4,12)]:
        yield camera(mark(cel(9,k).copy(),767,559,22),307,338,928),d
def sharpen():
    for k,d in [(1,3),(2,2),(3,2),(2,2),(1,3),(2,2),(3,2),(2,2),(1,6)]:
        yield camera(cel(10,k),16,63,1504),d

def mark(im,x,y,r):
    # Register a smaller, slightly flattened oval at the same point.
    raw=im.crop((x-r,y-r,x+r,y+r))
    mat=Image.new('L',raw.size)
    ImageDraw.Draw(mat).ellipse((1,1,2*r-2,2*r-2),fill=255)
    paper=raw.crop((r-6,r-6,r+6,r+6)).resize(raw.size,L)
    im.paste(paper,(x-r,y-r),mat.filter(ImageFilter.GaussianBlur(1)))
    raw.putalpha(mat)
    paste(im,raw.resize((round(1.66*r),round(1.16*r)),L),x,y)
    return im

@lru_cache(2)
def catch(k):
    # Reuse the actual ink rim of the old net. Composite the exact same
    # heart fish under a fresh mesh, held on twos with a final rest.
    im=cel(3,k).copy()
    mat=Image.new('L',im.size)
    pen=ImageDraw.Draw(mat)
    pen.polygon([(846,408),(848,392),(854,374),(869,354),(891,331),
        (911,317),(933,306),(952,302),(962,306),(969,322),
        (968,343),(958,371),(940,398),(917,420),(893,434),
        (870,441),(855,436)],fill=255)
    net=Image.new('RGB',im.size,'#ffead5')
    paste(net,school[1],909,373,.48 if k==4 else .46,39 if k==4 else 42)
    pen=ImageDraw.Draw(net,'RGBA')
    for j in range(10):
        t=788+j*23
        pen.line((t,285,t+24,455),fill=(106,54,23,90),width=2)
        pen.line((810,282+j*23,992,204+j*23),fill=(106,54,23,92),width=2)
    im.paste(net,(0,0),mat.filter(ImageFilter.GaussianBlur(1.3)))
    return camera(im,184,40,1344)

def start():
    for i in [0,3,6,9,12,14,*range(16,54,2),*range(54,78,3)]:
        yield prayer(i),3 if i<12 or i>=54 else 2
    for j,(im,d) in enumerate(street()):
        if j>=15:
            if j>=27:im=catch([4,5,4,5][j-27]).copy()
            im=mark(im,463,509,18)
        yield im,d
