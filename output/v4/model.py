from pathlib import Path
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent

def box(s,c):
    m=trimesh.creation.box(extents=s); m.apply_translation(c); return m

def cylinder(r,h,c,n=64):
    m=trimesh.creation.cylinder(radius=r,height=h,sections=n); m.apply_translation(c); return m

def union(m): return trimesh.boolean.union(m,engine='manifold')
def diff(m, cuts): return trimesh.boolean.difference([m,*cuts],engine='manifold')
def rounded(w,l,r,h,z):
    return union([box((w-2*r,l,h),(0,0,z)),box((w,l-2*r,h),(0,0,z)),*[cylinder(r,h,(x,y,z)) for x in (-w/2+r,w/2-r) for y in (-l/2+r,l/2-r)]])

# All parts export face down, mm. Flip lid about X to assemble.
def slot(w,l,r,h,x,y,z):
    a=rounded(w,l,r,h,z);a.apply_translation([x,y,0]);return a
posts=[(x,y) for x in (-13.8,13.8) for y in (-19.8,19.8)]
rim=diff(rounded(36,50,6,16,8),[rounded(32.4,46.4,4.2,15,9.3)])
loop=diff(slot(17,9,4,4,0,-26,2),[slot(10,3.4,1.6,6,0,-26.9,2)])
shell=union([rim,loop,*[cylinder(2.7,16,(x,y,8)) for x,y in posts],
 *[box((2.3,8,5.5),(x,19.4,2.75)) for x in (-9.65,9.65)],
 *[box((1.3,17,7.7),(x,13,3.85)) for x in (-9.85,9.85)],
 *[box((1.3,8,4.6),(x,-10,2.3)) for x in (-3.95,3.95)],
 box((7,1.3,4.6),(0,-13.95,2.3))])
shell=diff(shell,[box((12.4,7,5.6),(0,25,4.9)),
 cylinder(2,5,(0,-10,1)),cylinder(1.75,5,(8,-10,1)),
 *[slot(1.4,h,.67,5,x,5,1) for x,h in zip([-6,-3,0,3,6],[3,6,9,6,3])],
 *[cylinder(.85,7,(x,y,13.2)) for x,y in posts]])
lid=union([rounded(36,50,6,1.8,.9),
 *[box((1.4,24,3.3),(x,0,1.65)) for x in (-12.8,12.8)],
 *[box((13,1.4,3.3),(0,y,1.65)) for y in (-18.3,18.3)]])
lid=diff(lid,[cylinder(1.15,5,(x,y,2)) for x,y in posts])
for name,m in [('shell',shell),('lid',lid)]:
    m.export(HERE/(name+'.stl'))
    a=trimesh.load_mesh(HERE/(name+'.stl'))
    assert a.is_volume and len(a.split())==1 and abs(a.bounds[0,2])<.001
    print(name,a.extents,'mm',round(a.volume/1000,2),'cm3')
lid.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
lid.apply_translation([0,0,17.8])
tests={'pack':box((23,34,6.5),(0,0,12.45)),'pcb':box((17.8,21,1.6),(0,12.5,6.3)),
'button':box((6,6,4.3),(0,-10,3.95)),'plug':box((10.4,9,4),(0,26,4.9)),
'light':cylinder(1.5,6,(8,-10,3)),'stem':cylinder(1.75,3,(0,-10,.2))}
for k,a in tests.items():
    for b in (shell,lid):
        v=abs(trimesh.boolean.intersection([a,b],engine='manifold').volume)
        assert v<.001,(k,v)
    print('Clear of both printed parts:',k)
