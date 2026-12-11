import bpy, math, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def mat(name,col):
    m=bpy.data.materials.new(name); m.diffuse_color=(*col,1); return m
def obj_color(o,col): o.color=(*col,1); o.data.materials.append(mat(o.name,col))
# まな板
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-0.06)); b=bpy.context.object; b.scale=(4.2,2.6,0.12); obj_color(b,(0.93,0.80,0.62))
# 魚の胴（頭を落とした形）：尾は -X、切り口は +X、腹は手前(-Y)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(0,0,0.22)); f=bpy.context.object
f.scale=(1.35,0.55,0.24); bpy.ops.object.transform_apply(scale=True)
for v in f.data.vertices:
    if v.co.x<0:
        k=1-0.72*(-v.co.x/1.35)**1.6
        v.co.y*=k; v.co.z=0.22+(v.co.z-0.22)*k
bpy.ops.object.modifier_add(type='BOOLEAN'); bpy.ops.mesh.primitive_cube_add(size=1,location=(1.35,0,0.2)); cut=bpy.context.object; cut.scale=(1.2,2,2)
f.modifiers[0].object=cut; bpy.context.view_layer.objects.active=f; bpy.ops.object.modifier_apply(modifier=f.modifiers[0].name); bpy.data.objects.remove(cut)
obj_color(f,(0.72,0.62,0.85))
# 切り口（桃色）
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1,depth=0.01,location=(0.751,0,0.22),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.scale=(0.235,0.47,1); obj_color(c,(0.98,0.75,0.75))
# 尾
PURPLE=(0.72,0.62,0.85)
def fin(pts,col=PURPLE):
    me=bpy.data.meshes.new('fin'); me.from_pydata([Vector(p) for p in pts],[],[list(range(len(pts)))]); me.update()
    o=bpy.data.objects.new('fin',me); S.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=0.03; obj_color(o,col); return o
# 二股の尾びれ（横から見るとV字、板に寝かせた魚なのでXY平面に広がる）
fin([(-1.25,0,0.24),(-1.85,0.42,0.24),(-1.7,0.05,0.24),(-1.7,-0.05,0.24),(-1.85,-0.42,0.24)])
# 背びれ（奥側）と腹びれ・しりびれ（手前）
fin([(-0.6,0.42,0.26),(-0.2,0.75,0.26),(0.35,0.56,0.26),(0.45,0.5,0.26)])
fin([(-0.75,-0.36,0.24),(-0.55,-0.6,0.24),(-0.3,-0.45,0.24)])
fin([(0.15,-0.5,0.24),(0.3,-0.72,0.24),(0.5,-0.5,0.24)])
# 左手（白い猫の手）：背中を上から押さえる
def limb(p0,p1,r):
    p0=Vector(p0);p1=Vector(p1);d=p1-p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=d.length,location=(p0+p1)/2)
    o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); obj_color(o,(0.98,0.97,0.94)); return o
def paw(loc,sc):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc); p=bpy.context.object; p.scale=sc; obj_color(p,(0.98,0.97,0.94)); return p
paw((-0.1,0.2,0.48),(0.32,0.26,0.16))
limb((-0.1,0.25,0.5),(-0.3,1.6,2.2),0.2)
# 出刃：刃を寝かせ（板と平行）、刃先は尾(-X)、刃は奥（中骨側 +Y）、柄は右
def knife(x):
    col=bpy.data.collections.new('k'); S.collection.children.link(col)
    bpy.ops.mesh.primitive_cube_add(size=1); bl=bpy.context.object
    bl.scale=(1.3,0.42,0.025)
    me=bl.data
    for v in me.vertices:
        if v.co.x<0 and v.co.y>0: v.co.y-=0.0  # 峰
        if v.co.x<0: v.co.y=v.co.y*0.55-0.1 if v.co.y>0 else v.co.y  # 刃先を細く
    bl.location=(x,-0.05,0.14); obj_color(bl,(0.75,0.77,0.80))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07,depth=0.8,location=(x+1.05,-0.22,0.14),rotation=(0,math.pi/2,0)); h=bpy.context.object; obj_color(h,(0.70,0.52,0.32))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(x+1.1,-0.28,0.24)); p=bpy.context.object; p.scale=(0.3,0.2,0.18); obj_color(p,(0.98,0.97,0.94))
    limb((x+1.15,-0.3,0.25),(x+2.6,-1.6,1.4),0.17)
X=float(sys.argv[sys.argv.index('--')+1]); OUT=sys.argv[sys.argv.index('--')+2]
knife(X)
# カメラ：手前やや上から斜めに
bpy.ops.object.camera_add(location=(0.6,-3.6,4.4)); cam=bpy.context.object
d=Vector((0,0,0.2))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=36; S.camera=cam
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='FLAT'; S.display.shading.color_type='OBJECT'
S.display.shading.show_object_outline=True; S.display.shading.object_outline_color=(0.1,0.08,0.07)
S.display.shading.show_cavity=False
S.world=bpy.data.worlds.new('w'); S.world.color=(0.95,0.91,0.84); S.view_settings.view_transform='Standard'; S.display.shading.background_type='WORLD'; S.render.resolution_x=1536; S.render.resolution_y=1024; S.render.resolution_percentage=100
S.render.film_transparent=False; S.render.use_freestyle=True; S.render.line_thickness_mode='ABSOLUTE'; S.render.line_thickness=2.2; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
