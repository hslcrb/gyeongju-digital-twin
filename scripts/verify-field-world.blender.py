"""Verify the actual active world, never an unused same-named data-block."""
import sys
import bpy

scene=bpy.context.scene
assert scene.unit_settings.system=='METRIC'
def named(data,name):
    matches=[x for x in data if x.name==name or x.name.startswith(name+'.')]
    assert len(matches)==1,(name,[x.name for x in matches])
    return matches[0]
def layer(name):return named(scene.collection.children,'City · '+name)
assert not layer('hwangnam-jjondeugi-sign').hide_render
kiosk=layer('najeong-camp-info-exterior-city')
assert kiosk.hide_render or kiosk.get('Certified road triangles',0)>0
paint=layer('terminal-crossing-paint')
if paint.get('Host match') not in {'City','Central'}:
    assert '--allow-withheld-paint' in sys.argv and paint.hide_render and paint.hide_viewport and 'exact road surface' in paint.get('Note','')
shop=named(layer('hwangridan-streetfronts').objects,'shop_hwangnam-jjondeugi')
parts=[o for o in shop.children if o.name.split('.')[0] in {'StoreSign','SignBacking_Steel','Icon_Chili'}]
assert len(parts)==3 and all(o.hide_render for o in parts),[(o.name,o.hide_render) for o in parts]
rest=[o for o in shop.children if o not in parts]
assert len(rest)==26 and all(not o.hide_render for o in rest)
assert any(o.type=='MESH' and 'EastRibbonPublicChevron' in o.name for o in layer('geunhwa-middle-exterior').objects)
if len(bpy.data.scenes)>1:assert scene.name.startswith('00')
assert not any(x.library for k in ('scenes','collections','objects','meshes','materials','images','worlds') for x in getattr(bpy.data,k))
print('reopened',len(bpy.data.scenes),sum(x.type=='MESH' for s in bpy.data.scenes for x in s.objects),sum(x.type=='MESH' for x in scene.objects),sum(bool(i.packed_file) for i in bpy.data.images))
