"""Adapt a verified original Mugunghwaho .blend and the original Korail SVG."""
from argparse import ArgumentParser
import hashlib
from pathlib import Path
import sys
import tempfile
import xml.etree.ElementTree as ET

import bpy
from io_curve_svg import import_svg
from mathutils import Matrix

STOCK_SHA = 'bacee08d79ab3e2dc038bdb2920ea685a7222a8e'
SVG_SHA = '60ed896f749f9470c108ce0da8714544da3955c0'
NS = '{http://www.w3.org/2000/svg}'
ET.register_namespace('', NS[1:-1])
CLR = '102849'

def verify_git_blob(path, expected):
    content = path.read_bytes()
    sha = hashlib.sha1(f'blob {len(content)}\0'.encode() + content).hexdigest()
    if sha != expected:
        raise ValueError(f'{path.name}: expected pinned Git blob {expected}, got {sha}')

def srgb_to_linear(x):
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

def create_material():
    color = tuple(srgb_to_linear(int(CLR[i:i + 2], 16) / 255) for i in (0, 2, 4))
    mat = bpy.data.materials.new('KorailLogo_SolidNavy_102849')
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = .44
    return mat

def vector_triangles(svg):
    # The input SVG’s two gradient paths already equal their clipping silhouettes.
    # Keep all three actual display paths and their transforms, not the defs duplicates.
    original = ET.parse(svg).getroot()
    flat = ET.Element(NS+'svg', attrib=original.attrib)
    defs = original.find(NS+'defs')
    for display in list(original):
        if display.tag == NS+'path':
            parent = flat
            path = display
        elif display.tag == NS+'g':
            parent = ET.SubElement(flat, NS+'g', transform=display.attrib['transform'])
            path = display.find(NS+'path')
            clip_id = display.attrib['clip-path'][5:-1]
            clip = defs.find(f"{NS}clipPath[@id='{clip_id}']/{NS}path")
            if ' '.join(clip.attrib['d'].split()) != ' '.join(path.attrib['d'].split()):
                raise ValueError('Clip differs from visible path; explicit SVG clipping required')
        else:
            continue
        attrib = {key:path.attrib[key] for key in ('d','transform') if key in path.attrib}
        ET.SubElement(parent, NS+'path', {**attrib, 'style':'fill:#102849;stroke:none'})
    before = set(bpy.data.objects)
    with tempfile.TemporaryDirectory(prefix='draken-logo-') as folder:
        simple = Path(folder)/'flat.svg'
        ET.ElementTree(flat).write(simple, encoding='utf-8')
        import_svg.load(None, bpy.context, filepath=str(simple))
    curves = sorted(set(bpy.data.objects) - before, key=lambda o:o.name)
    if len(curves) != 3:
        raise ValueError(f'Expected three imported vector paths, got {len(curves)}')
    result = []
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    for obj in curves:
        obj.data.resolution_u = 20
    bpy.context.view_layer.update()
    for obj in curves:
        view = obj.evaluated_get(graph)
        mesh = view.to_mesh()
        mesh.calc_loop_triangles()
        xy = [(view.matrix_world @ v.co)[:2] for v in mesh.vertices]
        result.extend(tuple(tuple(xy[i]) for i in tri.vertices) for tri in mesh.loop_triangles if tri.area > 1e-16)
        view.to_mesh_clear()
        bpy.data.objects.remove(obj, do_unlink=True)
    return result

def badge(collection, parent, side, tris, bounds, material, vehicle):
    # Q: place the name on the original flat enamel rather than above the windows.
    # 원형 벡터의 비율은 그대로 두고 원본 설계의 도색 띠 경계 안쪽에 놓는다.
    lo, hi, bottom, top = bounds
    size, height = (2.15, 2.18) if vehicle=='Locomotive' else (1.72, 1.84)
    center = ((hi+lo)*.5, (top+bottom)*.5)
    scale = size/(hi-lo)
    def place(x,y):
        z=height+(y-center[1])*scale
        # The coach belt shares the exact end points of the upstream shell loft.
        skin=1.49 if vehicle=='Locomotive' else 1.535-(z-1.566)*.002/(2.131-1.566)
        return (side*(skin+.006), side*(x-center[0])*scale, z)
    points, faces, index, boundary = [], [], {}, {}
    for tri in tris:
        row=[]
        for point in tri:
            key=tuple(round(v,10) for v in point)
            if key not in index:
                index[key]=len(points)
                points.append(place(*key))
            row.append(index[key])
        if len(set(row))!=3: continue
        a,b,c=(points[i] for i in row)
        if side*((b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]))<0:
            row.reverse()
        faces.append(tuple(row))
        for u,v in zip(row,row[1:]+row[:1]):
            if (v,u) in boundary:
                del boundary[v,u]
            else:
                boundary[u,v]=None
    count=len(points)
    if not boundary or len(faces)<120:
        raise ValueError('Incomplete emblem triangulation')
    points.extend((x-side*.005,y,z) for x,y,z in points[:count])
    faces += [tuple(i+count for i in reversed(row)) for row in faces]
    faces += [(v,u,u+count,v+count) for u,v in boundary]
    name=f'KorailNavyBadge_{vehicle}_{"L" if side < 0 else "R"}'
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],faces)
    mesh.validate()
    mesh.update()
    mesh.materials.append(material)
    obj=bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    obj.parent=parent

parser=ArgumentParser(description=__doc__)
parser.add_argument('--stock',type=Path,required=True)
parser.add_argument('--svg',type=Path,required=True)
parser.add_argument('--out',type=Path,required=True)
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
a.out.mkdir(parents=True,exist_ok=True)
verify_git_blob(a.stock,STOCK_SHA)
verify_git_blob(a.svg,SVG_SHA)
bpy.ops.wm.open_mainfile(filepath=str(a.stock.resolve()))
source=bpy.context.scene
source.collection.children.unlink(bpy.data.collections['Studio'])
source.camera=None
tris=vector_triangles(a.svg.resolve())
points=[q for t in tris for q in t]
bounds=(min(p[0] for p in points),max(p[0] for p in points),min(p[1] for p in points),max(p[1] for p in points))
mat=create_material()
roots={}
for title,subtract in [('Locomotive',0),('Coach',5)]:
    source_collection=bpy.data.collections[title]
    old=tuple(source_collection.objects)
    root=bpy.data.objects.new('Draken'+title,None)
    source_collection.objects.link(root)
    roots[title]=root
    for obj in old:
        if obj.parent is None:
            obj.matrix_world=Matrix.Translation((-subtract,0,0))@obj.matrix_world
            obj.parent=root
    for side in (-1,1):
        badge(source_collection,root,side,tris,bounds,mat,title)
    source_collection['pinned Git blob']=STOCK_SHA
    source_collection['asset axes']='Blender +Z up, -Y forward, metres; glTF +Y up, +Z forward'
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for title,root in roots.items():
    for obj in [root,*root.children_recursive]:
        obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((a.out/'draken-mugunghwaho-raw.glb').resolve()),export_format='GLB',use_selection=True,export_lights=False,export_cameras=False)
roots['Coach'].location.x=5
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/'draken-mugunghwaho.blend').resolve()),compress=True)
print(f'Korail SVG: {len(tris)} source fill triangles, one dark navy physical badge on both sides of each vehicle')
