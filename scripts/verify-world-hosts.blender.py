"""Verify two reopened city assemblies: host layers absent, and present."""
import bpy
from pathlib import Path
import sys

without, complete = map(Path, sys.argv[sys.argv.index('--') + 1:])
def layer(name):
    return bpy.data.collections['City · '+name]
def visible_roles(has_hosts):
    assert bpy.context.scene.unit_settings.system=='METRIC'
    assert layer('gyeongju') and not layer('gyeongju').hide_render
    assert not bpy.data.libraries, 'world must not depend on external Blender libraries'
    for name,host in [
        ('ryomi-hanok-front','city-detail'),('hwangnam-sand-storefront','city-detail'),
        ('cheoksa-north-rock','gampo'),('gampo-south-breakwater-lighthouse-city','gampo'),
        ('misil-cafe-frontage','city-detail'),('gampo-yongoreum-plaza','gampo'),
    ]:
        c=layer(name)
        assert any(o.type=='MESH' for o in c.objects),name
        assert c.hide_viewport == (not has_hosts),name
        assert c.hide_render == (not has_hosts),name
        assert c.get('Missing host layer')==(None if has_hosts else host),name
    education=layer('education-exteriors')
    for name in ['Education_geunhwa-girls-middle','Education_hwangseong-elementary','Education_bulguk-kindergarten']:
        assert education.objects[name].hide_render == has_hosts, name
    assert layer('hwangridan-streetfronts').objects['shop_premium-dance-studio'].hide_render == has_hosts
    for name in ['wonseong-tomb','songhwa-library-exterior-city']:
        assert not layer(name).hide_render
    print('hosts present:',has_hosts,'city meshes:',sum(o.type=='MESH' for o in bpy.context.scene.objects))
for path,state in [(without,False),(complete,True)]:
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    visible_roles(state)
