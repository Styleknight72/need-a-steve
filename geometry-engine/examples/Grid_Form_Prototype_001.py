"""Grid Form Prototype 001. Run from Blender's Text Editor in Object Mode.

Put mesh, curve or surface objects in collection SGE_Forms, above Z=0.
Run to project a new quad grid downward onto the topmost visible form.
If SGE_Forms does not exist, creates a small demo with three overlapping forms.
Units below are meters (0.00005 m = 0.05 mm). Source objects remain intact.
Top-down projection cannot capture undercuts. Rerun creates another result.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COLLECTION = 'SGE_Forms'
GRID_WIDTH = 0.070
GRID_HEIGHT = 0.090
GRID_COLUMNS = 101
GRID_ROWS = 121
BASE_Z = 0.0
THICKNESS = 0.00005

def demo_forms(collection):
    # Simple sample relief, not an anatomically complete ear.
    samples = [((-0.012, 0.0, 0.004), (0.013, 0.035, 0.008)),
               ((0.010, 0.002, 0.003), (0.012, 0.028, 0.006)),
               ((0.0, -0.024, 0.003), (0.014, 0.012, 0.006))]
    for i, (loc, scale) in enumerate(samples, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
        obj = bpy.context.object
        obj.name = 'Demo_Form_%02d' % i
        obj.scale = scale
        for coll in list(obj.users_collection):
            coll.objects.unlink(obj)
        collection.objects.link(obj)

def create_grid_form():
    if bpy.context.mode != 'OBJECT':
        raise RuntimeError('Switch to Object Mode first.')
    if GRID_COLUMNS < 2 or GRID_ROWS < 2 or GRID_WIDTH <= 0 or GRID_HEIGHT <= 0:
        raise ValueError('Grid dimensions and resolution must be positive.')
    forms = bpy.data.collections.get(COLLECTION)
    if forms is None:
        forms = bpy.data.collections.new(COLLECTION)
        bpy.context.scene.collection.children.link(forms)
        demo_forms(forms)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bvh_list = []
    max_z = BASE_Z
    for obj in forms.all_objects:
        if obj.type not in {'MESH', 'CURVE', 'SURFACE', 'FONT'}:
            continue
        ev = obj.evaluated_get(depsgraph)
        mesh = ev.to_mesh()
        try:
            vs = [ev.matrix_world @ v.co for v in mesh.vertices]
            faces = [tuple(p.vertices) for p in mesh.polygons]
            if vs and faces:
                bvh_list.append(BVHTree.FromPolygons(vs, faces))
                max_z = max(max_z, max(v.z for v in vs))
        finally:
            ev.to_mesh_clear()
    if not bvh_list:
        raise ValueError('SGE_Forms has no usable faces. Give curves depth or convert them to a mesh.')
    origin_z = max_z + max(GRID_WIDTH, GRID_HEIGHT) * 0.1
    ray_distance = origin_z - BASE_Z
    vertices = []
    hits = 0
    for row in range(GRID_ROWS):
        y = GRID_HEIGHT * (row / (GRID_ROWS - 1) - 0.5)
        for col in range(GRID_COLUMNS):
            x = GRID_WIDTH * (col / (GRID_COLUMNS - 1) - 0.5)
            origin = Vector((x, y, origin_z))
            closest = None
            for bvh in bvh_list:
                hit, _, _, distance = bvh.ray_cast(origin, Vector((0, 0, -1)), ray_distance)
                if hit is not None and (closest is None or distance < closest):
                    closest = distance
            z = origin_z - closest if closest is not None else BASE_Z
            if closest is not None:
                hits += 1
            vertices.append((x, y, z))
    faces = []
    for row in range(GRID_ROWS - 1):
        for col in range(GRID_COLUMNS - 1):
            a = row * GRID_COLUMNS + col
            faces.append((a, a + 1, a + 1 + GRID_COLUMNS, a + GRID_COLUMNS))
    mesh = bpy.data.meshes.new('Grid_Form_Surface')
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    result = bpy.data.objects.new('Grid_Form_Result', mesh)
    bpy.context.scene.collection.objects.link(result)
    for poly in mesh.polygons:
        poly.use_smooth = True
    solid = result.modifiers.new('Thickness_0.05mm', 'SOLIDIFY')
    solid.thickness = THICKNESS
    solid.offset = -1.0
    result['source_collection'] = COLLECTION
    result['hit_vertices'] = hits
    result['note'] = 'Top-down projection; source forms are preserved.'
    bpy.ops.object.select_all(action='DESELECT')
    result.select_set(True)
    bpy.context.view_layer.objects.active = result
    print('GRID_FORM_RESULT vertices=%d quads=%d hits=%d zmax=%.8f' % (len(vertices), len(faces), hits, max(v[2] for v in vertices)))
    return result

if __name__ == '__main__':
    create_grid_form()