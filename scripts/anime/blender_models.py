# 三枚おろし用のBlenderモデル（魚・猫の手・出刃・まな板）。exec して使う
import bpy, math
from mathutils import Vector
PURPLE=(0.70,0.60,0.86); PINK=(0.99,0.78,0.76); WHITE=(0.99,0.98,0.95); STEEL=(0.80,0.82,0.85); WOOD=(0.76,0.56,0.36); BOARD=(0.95,0.82,0.62); BONE=(0.98,0.96,0.92); FINC=(0.78,0.68,0.90)
def col(o,c):
    o.color=(*c,1); m=bpy.data.materials.new('m'); m.diffuse_color=(*c,1); o.data.materials.append(m)
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
def mesh(name,verts,faces,c):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); col(o,c); smooth(o); return o
def loft(prof, nx=60, nr=28, z0=0.22, color=PURPLE, x0=-1.3, x1=1.35, clip=None, half=None):
    """prof(t)->(w,h) t=0尾 1頭。断面は上が丸く下が少し平らな楕円"""
    V=[];F=[]
    xs=[x0+(x1-x0)*i/nx for i in range(nx+1)]
    if clip is not None: xs=[x for x in xs if x<=clip]+[clip]
    for x in xs:
        t=(x-x0)/(x1-x0); w,h=prof(t)
        for j in range(nr):
            a=2*math.pi*j/nr; y=w*math.cos(a); zz=h*math.sin(a)*(1.0 if math.sin(a)>0 else 0.7)
            if half=='top' and zz<0: zz=0.0
            if half=='bottom' and zz>0: zz=0.0
            V.append((x,y,z0+zz))
    n=len(xs)
    for i in range(n-1):
        for j in range(nr):
            a=i*nr+j; b=i*nr+(j+1)%nr; F.append((a,b,b+nr,a+nr))
    V.append((xs[0],0,z0)); V.append((xs[-1],0,z0)); c0=len(V)-2; c1=len(V)-1
    for j in range(nr): F.append((c0,(j+1)%nr,j)); F.append((c1,(n-1)*nr+j,(n-1)*nr+(j+1)%nr))
    return mesh('fish',V,F,color)
def fish_prof(t):
    # 尾の付け根は細く、胴の中ほどが太く、頭に向かってなだらかに
    w=0.06+0.52*math.sin(math.pi*min(1,max(0,(t*0.95+0.02))))**0.9
    if t>0.8: w*=1-0.45*((t-0.8)/0.2)**2
    return w, w*0.42
def fin2d(pts,z,c=FINC,th=0.02):
    o=mesh('fin',[(x,y,z) for x,y in pts],[list(range(len(pts)))],c)
    o.modifiers.new('s','SOLIDIFY').thickness=th; return o
def curve_pts(ctrl,n=16):
    # 折れ線をなめらかに（Chaikin）
    p=ctrl
    for _ in range(3):
        q=[p[0]]
        for a,b in zip(p,p[1:]): q+= [(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        q.append(p[-1]); p=q
    return p
def fish(state='whole', z=0.22, back_front=False):
    """state: whole/body(頭なし)/bottom(下身)/top(上身)。尾は -X、頭は +X。back_front で背を手前に"""
    clip={'whole':None,'body':0.78,'bottom':0.78,'top':0.78}[state]
    half={'bottom':'bottom','top':'top'}.get(state)
    f=loft(fish_prof,clip=clip,half=half,z0=z,color=PINK if state=='bottom' else PURPLE)
    s=-1 if back_front else 1
    tail=curve_pts([(-1.22,0),(-1.55,0.18*s),(-1.85,0.48*s),(-1.72,0.12*s),(-1.62,0),(-1.72,-0.12*s),(-1.85,-0.48*s),(-1.55,-0.18*s),(-1.22,0)])
    fin2d(tail,z+0.02)
    if state in('whole','body','top'):
        fin2d(curve_pts([(-0.75,0.30*s),(-0.45,0.85*s),(0.0,0.92*s),(0.4,0.70*s),(0.5,0.46*s)]),z-0.04)
    fin2d(curve_pts([(-0.85,-0.2*s),(-0.72,-0.62*s),(-0.42,-0.58*s),(-0.35,-0.3*s)]),z-0.06)
    fin2d(curve_pts([(0.1,-0.4*s),(0.22,-0.82*s),(0.48,-0.76*s),(0.5,-0.4*s)]),z-0.06)
    if state=='whole':
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=(1.08,-0.16,z+0.14)); e=bpy.context.object; e.scale=(0.05,0.05,0.04); col(e,(0.15,0.13,0.18))
        fin2d(curve_pts([(0.85,-0.3),(0.68,-0.5),(0.62,-0.3)]),z+0.12)
    if clip is not None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1,depth=0.01,location=(clip+0.004,0,z-0.02),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.scale=(0.2,0.5,1); col(c,PINK)
    if state=='bottom':
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025,depth=2.0,location=(-0.25,0,z+0.005),rotation=(0,math.pi/2,0)); col(bpy.context.object,BONE)
    return f
def cat_arm(p_paw, p_out, r=0.2, toes=True, rot_z=0.0):
    """白い猫の腕：p_out(画面外)から p_paw(手先)へ。手先は丸く、指のふくらみ3つ"""
    p0=Vector(p_out); p1=Vector(p_paw); d=(p1-p0)
    n=24; V=[];F=[]; L=d.length; ax=d.normalized()
    up=Vector((0,0,1)) if abs(ax.z)<0.9 else Vector((0,1,0))
    u=ax.cross(up).normalized(); v=ax.cross(u).normalized()
    rings=14
    for i in range(rings+1):
        t=i/rings; rr=r*(1.0-0.12*t)
        c=p0+d*t
        for j in range(n):
            a=2*math.pi*j/n; V.append(tuple(c+u*math.cos(a)*rr+v*math.sin(a)*rr))
    for i in range(rings):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; F.append((a,b,b+n,a+n))
    arm=mesh('arm',V,F,WHITE)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=p1); h=bpy.context.object; h.scale=(r*1.35,r*1.25,r*0.85); col(h,WHITE)
    if toes:
        side=u
        for k in (-1,0,1):
            q=p1+ax*r*1.05+side*k*r*0.55
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=q); t=bpy.context.object; t.scale=(r*0.42,r*0.4,r*0.38); col(t,WHITE)
    return arm
def deba(tip, yaw=0, pitch=0, roll=0, L=1.6, with_hand=True, hand_out=(1.4,-1.1,1.6)):
    """出刃。ローカル：刃先が原点、刃は -Z（刃）／+Z（峰）、柄は +X。"""
    e=bpy.data.objects.new('knife',None); bpy.context.scene.collection.objects.link(e)
    prof=curve_pts([(0,0),(0.25*L,-0.10),(0.7*L,-0.17),(L,-0.18),(L,0.20),(0.55*L,0.17),(0.1*L,0.06),(0,0)])
    o=mesh('blade',[(x,0,z) for x,z in prof],[list(range(len(prof)))],STEEL); o.modifiers.new('s','SOLIDIFY').thickness=0.03; o.parent=e
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.075,depth=0.1,location=(L+0.05,0,0.04),rotation=(0,math.pi/2,0)); k=bpy.context.object; col(k,(0.35,0.3,0.28)); k.parent=e
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.08,depth=0.75,location=(L+0.47,0,0.04),rotation=(0,math.pi/2,0)); h=bpy.context.object; col(h,WOOD); h.scale=(1,0.85,1); h.parent=e
    e.location=tip; e.rotation_euler=(math.radians(roll),math.radians(pitch),math.radians(yaw))
    bpy.context.view_layer.update()
    if with_hand:
        g=e.matrix_world @ Vector((L+0.45,0,0.2))
        cat_arm(tuple(g), tuple(g+Vector(hand_out)), r=0.17, toes=False)
    return e
def board():
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0.1,0,-0.08)); b=bpy.context.object; b.scale=(5.2,3.0,0.16); col(b,BOARD)
    m=b.modifiers.new('bv','BEVEL'); m.width=0.08; m.segments=4
def setup(S, res=(1536,1024), pct=50, shadow=False):
    S.render.engine='BLENDER_WORKBENCH'; d=S.display.shading
    d.light='STUDIO' if shadow else 'FLAT'; d.color_type='OBJECT'
    d.show_shadows=shadow; d.shadow_intensity=0.35
    d.show_object_outline=False
    S.world=bpy.data.worlds.new('w'); S.world.color=(0.86,0.91,0.95); S.view_settings.view_transform='Standard'; d.background_type='WORLD'
    S.render.resolution_x,S.render.resolution_y=res; S.render.resolution_percentage=pct
def camera(S,loc=(0.6,-3.4,4.3),target=(0.15,0.1,0.2),lens=34):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object
    c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; S.camera=c
