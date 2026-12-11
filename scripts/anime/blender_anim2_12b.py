# cut12b：形を作り直したモデルで、フラット／陰影ありの2種をレンダー
import sys, os, math, bpy
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'blender_models.py')).read())
OUT=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 12
for mode in ['flat','shade']:
    pass
for mode in ['flat','shade']:
    os.makedirs(f'{OUT}/{mode}',exist_ok=True)
    for i in range(N):
        t=i/max(N-1,1); s=t*t*(3-2*t); x=0.98-1.7*s
        bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; setup(S,shadow=(mode=='shade'))
        board(); fish('body')
        if x<0.78:
            bpy.ops.mesh.primitive_cube_add(size=1,location=((x+0.78)/2,-0.43,0.16)); c=bpy.context.object; c.scale=(0.78-x,0.02,0.03); col(c,PINK)
        cat_arm((-0.1,0.15,0.55+0.015*math.sin(i*1.3)),(-0.3,3.2,2.2),r=0.25)
        deba((x,-0.05,0.21),yaw=0,roll=90,hand_out=(2.4,-0.2,0.9))
        camera(S)
        S.render.filepath=f'{OUT}/{mode}/{i:02d}.png'; bpy.ops.render.render(write_still=True)
