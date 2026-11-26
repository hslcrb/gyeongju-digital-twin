"""Create eight families of twelve editable Blender weather worlds and sample renders."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent.parent
arg=argparse.ArgumentParser(description=__doc__)
arg.add_argument("output",type=Path)
arg.add_argument("--render",action="store_true")
arg.add_argument("--families",nargs="+")
args=arg.parse_args(sys.argv[sys.argv.index("--")+1:])
out=args.output.resolve()
out.mkdir(exist_ok=True,parents=True)
data=json.loads((root/"src/gyeongju-sky-presets.json").read_text())

bpy.ops.wm.read_factory_settings(use_empty=True)
camera=bpy.data.objects.new("Panorama observation · 경주",bpy.data.cameras.new("Horizon 19 mm"))
camera.rotation_euler=Vector((.16,1,.30)).to_track_quat("-Z","Y").to_euler()
camera.data.lens=19
paint={
    "clear":"kloofendal_43d_clear_puresky.jpg",
    "scattered":"hwangridan-day.jpg",
    "overcast":"kloofendal_overcast_puresky.jpg",
    "night":"hwangridan-night.jpg",
}
loaded={}
for key,filename in paint.items():
    image=bpy.data.images.load(str(root/"assets/sky"/filename),check_existing=True)
    image.pack()
    loaded[key]=image
tints={"clear":(.71,.77,.88,1),"scattered":(.67,.72,.80,1),
       "overcast":(.64,.67,.71,1),"fog":(.74,.75,.74,1),
       "rain":(.39,.45,.54,1),"snow":(.67,.72,.80,1),
       "golden":(.79,.38,.24,1),"night":(.015,.024,.063,1)}

def new_world(key,row):
    world=bpy.data.worlds.new(row["id"]);world.use_nodes=True
    world["family"]=key
    for name,value in row.items():world[name]=value
    tree=world.node_tree
    tree.nodes.clear()
    n,l=tree.nodes.new,tree.links.new
    out=n("ShaderNodeOutputWorld")
    bg=n("ShaderNodeBackground")
    bg.location=(710,60);out.location=(930,60)
    bg.inputs["Strength"].default_value=1.
    l(bg.outputs[0],out.inputs["Surface"])
    sky=n("ShaderNodeTexSky");sky.sky_type="NISHITA"
    sky.location=(-730,300);sky.sun_elevation=math.radians(max(-5.9,row["alt"]))
    sky.sun_rotation=math.pi*.53
    sky.sun_disc=key in {"clear","scattered","golden"}
    sky.sun_size=math.radians(.67)
    sky.altitude=.04663
    sky.air_density=1+row["haze"]*.10;sky.dust_density=.31+row["haze"]*1.5
    sky.ozone_density=1.
    tint=n("ShaderNodeMixRGB");tint.blend_type="MIX";tint.location=(260,105)
    tint.inputs[0].default_value=(.97 if key=="night" else row["haze"]*.66+row["warm"]*.14)
    color=tints[key]
    batch=int(row["id"].split("-")[-1])-1
    if key=="clear":
        # Visible pale coastal, turquoise, and cool blue clear-day subfamilies.
        color=((.29,.56,.85,1),(.51,.71,.88,1),(.43,.65,.83,1))[batch%3]
        tint.inputs[0].default_value=.27+row["haze"]*.70
    if key=="golden":
        # Twelve separate sun elevations + gas/aerosol conditions, with three
        # contiguous optical families from blush to copper to warm ivory.
        color=((.89,.36,.25,1),(.96,.48,.20,1),(.70,.30,.31,1))[batch%3]
        tint.inputs[0].default_value=.25+row["warm"]*.34
    tint.inputs[2].default_value=color
    photo=n("ShaderNodeTexEnvironment");photo.image=loaded[row["photo"]];photo.location=(-730,-96)
    vec=n("ShaderNodeTexCoord");vec.location=(-1240,-200)
    rotate=n("ShaderNodeVectorRotate");rotate.rotation_type="AXIS_ANGLE"
    rotate.inputs["Axis"].default_value=(0,0,1);rotate.inputs["Angle"].default_value=row["bearing"]*math.tau
    rotate.location=(-1000,-166)
    outward=n("ShaderNodeVectorMath");outward.operation="SCALE"
    outward.inputs[3].default_value=-1
    l(vec.outputs["Normal"],outward.inputs[0])
    l(outward.outputs[0],rotate.inputs["Vector"]);l(rotate.outputs[0],photo.inputs["Vector"])
    photo_mix=n("ShaderNodeMixRGB");photo_mix.location=(-210,32)
    photo_mix.inputs[0].default_value=.05+row["cloud"]*.79
    l(sky.outputs["Color"],photo_mix.inputs[1]);l(photo.outputs["Color"],photo_mix.inputs[2])
    l(photo_mix.outputs[0],tint.inputs[1]);l(tint.outputs[0],bg.inputs["Color"])
    bg.inputs["Strength"].default_value=.25 if key=="night" else .56 if key=="rain" else .62 if key=="golden" else .79
    return world

scenes={}
for key,rows in data.items():
    for row in rows:
        scene=bpy.data.scenes.new(row["id"])
        scene.world=new_world(key,row)
        scene.collection.objects.link(camera);scene.camera=camera
        scene["preview"]="Preset authored using Nishita scattering and CC0 panoramic sky; web selects matching style according to forecast."
        scene.render.engine="CYCLES"
        scene.cycles.samples=4
        scene.cycles.use_denoising=False
        scene.render.resolution_x=320;scene.render.resolution_y=168
        scene.render.image_settings.file_format="JPEG"
        scene.render.image_settings.quality=85
        scenes[row["id"]]=scene
base=bpy.context.window.scene
bpy.context.window.scene=scenes["clear-06"]
bpy.data.scenes.remove(base)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"gyeongju-weather-worlds.blend"),compress=True)
if args.render:
    for name,scene in scenes.items():
        if args.families and name.rsplit("-",1)[0] not in args.families:continue
        bpy.context.window.scene=scene
        scene.render.filepath=str(out/(name+".jpg"))
        bpy.ops.render.render(write_still=True)
