import bpy
from collections import Counter
from itertools import product
import bmesh
cells=set(product(range(2),repeat=3))
faces={}; counts=Counter()
for x,y,z in sorted(cells):
    v=[(x+a,y+b,z+c) for a,b,c in [(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)]]
    for ids in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        f=tuple(v[i] for i in ids); key=tuple(sorted(f)); counts[key]+=1; faces[key]=f
shell=[faces[k] for k in counts if counts[k]==1]
verts=sorted(set(v for f in shell for v in f)); idx={v:i for i,v in enumerate(verts)}
polys=[tuple(idx[v] for v in f) for f in shell]
mesh=bpy.data.meshes.new('VoxelShell_Test'); mesh.from_pydata(verts,[],polys); mesh.update()
assert not mesh.validate(verbose=True), 'Blender repaired invalid geometry'
bm=bmesh.new(); bm.from_mesh(mesh)
assert (len(bm.verts),len(bm.edges),len(bm.faces))==(26,48,24)
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert all(len(f.verts)==4 for f in bm.faces)
assert abs(bm.calc_volume(signed=True)-8)<1e-6
bm.free()
obj=bpy.data.objects.new('VoxelShell_Test',mesh); bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj; obj.select_set(True)
print('PASS: 26 vertices, 48 edges, 24 quads, closed oriented shell, volume 8')