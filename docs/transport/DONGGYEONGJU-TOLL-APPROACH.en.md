# East Gyeongju Toll Plaza: roadway and markings split across the slope

[Source](DONGGYEONGJU-TOLL-APPROACH.ko.md) · English · [日本語](DONGGYEONGJU-TOLL-APPROACH.ja.md)

We reopened the user’s East Gyeongju Toll Plaza viewpoint in the actual production build. Asphalt below the front led into a different slope from the plaza, several lines competed at the center, and the access road came in and out of the ground to one side. Raising polygons or changing AA would not address the cause.

| Previous production geometry | Grounded and composed as one surface |
| --- | --- |
| ![Original approach, overlapping plaza and broken paint](../renders/dong-toll-approach-before.jpg) | ![New approach, connected plaza and consistent approach edges](../renders/dong-toll-approach-after.jpg) |

## What overlapped

- The original fixed-width plaza sampled the coarse 250 m display DSM directly. Roof and booths shared the OSM position, but grades and width were not adjusted separately.
- Southeast regional pavement, Expressway 65 ramps and markings, and the plaza floor rendered in the same location. Heights, widths and lanes differed, so competing edges and stripes alternated at a distance.
- The old plaza survived the first fix: GLTFLoader replaced spaces with underscores and unnamed children rendered the multi-material ramps. Tracing decoded parents and children identified the exact original pavement and markings. The canopy, booth layout and Donghae Expressway mainline and bridges remained. Only pillar and booth foundations that floated or sank at old elevations were fitted to the new plaza.
- Formula-only boundary checks missed about 10 cm at the actual compressed DSM seam, along with forest surface shading differences. Later versions join the original GLB using its actual triangles and vertex colors. The updated DSM inherits the forest shader; tree roots in soil beside pavement sample the corrected mesh. Near/far tree IDs and positions remain.

## Build and safeguards

East Gyeongju’s OSM ramps [389527422](https://www.openstreetmap.org/way/389527422) and [550097604](https://www.openstreetmap.org/way/550097604), [short connection](https://www.openstreetmap.org/way/1010955825), and [two service-road branches](https://www.openstreetmap.org/way/1010955826) share one coordinate system. The [underground service link](https://www.openstreetmap.org/way/1010955828) is not an above-ground road. Road linework © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright). Terrain uses the existing DSM and relative relief from [Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM).

Blender joins the two ramps and plaza into one true surface with sides and bottom. The old rectangle and estimated lanes are replaced. White edge lines indicate visual limits, not actual lane counts or traffic movements. The roof footprint, booth locations and shapes, and tops of four supports remain; their bases meet the new surface. Shoulder soil follows the same cut/fill height function and transitions gradually back to DSM in a **325×330 m** area. Web display and free flight use the same readiness conditions for soil and surface.

Checks cover the correction, exact regional model, southeast road, outlying roads/expressway and original toll asset bytes. Missing or mismatched inputs keep existing available roads. Fingerprints do not establish surveyed positions or elevations.

## Rechecking the actual distribution model

- Six compressed GLB terrain weld points differ by at most **0.0032 m** from world terrain; four ramp sides differ by at most **0.067 m** from actual southeast road triangles. Four plaza height differences were about **0.20 m**. These are digital model values, not survey tolerances or expressway standards.
- Actual web preserves the roof and connecting road. Five original pavement, marking and fence objects go off, while seven booth/support assemblies keep positions and upper sections and meet the new terrain. A deliberately absent southeast asset disables both replacement ground and asphalt.
- [Editable Blender](../../models/dong-toll-approach.blend) contains terrain, closed pavement, edge markings and aligned structure meshes. [Cycles view](../renders/dong-toll-approach-blender.jpg) links the old canopy scene as a reference.
- [Baseline overlap audit of four plazas](measurements/toll-road-overlap-baseline.json) reads original GLBs on a 2 m grid in ±56 m windows. Three-layer intersections: Gyeongju 288, West 196, East 198, South 197. Coincident projections with over 1 m height difference: East 30, each of the others zero. The other candidates require separate inspection. Grade separation can overlap in plan, so no automatic clipping is inferred from these figures.

## Reproduction

1. If available, give **scripts/prepare-dong-toll-approach.py** the GLO-30 TIFF, public OSM linework and output JSON in that order. The repository already includes derived samples and local linework.
2. Extract real terrain and road triangles to JSON with **node scripts/sample-dong-toll-approach.ts assets/gyeongju.glb assets/road-network-southeast.glb**.
3. In Blender batch mode, **scripts/build-dong-toll-approach.py** takes context JSON, Gyeongju DSM summary, actual sample JSON, original models/gyeongju-toll-gates.blend, and output directory. Install Shapely 2.1 for Blender Python and set **BLENDER_VENDOR**. Pack the GLB with **gltfpack -cc -vpf -vp 20 -vn 10 -kn -km -ke**.
4. **node --test tests/dong-toll-approach.test.mjs** checks packed triangles against original boundaries, masks and failure states. Rerun the baseline audit with **node scripts/audit-toll-road-overlap.mts**.
