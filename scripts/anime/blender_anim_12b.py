# cut12b をBlenderで直接アニメにして、墨線＋和紙の見た目に仕上げる試し
import sys, os, math
src=open(os.path.join(os.path.dirname(__file__),'blender_sanmai.py')).read()
src=src[:src.index('os.makedirs(OUTDIR')]
OUT=sys.argv[1]; sys.argv=['x',OUT]
exec(src)
import bpy
from mathutils import Vector
os.makedirs(OUT,exist_ok=True)
N=12
for i in range(N):
    t=i/(N-1); x=0.95-1.65*(t*t*(3-2*t))
    S=reset(); S.render.resolution_percentage=50
    body(cut_x=0.75,head=False); fins(); cutface(0.75)
    # 刃が通ったところに桃色の切れ目
    if x<0.75:
        bpy.ops.mesh.primitive_cube_add(size=1,location=((x+0.75)/2,-0.5,0.2)); c=bpy.context.object; c.scale=(0.75-x,0.03,0.05); col(c,PINK)
    paw((-0.1,0.2,0.48+0.01*math.sin(i)),(0.32,0.26,0.16)); limb((-0.1,0.25,0.5),(-0.3,1.6,2.2),0.2)
    deba((x,-0.15,0.16),yaw=0,roll=90)
    camera(S,loc=(0.9,-3.2,3.6),target=(0.1,0,0.2),lens=40)
    S.render.filepath=f'{OUT}/{i:02d}.png'; bpy.ops.render.render(write_still=True)
