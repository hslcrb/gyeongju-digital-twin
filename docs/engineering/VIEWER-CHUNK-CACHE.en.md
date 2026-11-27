# Keep the Three.js renderer cached when map copy changes

[Source](VIEWER-CHUNK-CACHE.ko.md) · English · [日本語](VIEWER-CHUNK-CACHE.ja.md)

Vite used to package Three.js core with place and render settings in one app file. Changing one place description forced a new filename even for the unchanged renderer. Only Three core is now split into a separate content-hashed file. HTML and scenes are not paginated; previous deferred forecast and forest loads and model addresses are unchanged. No changes to external CDN, service workers, access policy or headers.

## Identical-source comparison

The same source with a one-line place description change was built with the split off and on. Entry HTML dependencies were followed through Vite's manifest and measured using the same Node gzip method. This was not a download of every resource in the changed build.

| New build | Startup JS, cold cache | JS unchanged from prior build | Startup JS eligible for retransmission after copy edit |
| --- | ---: | ---: | ---: |
| Single file | 273,728 B | 0 B | 273,728 B |
| Separate Three core | 272,967 B | 135,322 B | 137,645 B |

The prior renderer filename and SHA-256 remain identical. If cached, the estimated startup JS retransmission for a copy-only change falls about **49.7%**. This does not halve first-visit traffic or measure production LCP, FPS or access conditions. Changes to Three core produce a new checksum and filename.

Reproduce with **node scripts/bench-viewer-chunks.mts** from repository root. Give it an output parent folder and **--unsplit** for a separate no-split control. In-memory injection leaves original HTML and data unchanged.

In real Chromium regression tests, the same Vite deployment at King Munmu's Tomb produced two different canvas PNGs with reduced motion off and stopped moving when it was re-enabled. This passed at 390px and 1280px. The check now waits for media settings to propagate and for a new frame because the first real GPU frame can be slow during concurrent tests. Geometry was not omitted, nor is GPU frame cost claimed to improve.

## Actual Chromium transfers and display timing

The same [8075e248 production source](https://github.com/hslcrb/gyeongju-digital-twin/commit/8075e2483eb1e2d94a0b9ecb53cd83c9d7801d2e) was built twice each with the split **off and on**, changing only one place description in the next version. Real same-origin Chromium HTTP cache persisted across navigations. Bulguk Kindergarten and King Munmu's tomb at Bonggil-ri were each opened three times at 390px and 1280px, totaling 24 pairs and 48 actual navigations. Chromium 158.0.8127.0, SwiftShader, counterbalanced order, CDP 35 ms latency, 1,600,000 B/s down and 500,000 B/s up. Actual region, school and Gampo GLBs were served, but not other global backgrounds and forests. Forecasts used the same fixture; this did not simulate production Access or networks.

![Measured Chromium startup JavaScript transfers on first visit and after a copy edit](../renders/viewer-cache-browser-comparison.svg)

- First-visit startup JS transfer grew by 832 B, **291,201 → 292,033 B**. After the text-only deployment it dropped **291,217 → 156,425 B**, a **46.3% reduction**. The isolated renderer came from the real cache in all 12 relevant runs, with 0 new bytes. Chromium's response header bytes are included.
- Total successful transfers for selected local assets, including the document, were **3,399,298 → 3,400,194 B** on first visit and **327,849 → 193,124 B** after deployment. 404 responses for unavailable backgrounds were excluded. These are not Cloudflare users' actual transfers.
- Same-host TTFB changed little. LCP was the H1 in every sample, not the first 3D frame. A separate measure marks **when the selected GLB appears and local layer processing completes**. An initial run serving more optional models stopped on a 1280px document load timeout; those observations were not mixed with the 48 below.

Each cell is the median of three samples, in ms, **unsplit → Three split**.

| Route and cache | Document TTFB | LCP (heading) | Document load event | Selected GLB/layer settled |
| --- | ---: | ---: | ---: | ---: |
| 390 Bulguk Kindergarten · first visit | 36.9 → 36.3 | 200 → 112 | 548.9 → 474.4 | 4,787.2 → 4,712.2 |
| 390 Bulguk Kindergarten · after copy edit | 36 → 36.4 | 1,436 → 1,384 | 1,737.9 → 1,604.4 | 5,100.8 → 5,070 |
| 390 Bonggil-ri Daewangam · first visit | 36.4 → 36.1 | 108 → 116 | 467.4 → 458.5 | 4,964.5 → 4,929.3 |
| 390 Bonggil-ri Daewangam · after copy edit | 36.2 → 36 | 2,488 → 2,296 | 2,786.3 → 2,510.2 | 6,504.8 → 6,662.1 |
| 1280 Bulguk Kindergarten · first visit | 36.5 → 36.1 | 112 → 124 | 482.9 → 459.2 | 4,801.3 → 4,866.5 |
| 1280 Bulguk Kindergarten · after copy edit | 36.4 → 37.5 | 3,460 → 3,504 | 3,779.8 → 3,730.1 | 8,361.7 → 8,552.2 |
| 1280 Bonggil-ri Daewangam · first visit | 36.6 → 37 | 108 → 108 | 488.8 → 473.4 | 5,588.8 → 5,477.4 |
| 1280 Bonggil-ri Daewangam · after copy edit | 36 → 35.8 | 5,204 → 5,716 | 5,500.5 → 5,943.3 | 9,887.3 → 11,664.5 |

At 1280px, revisiting Bonggil-ri transferred less startup JS yet had **LCP 5,204 → 5,716 ms** and 3D layer wait **9,887.3 → 11,664.5 ms**. Transfer savings are not rendering-speed gains. Software WebGL timing varies; production GPU, CDN and authentication were not measured. [All 48 raw timing, transfer and cache observations](../data/viewer-cache-browser-20261127.tsv).

```sh
node scripts/bench-viewer-chunks.mts out/bench-unsplit --unsplit
node scripts/bench-viewer-chunks.mts out/bench-split
# Chromium과 Playwright가 설치된 환경. 별도 실행 파일은 CHROMIUM으로 지정.
node scripts/bench-viewer-browser.ts out/bench-unsplit/viewer-XXX out/bench-split/viewer-YYY assets > out/measurements.json
```

Each viewer folder needs baseline and copy-only builds. The comparator reports success or failure; set ROWS_FILE to record each completed pair.
