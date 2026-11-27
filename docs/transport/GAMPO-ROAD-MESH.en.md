## Removing Gampo's yellow stripe and modeling only real roads

[Source](GAMPO-ROAD-MESH.ko.md) · English · [日本語](GAMPO-ROAD-MESH.ja.md)

The thick yellow ribbon crossing water and land at Gampo Port was not a road. It was the overview model's map symbol for **Gyeongju's administrative boundary**, a golden stripe 46m wide and 9m above ground. Clicking three points on the ribbon in Chromium's Gampo Port view confirmed that each hit the same `경주시_외곽선` object. The realistic view hides only this object and preserves the original administrative boundary and Blender editing symbol. No new road or bridge was created over that water.

Where road data exists, we replaced the depiction with solid pavement. For the Gampo Port detail, the displayed widths of 247 OSM road centerline segments were merged and clipped to land within the existing coastline. The surface follows the same triangles as the DSM terrain. We closed the pavement section with a bottom 0.55m below the top and side faces, merged areas where pavement edges overlapped, and removed ochre centerlines that had no evidence. The breakwater and seawater boundary remain unchanged.

We also replaced the separate 53–66m orange/gold guide ribbon on the downtown-to-Gampo corridor with closed pavement meshes. Based on nodes from the OpenStreetMap National Route 4 relation and connecting links, 94 surface links and 20 bridge-tagged links were exported as asphalt or decks. Surface elevation is resampled to follow changes in DSM triangle slopes; bridge decks approximate a connection between the elevations at their endpoints. Carriageway widths are estimated by road class. We did not invent surveyed lane counts, crosswalks, piers or tunnel interiors. Duplicate corridor pavement is omitted within the Gampo detail area.

Verification: All 73,861 edges on the original port pavement joined exactly two faces. We sampled about 18,450 points along both sides of non-bridge pavement on the connecting corridor and found none below the reference DSM. In Chrome, identical camera positions confirmed that the administrative boundary disappeared while the coast, breakwater and actual roads remained. Eleven regression tests checked OSM link connectivity, GLB top/bottom/sides, clipping in overlapping areas and boundary visibility.

If a global road tile contains the road as well, only overlapping pavement within the Gampo window is masked; other segments and bridge protections remain. The original gold boundary is retained as a hidden layer in Blender. Existing wave effects are unchanged.

![Same camera before and after: the gold boundary ribbon at left is absent from the realistic view at right](../renders/gampo-road-mesh-compare.jpg)

![Close-up in Blender of actual Gampo pavement showing asphalt and side faces](../renders/gampo-road-mesh-close.jpg)
