from model import *
import mitsuba as mi
mi.set_variant('scalar_rgb')
T=mi.ScalarTransform4f
def col(c):return dict(type='rgb',value=c)
scene={'type':'scene','integrator':{'type':'path','max_depth':5},
'sensor':dict(type='orthographic',to_world=T().look_at(origin=[47,-100,165],target=[0,0,6],up=[0,0,1])@T().scale(62),film=dict(type='hdrfilm',width=1440,height=1024)),
'env':dict(type='constant',radiance=col([.6]*3)),
'key':dict(type='rectangle',to_world=T().look_at(origin=[-100,-45,105],target=[0,0,0],up=[0,1,0])@T().scale(55),emitter=dict(type='area',radiance=col([4.5]*3)))}
def obj(n,a,c,x,y,z,flip=False):
    b=a.copy()
    if flip:b.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
    b.apply_translation([x,y,z]);f='/tmp/life4'+n+'.ply';b.export(f)
    scene[n]=dict(type='ply',filename=f,face_normals=True,bsdf=dict(type='diffuse',reflectance=col(c)))
obj('desk',box((500,500,1),(0,0,0)),[.61,.64,.65],0,0,-.5)
ink=[.026,.064,.075]
obj('front',shell,ink,-23,-9,17.8,True)
obj('base',lid,[.08,.15,.17],-23,-9,17.8,True)
obj('switch',cylinder(1.78,4,(0,-10,1)),[1,.26,.05],-23,-9,17.8,True)
obj('light',cylinder(1.55,3,(8,-10,1.4)),[.98,.88,.58],-23,-9,17.8,True)
obj('inside',shell,[.21,.36,.37],23,10,0)
mi.util.write_bitmap('preview.png',mi.render(mi.load_dict(scene),spp=64))
