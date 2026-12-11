# 三枚おろし：1つのBlenderシーンから捌くカットの下絵（各カット最初・最後）を書き出す
# 使い方: python3 scripts/anime/blender_sanmai.py OUTDIR
import bpy, math, sys, os
from mathutils import Vector
OUTDIR=sys.argv[1]
PURPLE=(0.72,0.62,0.85); PINK=(0.98,0.75,0.75); WHITE=(0.98,0.97,0.94); STEEL=(0.75,0.77,0.80); WOOD=(0.70,0.52,0.32); BOARD=(0.93,0.80,0.62); BONE=(0.97,0.95,0.9)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='FLAT'; S.display.shading.color_type='OBJECT'
    S.display.shading.show_object_outline=True; S.display.shading.object_outline_color=(0.1,0.08,0.07)
    S.world=bpy.data.worlds.new('w'); S.world.color=(0.95,0.91,0.84); S.view_settings.view_transform='Standard'; S.display.shading.background_type='WORLD'
    S.render.resolution_x=1536; S.render.resolution_y=1024
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-0.06)); b=bpy.context.object; b.scale=(5,3.2,0.12); col(b,BOARD)
    return S
def col(o,c):
    o.color=(*c,1); m=bpy.data.materials.new('m'); m.diffuse_color=(*c,1); o.data.materials.append(m)
def fin(pts,c=PURPLE,parent=None):
    me=bpy.data.meshes.new('fin'); me.from_pydata([Vector(p) for p in pts],[],[list(range(len(pts)))]); me.update()
    o=bpy.data.objects.new('fin',me); bpy.context.scene.collection.objects.link(o)
    o.modifiers.new('s','SOLIDIFY').thickness=0.03; col(o,c)
    if parent: o.parent=parent
    return o
def limb(p0,p1,r):
    p0=Vector(p0);p1=Vector(p1);d=p1-p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=d.length,location=(p0+p1)/2)
    o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); col(o,WHITE); return o
def paw(loc,sc):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc); p=bpy.context.object; p.scale=sc; col(p,WHITE); return p
def body(cut_x=None, head=True, half=None, z=0.22, sy=0.55, sz=0.24, color=PURPLE):
    """尾は -X。cut_x: これより +X を切り落とす。half: 'top' で上半身だけ（片身）"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(0,0,z)); f=bpy.context.object
    f.scale=(1.35,sy,sz); bpy.ops.object.transform_apply(scale=True)
    for v in f.data.vertices:
        if v.co.x<0:
            k=1-0.72*(-v.co.x/1.35)**1.6; v.co.y*=k; v.co.z=z+(v.co.z-z)*k
        elif head and v.co.x>0.9: v.co.y*=1-0.35*(v.co.x-0.9)/0.45
    def boolcut(loc,scale):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc); c=bpy.context.object; c.scale=scale
        m=f.modifiers.new('b','BOOLEAN'); m.object=c; bpy.context.view_layer.objects.active=f; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
    if cut_x is not None: boolcut((cut_x+1.0,0,z),(2,3,3))
    if half=='top': boolcut((0,0,z-1.0+0.02),(4,3,2))
    if half=='bottom': boolcut((0,0,z+1.0-0.02),(4,3,2))
    col(f,color); return f
def fins(z=0.22,dorsal=True):
    fin([(-1.25,0,z+.02),(-1.85,0.42,z+.02),(-1.7,0.05,z+.02),(-1.7,-0.05,z+.02),(-1.85,-0.42,z+.02)])
    if dorsal: fin([(-0.6,0.42,z+.04),(-0.2,0.75,z+.04),(0.35,0.56,z+.04),(0.45,0.5,z+.04)])
    fin([(-0.75,-0.36,z+.02),(-0.55,-0.6,z+.02),(-0.3,-0.45,z+.02)])
def cutface(x,z=0.22):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1,depth=0.01,location=(x+0.001,0,z),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.scale=(0.235,0.47,1); col(c,PINK)
def head(x):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(x,0,0.22)); h=bpy.context.object; h.scale=(0.42,0.42,0.22); col(h,PURPLE)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=(x+0.15,-0.3,0.32)); e=bpy.context.object; e.scale=(0.06,0.04,0.06); col(e,(0.2,0.2,0.25))
def deba(tip, yaw=0, pitch=0, roll=0, length=2.2):
    """tip=刃先の位置。yaw=0で刃先が -X（柄は +X）。roll=0で刃は下(-Z)。roll=90で刃が奥(+Y)に向いて寝る"""
    e=bpy.data.objects.new('knife',None); bpy.context.scene.collection.objects.link(e)
    bpy.ops.mesh.primitive_cube_add(size=1); bl=bpy.context.object; bl.scale=(length*0.6,0.025,0.42)
    for v in bl.data.vertices:
        if v.co.x<0 and v.co.z<0: v.co.z+=0.0
        if v.co.x<0 and v.co.z>0: v.co.z-=0.35  # 峰が刃先へ下がる
    bl.location=(length*0.3,0,0.0); col(bl,STEEL); bl.parent=e
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07,depth=0.8,location=(length*0.6+0.4,0,0.12),rotation=(0,math.pi/2,0)); h=bpy.context.object; col(h,WOOD); h.parent=e
    p=paw((length*0.6+0.45,0,0.22),(0.3,0.2,0.18)); p.parent=e
    e.location=tip; e.rotation_euler=(math.radians(roll),math.radians(pitch),math.radians(yaw))
    bpy.context.view_layer.update()
    w=e.matrix_world @ Vector((length*0.6+0.5,0,0.25))
    limb(w, w+Vector((1.1,-0.9,1.8)),0.17)
def camera(S,loc=(0.9,-3.6,4.4),target=(0.3,0,0.2),lens=38):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object
    c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; S.camera=c
def render(S,name):
    S.render.filepath=os.path.join(OUTDIR,name+'.png'); bpy.ops.render.render(write_still=True)
os.makedirs(OUTDIR,exist_ok=True)
# --- cut12a 頭を落とす：頭は右(+X)、腹は手前。包丁を立てて胸びれの後ろに斜めに当てる
for name,dz,split in [('cut12a_01',0.9,False),('cut12a_02',0.0,True)]:
    S=reset(); body(cut_x=0.9 if split else None,head=True); fins(); head(1.3 if split else 1.15)
    if split: cutface(0.9)
    paw((-0.2,0.2,0.48),(0.32,0.26,0.16)); limb((-0.2,0.25,0.5),(-0.4,1.6,2.2),0.2)
    deba((0.92,-0.1,0.05+dz),yaw=0,pitch=-70,roll=0)
    camera(S); render(S,name)
# --- cut12b 腹側：胴（頭なし）、刃を寝かせて腹側から尾へ
for name,x in [('cut12b_01',0.95),('cut12b_02',-0.7)]:
    S=reset(); body(cut_x=0.75,head=False); fins(); cutface(0.75)
    paw((-0.1,0.2,0.48),(0.32,0.26,0.16)); limb((-0.1,0.25,0.5),(-0.3,1.6,2.2),0.2)
    deba((x,-0.15,0.16),yaw=0,roll=90); camera(S); render(S,name)
# --- cut12c 背側：魚を回して背を手前に（Z軸180°ではなく、Yを反転して背びれを手前に）
for name,x in [('cut12c_01',0.95),('cut12c_02',-0.7)]:
    S=reset(); body(cut_x=0.75,head=False); cutface(0.75)
    fin([(-1.25,0,.24),(-1.85,0.42,.24),(-1.7,0.05,.24),(-1.7,-0.05,.24),(-1.85,-0.42,.24)])
    fin([(-0.6,-0.42,.26),(-0.2,-0.75,.26),(0.35,-0.56,.26),(0.45,-0.5,.26)])
    paw((-0.1,0.25,0.48),(0.32,0.26,0.16)); limb((-0.1,0.3,0.5),(-0.3,1.6,2.2),0.2)
    deba((x,0.1,0.3),yaw=0,roll=-90+180); camera(S); render(S,name)
# --- cut12d 片身をはがす：下の身（中骨付き）＋上の片身を左手で持ち上げる
for name,lift in [('cut12d_01',0.0),('cut12d_02',1.0)]:
    S=reset(); body(cut_x=0.75,head=False,half='bottom',color=PINK); fins(dorsal=False)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03,depth=2.0,location=(-0.3,0,0.235),rotation=(0,math.pi/2,0)); col(bpy.context.object,BONE)
    t=body(cut_x=0.75,head=False,half='top'); t.location=(0.15*lift,0.25*lift,0.5*lift); t.rotation_euler=(math.radians(-25*lift),0,0)
    paw((0.1,0.3+0.25*lift,0.5+0.55*lift),(0.32,0.26,0.16)); limb((0.1,0.35+0.25*lift,0.55+0.55*lift),(-0.1,1.7,2.6),0.2)
    (deba((-0.8,-0.2,0.24),yaw=0,roll=90) if lift==0 else None); camera(S); render(S,name)
print('done')
