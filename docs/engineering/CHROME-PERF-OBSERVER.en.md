# Gyeongju Twin Performance Observer

[Desktop Chrome extension ZIP](../../tools/chrome-observer.zip) · [Source](../../tools/chrome-observer/) · [Performance issue form](https://github.com/hslcrb/gyeongju-digital-twin/issues/new?template=03-performance.yml)

1. Extract the ZIP. Open `chrome://extensions`, enable **Developer mode**, select **Load unpacked**, and choose the `chrome-observer` folder.
2. Open the [viewer](https://twin.gyeongju.rhee.life/). Open the extension and select **측정 시작** (Start). After two seconds it records five seconds. Close the popup to move the camera, then reopen it for results. Switching tabs or reloading during the run discards it.
3. Select **GitHub 이슈 양식 열기** (Open GitHub issue form). The dedicated repository form receives the measured values. In a browser already signed into GitHub, add reproduction steps and select **Create**. The extension never posts a public issue automatically.

| Metric | What it measures |
| --- | --- |
| TTFB / loadEventEnd | Navigation start to first response byte and to the end of the load event; unavailable data is omitted. |
| LCP | The browser's largest contentful paint candidate, not the readiness of the 3D scene. |
| First regional scene submission | When the first render call returned after mounting the regional GLB, not when the display or GPU presented the frame. |
| 3D submission FPS / p95 | Viewer render submissions per second over five seconds and the 95th percentile gap between submissions. An idle scene can deliberately skip draws. Compare the same motion. |
| Browser rAF FPS / p95 | The browser's animation-callback cadence, not 3D submission FPS. |

**Example (illustrative values):** First visit, Chrome on a laptop, 1920 × 1080 CSS px, DPR 1.0. Rotate the default regional scene for five seconds: TTFB 280 ms, LCP 1,880 ms, first scene 2,600 ms, 3D 41.8 FPS, p95 31.2 ms. Repeat the same motion on a return visit and record it separately.

The extension has no dependencies, background process, permanent host access, cookies/tokens, browsing history access, or telemetry. Nothing is sent until opening the form. The link contains only metrics, viewport/DPR, and navigation type, not the viewer URL, query or share token. The form URL may be retained in browser history.

Regular Chrome for Android or iOS does not run the extension on the phone. To inspect an actual Android device, record in Performance using [USB remote DevTools](https://developer.chrome.com/docs/devtools/remote-debugging/), with screencasting off for frame measurements. Distinguish device observations from desktop emulation.
