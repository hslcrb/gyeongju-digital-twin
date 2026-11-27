# Walking on the ground and flying freely

Choose a place, then press **Walk** or **G** to find nearby dry ground. On a PC, use WASD or the arrow keys, Shift, and drag to look around. On a touch device, hold the on-screen movement buttons and drag the scene to change direction. Press **F** or **Free Flight** to switch movement modes. In flight, Q/E descend/ascend; on touch, use −/+. Press Esc or the mode button to exit. The ride camera has priority while riding Draken.

## Where walking is enabled and where it stops

You do not need a named place or a designated list of pedestrian routes to walk. If the model has continuous dry ground, you can walk there by default. Paved surfaces that are actually rendered, such as asphalt, approaches, and plazas, use the top surface near foot level. You are not teleported to a deck far above you. When you start walking, the viewer looks for nearby exposed ground and skips positions where a descending path would pass through a roof.

Walking is excluded under the following conditions:

| Condition | What happens |
| --- | --- |
| No rendered ground | You cannot walk through open air. Without a safe starting point, Walk does not start. |
| Water surface | Movement stops unless it is on genuinely reachable paving or a bridge sufficiently above the water. |
| Explicitly protected terrain, such as burial mounds | Walking is not allowed even when the ground is modeled. |
| Steep slope or cliff | Movement stops at the last safe ground. Switching to flight applies the existing flight rules. |
| Buildings, retaining walls, or other verified structures | Movement stops if a collision check at leg, torso, or head height fails. At corners, the viewer first checks movement sideways. |

Ground data is not available everywhere visible beyond Gyeongju. This mode does not unlock doors, make entire buildings, stairways, or tunnels walkable, or remove actual access restrictions. Do not confuse missing model data with permission to walk at the real site. The viewer is not a source of surveyed elevations, real walking directions, or safety guidance.

## Implementation and cost

- Eye height is 1.62m in the model’s display coordinate system. Horizontal motion is split into segments of at most 0.13m to check for wet surfaces, narrow gaps, and falling terrain. The walker will not step up a rise greater than roughly 0.27m, step down a drop greater than roughly 0.42m, or climb a sustained sharp incline across 0.5m. These are navigation rules.
- Walking uses the existing triangle-based flight collision checks, with a walking-specific radius. The corners of the camera near plane are also kept within that radius. Flight movement and ground clearance rules are unchanged.
- The regional DSM is not copied into separate memory. Coordinate indexes for paving, grass, and water that only Walk needs are built on first use. When a layer replaces paving or water, the viewer checks current scene visibility and terrain cut areas.
- Footstep effects use GPU instances of a [grass mesh authored in Blender](../../models/walk-grass-stock.blend). They move only on surfaces verified as grass. The viewer samples the root and sway footprint of each blade to keep it out of paving or water. This is neither ground physics nor a wall collider. See [grass verification images](../engineering/WALK-GRASS.ko.md).

## Repeat the checks

```sh
node --test tests/walk-motion.test.mts tests/walk-surfaces.test.mts tests/walk-grass.test.mts tests/flight-controls.test.mjs
npm run build
```

These tests cover ordinary dry ground, sideward view and stopping distance, stopping at water, protected terrain, structures, steep slopes, and drops, height separation between real decks and the original ground, restoring obscured paving, and preventing implausible clipping while stationary.

In the production Gyeongju viewer at 1083 Poseok-ro, we tested keyboard movement at 1280px width and touch movement at 390px width. Both started at a 1.62m eye height, walked backward under actual input, and switched back to the existing flight mode. With the keyboard, we also verified ascent and exit. WebGL used SwiftShader; the review server did not serve other detail assets beyond those required for the site. This does not mean every location has the same walking performance or has been tested to the same extent.

![Walking at 1083 Poseok-ro in the actual Gyeongju web viewer](../renders/world-walk-sipwon.jpg)

To repeat the two input checks, serve dist locally as static files, set PLAYWRIGHT_REQUIRE and CHROMIUM, point WALK_BASE to that server, and run **node tests/browser-walk.ts**.
