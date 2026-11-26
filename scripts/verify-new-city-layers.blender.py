"""Blender reopen test of the latest four actual public and natural layer states."""
import bpy
s=bpy.context.scene
assert s.unit_settings.system=='METRIC'

def layer(name):
    wanted='City · '+name
    found=[c for c in s.collection.children if c.name==wanted or c.name.startswith(wanted+'.')]
    assert len(found)==1,(name,[c.name for c in found])
    return found[0]

def has_mesh(c,marker=''):
    return [o for o in c.all_objects if o.type=='MESH' and marker in o.name]

assert len(has_mesh(layer('bulguk-kindergarten-exterior'),'Historic_SW_Curved'))==5
museum=layer('wooyang-museum-exterior')
assert not museum.hide_render and len(has_mesh(museum))>=10
assert layer('cheonbuk-community-exterior-city').hide_render,'Partial 39-layer specimen has no complete road certificate'

ridge=layer('toham-woody-slope')
near=[o for o in ridge.all_objects if o.name.startswith('TohamCoverNear_')]
far=[o for o in ridge.all_objects if o.name.startswith('TohamCoverFar_')]
assert near and far and not ridge.hide_render
assert all(not o.hide_render for o in near),'near contains hidden plants'
assert all(o.hide_render and all(k.hide_render for k in o.children_recursive) for o in far),'duplicate low-detail vegetation still renders'
print('Current native city:',len(s.collection.children),'collections;',len(near),'near and',len(far),'far forest nodes; 5 kindergarten additions, museum visible, uncertified Cheonbuk withheld.')
