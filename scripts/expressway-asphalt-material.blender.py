"""Native visible asphalt grain paired with the app's world-anchored aggregate."""
def install_expressway_asphalt(material, metres_per_blender_unit=1):
    if not material.name.startswith(('Expressway rough asphalt','Expressway bridge asphalt','Expressway asphalt shoulders'))             or material.get('VehicleAtlasAggregate'):return False
    material.use_nodes=True
    nodes=material.node_tree.nodes
    link=material.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    if not bs or bs.inputs['Base Color'].is_linked:return False
    base=tuple(bs.inputs['Base Color'].default_value)
    geom=nodes.new('ShaderNodeNewGeometry')
    mr=nodes.new('ShaderNodeVectorMath');mr.operation='SCALE';mr.inputs['Scale'].default_value=metres_per_blender_unit
    link(geom.outputs['Position'],mr.inputs[0])
    factors=[]
    for label,size,power in [('asphalt broad aggregate',.61,.10),('asphalt fine aggregate',14,.17)]:
        tex=nodes.new('ShaderNodeTexNoise');tex.label=label;tex.inputs['Scale'].default_value=size;tex.inputs['Detail'].default_value=1.4
        link(mr.outputs['Vector'],tex.inputs['Vector'])
        amp=nodes.new('ShaderNodeMapRange')
        link(tex.outputs['Fac'],amp.inputs['Value'])
        amp.inputs['To Min'].default_value=1-power*.5; amp.inputs['To Max'].default_value=1+power*.5
        factors.append((amp.outputs['Result'],tex))
    multiply=nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY'
    link(factors[0][0],multiply.inputs[0]);link(factors[1][0],multiply.inputs[1])
    col=nodes.new('ShaderNodeMixRGB');col.blend_type='MULTIPLY';col.inputs[0].default_value=1
    col.inputs[1].default_value=base;link(multiply.outputs[0],col.inputs[2])
    link(col.outputs[0],bs.inputs['Base Color'])
    rough=nodes.new('ShaderNodeMapRange')
    r=bs.inputs['Roughness'].default_value
    rough.inputs['To Min'].default_value=max(0.,r-.025);rough.inputs['To Max'].default_value=min(1.,r+.025)
    link(factors[1][1].outputs['Fac'],rough.inputs['Value']);link(rough.outputs['Result'],bs.inputs['Roughness'])
    material['VehicleAtlasAggregate']=True
    return True
