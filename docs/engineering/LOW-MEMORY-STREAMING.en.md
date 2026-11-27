# Low-memory world streaming · 11.27★

[한국어](LOW-MEMORY-STREAMING.ko.md) · [日本語](LOW-MEMORY-STREAMING.ja.md) · [Documentation](../README.md)

The previous bootstrap queued every district after drawing the first map. Local mode changes scheduling, not the Blender models. Overview begins with the regional GLB. Selecting or approaching a location queues the selected model, required context, and up to twelve optional landmarks within 900 m. The existing five-tile road gate remains in place. One background job runs at a time; moving replaces only work that has not begun. Explicit place selection is available outside the window.

It is automatic for reported memory of 4 GB or less or when Data Saver is enabled. Where memory is unavailable, a coarse primary pointer or up to four logical cores are fallback signals. [Force local](https://twin.gyeongju.rhee.life/?stream=local) or [keep the full preload](https://twin.gyeongju.rhee.life/?stream=full). Loaded models remain cached; this is not a total RAM cap.

```mermaid
flowchart LR
  A["Regional GLB"] --> B{"Close view or selected place?"}
  B -->|No| C["No further world GLBs"]
  B -->|Yes| D["Selected details, exact hosts, nearby window"]
  D --> E["One background job at a time"]
  F["View movement"] --> G["Replace only queued jobs"] --> E
```

A radius-only prototype scheduled 47 models at Poseok-ro. Separating required hosts and limiting independent landmarks reduced that to 25 without losing the sidewalk's verified road composition.

| Chromium mobile fixture, 2 GB hint | Unique world GLB attempts | Repository bytes of those files |
| --- | ---: | ---: |
| Overview, full | 148 | 119,181,336 |
| Overview, local | 1 | 1,551,732 |
| Direct Poseok sidewalk, local | 25 | 21,614,436 |

[Mobile Chromium witness](../renders/local-world-stream-mobile.jpg). Core files were served and other files returned a fixture 404 so requests could be counted without decoding every model. These are not observed network bytes, physical phone RAM, GPU, LCP, or FPS. Separate forest requests are excluded. Reproduce: `npm run build`, then `CHROMIUM=/path/to/chromium node scripts/measure-local-world-stream.mts`.

## Follow-up: smaller drawing buffers on the same scene

Local mode caps internal pixel ratio at 1.25 when still and 1.0 in motion. The original 1.65 / 1.2 caps remain in full mode; lower native ratios are not upscaled. CSS sizing, camera, Blender assets and antialiasing remain unchanged.

| 390×721 CSS view, native MSAA | Full | Local | Fewer internal pixels |
| --- | ---: | ---: | ---: |
| Still | 643×1189 | 487×901 | About 43% |
| Touch movement | 468×865 | 390×721 | About 31% |

Actual touch input in local Chromium measured the displayed sizes and four unchanged WebGL samples. The buffer restored after settling. A settle wake and an older animation timestamp can otherwise leave a final low-resolution frame stuck; the timer now clears its completed motion window explicitly and a unit test covers the race. The pixel count is not device RAM or FPS. [Local-mode Chromium witness](../renders/local-world-pixel-budget-mobile.jpg)
