# How we render water, forests, and edges

[Documentation map](../README.md) · [Project overview](../../README.md)

## Geometry and simulation are separate

Meshes define where ground, buildings, and water are. For constantly moving effects, such as waves and wind, the GPU renders the changes over time. Opening the static Blender source does not reproduce the web animation. The water is a rendering model, not a system for predicting wave height, currents, or depth at the actual site.

```mermaid
flowchart TD
  A["Public maps, terrain, and exterior references"] --> B["Blender meshes in a common coordinate system"]
  B --> C{"Static or animated representation"}
  C -->|Facilities and repeated geometry| D["GLB and instance placement"]
  C -->|Animated water surface| E{"Water body type"}
  E -->|East Sea| F["Swell, breakers, and foam"]
  E -->|Lake| G["Wind ripples and shoreline attenuation"]
  D --> H["A single scene with depth testing"]
  F --> H
  G --> H
```

- **Coast:** Long swell approaches from offshore. Breakers and foam are rendered separately where the swell reaches shore. We do not turn all sandy beaches into rock. [Gampo breakers](../places/coast/GAMPO-BREAKERS.ko.md) · [Songdaemal rock modeling kit and shared swell](../places/coast/SONGDAEMAL-INTERTIDAL.ko.md).
- **Lake:** The lake does not reuse the large foam patterns from the coast. Height variation decreases near the waterline, and fine patterns are attenuated when their scale falls below one pixel. [Bomun Lake mesh and waves](../places/bomun/BOMUN-WATER.ko.md).
- **Forests and collision:** Repeated tree shapes are placed using GPU instances. Visible vegetation and walkable terrain follow separate rules. [Forest placement review](FOREST-GPU-CLEARANCE.ko.md) · [Freshwater masks and island preservation](FOREST-FRESHWATER.ko.md) · [Walking rules](../guide/WALK-AND-FLIGHT.en.md).

## Antialiasing: smooth the outlines without erasing signs or ripples

Native MSAA samples geometry edges at several positions within a pixel. Append `?aa=edge` on the web to apply a narrow pass to selected diagonal edges in the current frame. The filter uses no prior frames, so it does not build up trails over time. Fine patterns in the water shader and device-dependent frame behavior are verified separately. [Design diagram, FXAA/TAA/FSR comparison, and reproduction](SPATIAL-AA.ko.md) · [Additional checks on similar-luminance color edges](SPATIAL-AA-CHROMA.en.md).

```mermaid
flowchart LR
  A["GLB exported from Blender"] --> B["Depth, lighting, and waves in the browser"]
  B --> C["Native MSAA frame"]
  C --> D{"Optional finish requested and within budget?"}
  D -->|No| F["Present the native frame"]
  D -->|Yes| E["Enhance selected diagonal edges in the current frame"]
  E --> F
```

For review, keep the camera, render dimensions, and weather fixed, then check thin road markings and stone walls, distant water, and scenes in motion separately. Still images and actual browser tests are not interchangeable.

## Mobile: menus and pixels are independent

The bottom row and the walk and flight pads occupy separate UI areas. Regardless of the CSS layout, the renderer reduces drawing-buffer pixels only while the camera moves on high-density touch devices, then restores them shortly afterward. [Layout and safe areas](../guide/MOBILE-PLACE-DOCK.en.md) · [Before and after pixel counts](MOBILE-MOTION-RESOLUTION.en.md).

```mermaid
flowchart LR
 A["Actual camera position or orientation change"] --> B{"High-density touch device?"}
 B -->|Yes| C["1.20× buffer only in motion"]
 C --> D["Restore up to 1.65× after 250ms still"]
 B -->|No| D
 D --> E["Native MSAA or optional edge mode stays active"]
```
