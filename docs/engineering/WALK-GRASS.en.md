# Grass response underfoot while walking

[Source](WALK-GRASS.ko.md) · English · [日本語](WALK-GRASS.ja.md)

When you walk, nearby blades bend in the direction of the step and sway sideways. The base of each tuft stays fixed; only the tips move, with a damped motion. Standing still, flying, teleporting and collisions do not exert physical forces or tear up actual grass.

- One Blender grass tuft is reused with up to 56 GPU instances. The source has 126 triangles and nine blades of varying colors and heights. The web mesh exports the same Blender vertices and colors, without textures or extra runtime downloads.
- The effect only appears underfoot on terrain classified as land vegetation. The sampler checks both the foot center and the area reached by the splayed tips, keeping the effect out of carriageways, water and places with large elevation changes. No effect is created if the surface eligibility check is unavailable.
- There must be sufficient horizontal distance between footsteps. Motion and visibility end within roughly 0.93 seconds. Stopping walk mode or clearing the effect during a relocation restores the original scene immediately. This small visual effect is not registered for walk or flight collisions, or for picking.

## Verification

These fixed-camera verification frames use Chromium SwiftShader with 4× MSAA. The vegetation/road boundary is a test fixture, not a recreation of a specific Gyeongju road. In the engine, the eligible-surface sampler uses the real scene's rules.

![Walking effect off](../renders/walk-grass-before.png)
![Immediately after a step](../renders/walk-grass-press.png)
![Grass blades recovering](../renders/walk-grass-relax.png)

There was **one additional draw call** only while the effect was visible. A step on the carriageway and the frame after the effect fully cleared were pixel-identical to the original; there were zero roots on the road side. This checks the local GPU path, not the frame rate of a physical device. [Raw measurements](measurements/walk-grass-measurements.json)

    blender -b --python-exit-code 1 -P scripts/build-walk-grass-stock.py -- "$PWD"
    node --test tests/walk-grass.test.mts
    CHROMIUM=/path/to/chromium node tests/measure-walk-grass.ts
