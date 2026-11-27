# Integrating local detail models into one viewer · 2026-11-26

[Source](LAYER-INTEGRATION.ko.md) · English · [日本語](LAYER-INTEGRATION.ja.md)

## Separate source files and shared coordinates

The regional Gyeongju model remains untouched. Downtown, Gampo and educational facilities are managed as separate Blender exports. The web build checks for the three assets and place JSON. On branches missing a file it omits that layer or retains its regional place. Asset PRs can be reviewed independently. Detailed views show the evidence and limits rather than claiming unexpected accuracy.

```mermaid
flowchart LR
  U[사용자가 장소 선택] --> M{해당 GLB가 커밋됐나?}
  M -- 없음 --> Base[전역 모델과 기본 장소 설명]
  M -- 있음 --> Load[동일 호스트 GLB 요청]
  Load -- 성공 --> Mode{덧그림/교체}
  Load -- 인증 만료 또는 깨짐 --> Base
  Mode -- 위치 도식 --> A[전역 + 교육시설 표식]
  Mode -- 도심/감포 지형 --> B[확대 구역만 렌더]
  A --> R[전역 복귀]
  B --> R
```

Gampo replaces the overview only while selected, because the coarse 250 m offshore ground overlaps the detailed coastal surface. Downtown likewise replaces geometry to avoid overlapping footprints and roads. Schools add overlays because they are mapped points with limited schematic exteriors. All use the existing axes and scale. Detail views narrow the near/far clip range to retain road and ground depth precision, but navigation still uses one canvas and one camera. The detail scene is removed only when returning to the regional view or choosing a different place.

## Loading, authentication and failure behavior

- Startup makes a single request for the original regional GLB. Only selection-dependent files are requested afterward. Places within the same detail layer reuse the download and parse.
- A late response from a previous selection never mounts its model over the new place. Instead of aborting reusable requests, the selection sequence controls which response may update the display. Builds without assets are safe.
- Relative requests stay on the same host and do not follow redirects to parse login HTML as GLB. The viewer rejects 401/403, redirects, partial responses, HTML, invalid headers and length mismatches separately. The regional model stays visible with renewal and retry guidance. Failed promises are purged from cache so retry makes a real request.
- `_headers` specifies `model/gltf-binary` and `private, no-cache` for new GLBs. This does not replace access control. Cloudflare Access and GitHub visibility were not changed.

## Verification and troubleshooting

The first `npm ci` failed because the home cache was unwritable. Instead of changing permissions outside the workspace, the lockfile was honored using `npm ci --cache /tmp/gyeongju-npm-cache --no-audit --no-fund`. Type checks and static builds used TypeScript 5.9.3, Three 0.180.0 and Vite 7.2.2. Binary connector limits prevented downloading the existing GitHub regional GLB for browser tests. We regenerated it locally from the supplied terrain snapshot, original Blender script and locked versions. **No new regional file was committed.** We therefore do not claim byte parity with deployment. The three detail assets were tested as supplied by their candidate PRs.

The nine regional, downtown and viewer checks in `npm test` cover existing scene load, deduplication of actual map data, model scope and budgets, GLB headers, async race handling, and retry after auth errors. `CHROMIUM=/path/to/chromium node tests/browser-smoke.ts` checks a single regional download, downtown/Gampo/education loading, actual retry after a simulated 403, reuse within the same detail, return to the overview, and canvas count at 1280×850 and 390×844 on the static build. Mobile means Chromium viewport emulation, not a physical device. The existing Vite large Three chunk warning remains. Model precision and real-world appearance are recorded separately alongside data limitations.

## PR order

The three education, Gampo and downtown asset PRs touch disjoint files. The viewer PR builds with the existing regional view even without those assets, but the corresponding asset PRs must land for detailed scenes to appear. Review occurs within the same private repository; no public preview is created for the protected site.
