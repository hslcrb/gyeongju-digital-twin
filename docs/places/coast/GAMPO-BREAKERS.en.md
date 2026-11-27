## Breaking surf on Gampo beaches no longer repeats in uniform rows

[Source](GAMPO-BREAKERS.ko.md) · English · [日本語](GAMPO-BREAKERS.ja.md)

We kept the real OSM shorelines and dry/wet sand meshes at Oryu Goara, Jeonchon Pine Grove, and Najeong Fine Sand. The existing Blender vertex colors store relative distance from the shore. The new shader uses it to select only the shallow strip touching the coast. Terrain, shoreline coordinates and water height are unchanged. The turquoise shallows are illustrative, not measured depth or tide.

Instead of repeating equally spaced lines across the shallows, finite wave groups with variable spacing and duration approach from offshore, spreading and slowing near the beach. Small geographic variation breaks and reconnects foam crests within the same group. Foam behind the crest fades first in places where it broke first. Only pale, broken residual foam remains by the shore. Previous groups’ tails are accounted for to prevent jumps at time-slot changes. The regional irregular swell is unchanged; foam fades where high-density patterns become smaller than one pixel.

Continuous rendering still pauses for reduced motion, hidden tabs and water off screen. Time spent paused is not applied all at once on return. The original optical-color water mesh and SHA-256 are unchanged, and there are no new coastal models or texture requests.

Chromium verified changing sea pixels between same-camera frames on the Oryu Goara desktop view (960 × 660) and Najeong mobile emulation (390 × 844). Both captures were identical with reduced motion, and continuous rendering stopped when motion was reenabled and the viewer returned to the overview. Zero shader errors; five related Node tests and the web build passed.

![Breaking waves and foam vary across two actual Chromium frames of the same shore](../../renders/gampo-breaking-wave-sequences.jpg)

## Cutting only far-field rendering work

The East Sea mesh’s screen extent and world coordinates determine whether any visible water lies within 5.8 km. If it is all distant, trigonometry and screen derivatives for six fine swell terms that would fade to zero are skipped. The condition is constant for a frame, so it does not break neighboring-pixel screen derivatives. Wave time, base water surface, residual foam, turquoise color and geographic shape remain. At close range, reduced motion freezes only time, preserving the current wave shapes.

In a real 1280 × 850 Chromium test with the same models, time and camera, still PNGs of the citywide view and King Munmu’s Tomb were **byte-identical before and after (zero changed pixels)**. This verifies removal of distant-water computations; it does not measure mobile frame rate, time or power consumption. Create two Vite builds with the same GLB list, then run the following in each workspace. Precreate distinct capture directories.

```sh
CHROMIUM=/path/to/chromium GYEONGJU_SMOKE_WIDTH=1280 GYEONGJU_SEA_STILL_PROOF=1 SHOT_DIR=/path/to/frames node tests/browser-smoke.ts
node scripts/compare-ocean-frames.mjs /path/to/before /path/to/after
```

![Distant East Sea in the citywide Gyeongju view, captured after comparison](../../renders/sea-lod-regional.png)

![King Munmu’s Tomb with nearby wave shapes preserved, captured after comparison](../../renders/sea-lod-coast.png)

[City of Gyeongju’s Najeong Beach record](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=262&mnu_uid=4715) and the [Ministry of Oceans and Fisheries monitoring list for Jeonchon and Najeong](https://coast.mof.go.kr/coastScene/coastMediaService.do) help identify beaches and observation sites. Videos and recent stills reflect specific observations; this project neither fetches them live nor uses them as measured wave heights or periods.
