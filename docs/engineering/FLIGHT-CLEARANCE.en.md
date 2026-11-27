# Free flight: keeping the camera outside building backs and terrain

[Source](FLIGHT-CLEARANCE.ko.md) · English · [日本語](FLIGHT-CLEARANCE.ja.md)

The baseline let the camera pass through the visible rear walls of large buildings. It checked ground height, but did not consistently check the camera’s path before ground contact against the building mesh names. This change affects flight mode only. Terrain, building models, forest, and placements are unchanged.

## Causes and fixes

- **Rear of Geunhwa Girls’ Middle School:** The distributed GLB’s 15.2 m wall, `02_Enclosure_CreamShadow`, was absent from the collision index because its name lacked “wall” or “roof.” A 25 m straight approach to the actual back wall previously passed without any surface checks. It now stops before the camera reaches the same solid triangles. Instead of blocking entire building bounding boxes, we classify verified meshes only: the rear wall, brick wing, and clock section, certain museum walls, the Hwarang exhibition hall’s masonry, and the Nogok Bridge girders and piers. Trees, decoration, and terrain were not turned into artificial walls.
- **Steep terrain and low overhead structures:** Previously, lifting just the destination could leave the first diagonal path segment beneath an approaching ridge. Additional lifting to ground height after a collision also skipped contact checks against structures. Now the camera first checks whether it can rise in place to the required height and moves forward only above the entire terrain corridor. On contact with a ceiling or bridge it stops, without rising or moving any farther.
- **Ultrawide:** A corner of the near clipping plane could extend beyond the collision sphere even after the camera stopped. This is now adjusted when resolution changes. Regular screens retain the 0.35 m near plane. Open doors and passages in the actual models are not blocked, and overflight remains possible.

## Verification

- The same straight movement vector was used at virtual X 1430/Y 101/Z −4417 m near the back of the existing Geunhwa GLB (same SHA). The allowed movement fraction went from 1.0 to 0.895524. In a real keyboard approach, the browser consistently stopped at Z −4394.61 m, on `02_Enclosure_CreamShadow`.
- Added numerical tests for the leading face of a 0.20 m virtual ridge, an object above it, descending and reversing on flat terrain, and high-FOV and ultrawide near planes. Existing actual GLB wall, shopping street, Bulguksa, visibility, and local corrected-terrain tests ran alongside them.
- The deployment build in Chromium confirmed stopping at the Sipwonppang shopfront with W held, reversing with S, climbing with E, and passing over the same wall after gaining altitude. The actual deployment bundle also stopped descent at +3.20 m above reference ground on Tohamsan. The Geunhwa comparison puts the published school and terrain into a separate verification scene and uses the same flight control code; it does not render the entire production city.

[Geunhwa rear approach](../renders/flight-geunhwa-rear-approach.jpg) · [Geunhwa rear stop](../renders/flight-geunhwa-rear-block.jpg) · [Geunhwa overflight](../renders/flight-geunhwa-rear-overflight.jpg) · [Real build: Sipwonppang front stop](../renders/flight-sipwon-stops.png) · [Real build: Sipwonppang overflight](../renders/flight-sipwon-over-roof.png) · [Real build: Tohamsan descent stop](../renders/flight-toham-ground-stop.png)

```sh
node --test tests/flight-sweep-clearance-regression.test.mts tests/flight-controls.test.mjs tests/flight-solids.test.mjs tests/flight-terrain.test.mts
npm run build
MOUNTAIN=1 DEPLOY_DIST=dist PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-flight-solid.ts
```

For the browser rear-wall check, `tests/flight-rear-web-proof` serves the actual regional, Geunhwa, and Geunhwa terrain seam GLBs and current `src` through Vite. Supply `PROOF_URL`, `PLAYWRIGHT_REQUIRE`, `CHROMIUM`, and `SHOT_DIR`, then run `node tests/flight-rear-web-proof/run.ts`. External APIs that set camera position directly and other movement modes are out of scope.
