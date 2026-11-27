# Initial loading: Fetch the selected place's source assets first

[Source](WORLD-STREAM-AND-RUST.ko.md) · English · [日本語](WORLD-STREAM-AND-RUST.ja.md)

East Gyeongju Tollgate displays the corrected pavement only after the regional DSM, current tollgate and approach, national road and expressway layers, and five physical road tiles are ready. Previously, even deep links started the default priority queue at distant facilities, so accurate road sources could arrive last. That delay made the new meshes look as if they had failed.

## Changes

- The default regional view keeps its priorities. Opening a place with physical road dependencies directly asks for key tiles first. At East Gyeongju, that includes the toll approach, Donghae Expressway, ramps and road detail.
- After the appropriate city or coast base layers, background within about 2.2 km of the selected location is prioritized. Combinations pointing to the same place are not requested twice. Far assets are not discarded; source, LOD and license do not change. The two existing background workers normally keep loading to completion. The Oedong model remains selection-only and outside the automatic queue.
- The Vite runtime reuses GLTFLoader rather than creating one instance for every mesh. Each GLB still has a separate parser. Cloudflare authentication and cache policy, road visibility gates and mesh data are unchanged.

## Reproducible measurements: Local A/B, not Cloudflare

Both variants used the same five physical tiles, the GLBs required by East Gyeongju, camera, and local Chromium SwiftShader with a simulated 28 ms / 800,000 B/s network. Far GLB file sizes were recorded before returning 404, so unmatched GPU load would not skew the software-rendered scene. Transfer volume here is therefore the **sum of file bytes** queued before the selected scene was complete, not actual network savings. Each width was observed once, not averaged across actual phones. Forest foliage GLB requests are counted separately from required regional and road assets.

| Width | Required final GLB request position | Nonessential GLBs requested before it | East Gyeongju pavement verified (before → after) |
| --- | ---: | ---: | ---: |
| 390px | 139 → 12 | 128 → 1 | 17.34 → 15.82 s |
| 1280px | 139 → 12 | 128 → 1 | 17.32 → 15.95 s |

Both reached the verified state with the same 11 essential GLBs and no shader or runtime exceptions. Do not extrapolate to production city FPS, complete load time or mobile data savings.

## Rust and WebAssembly decision

Three r180's Meshopt decoder is already WebAssembly and supports SIMD and worker pools. Even with the loader's asynchronous API, zero workers put decoding on the calling thread. Before replacing anything, the existing tools were compared:

- Five real GLBs, including the Gyeongju regional mesh, southeast road tile, expressway, East Gyeongju correction and tollgate, were downloaded first. Only parsing was timed. Six fresh tabs were used, three per configuration, with four consecutive runs each. Both configurations read 273 meshes per run.
- The median of the four measurements per tab, 12 total, was 52.95 ms for zero workers and 61.20 ms for two. Individual results varied greatly on the shared CPU and include startup and messaging costs. They do not measure screen frames or long tasks directly.
- The results did **not justify enabling workers by default or adding Rust**. Next, profile frame times and main-thread long tasks by device. Only if a dominant computational cost remains after buffer cleanup should a small kernel be compared. There is no evidence to rewrite all rendering, transfers or deployment checks in Rust.

[Three r180 Meshopt source](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/libs/meshopt_decoder.module.js) · [Three r180 GLTFLoader](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/loaders/GLTFLoader.js)

```sh
node --test tests/world-stream-priority.test.mts
PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node scripts/bench-world-stream.cts BASE_DIST CANDIDATE_DIST
PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node scripts/bench-meshopt-workers.cts
```
