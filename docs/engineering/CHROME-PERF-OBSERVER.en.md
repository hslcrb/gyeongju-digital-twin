# Gyeongju Twin Performance Observer

[Desktop Chrome extension ZIP](https://github.com/hslcrb/gyeongju-digital-twin/releases/download/chrome-observer-v1.2.0/gyeongju-chrome-observer.zip) · [Source](../../tools/chrome-observer/) · [Performance issue form](https://github.com/hslcrb/gyeongju-digital-twin/issues/new?template=03-performance.yml)

1. Extract the ZIP. Open `chrome://extensions`, enable **Developer mode**, select **Load unpacked**, and choose the `chrome-observer` folder.
2. Open the [viewer](https://twin.gyeongju.rhee.life/). Open the extension and select **측정 시작** (Start). After two seconds it records five seconds. Close the popup to move the camera, then reopen it for results. Switching tabs or reloading during the run discards it.
3. After measuring, choose an optional activity and select **GitHub에서 제보 계속하기** (Continue on GitHub). GitHub shows the repository form when signed in. Otherwise GitHub opens its own sign-in page and returns to the prefilled form in the same tab after sign-in. If the tab closes, select **제보 양식 다시 열기** (Reopen issue form) in the extension. Only numeric measurements and the selected activity are available for recovery in this browser for 30 minutes and can be cleared immediately. The extension does not read or store passwords, codes, session credentials or tokens. Use GitHub’s **Create** to confirm the public submission.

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

## Screenshots and updates

Select **화면 캡처 (PNG)** to save the visible Gyeongju Twin tab to Chrome’s Downloads folder. Screenshots are not added to the issue URL. Review the image for personal details before optionally attaching it to the GitHub form. A tab switch during capture discards the result.

1. For a first install or migration from 1.0.0, use the [extension release](https://github.com/hslcrb/gyeongju-digital-twin/releases/tag/chrome-observer-v1.2.0). Keep the original unpacked install path if already loaded in Chrome, or pass it using `--install-dir "path/chrome-observer"`.
2. On Windows, open a terminal in the extracted folder and run `py -3 chrome-observer-updater.py --check`, then `py -3 chrome-observer-updater.py --apply`. Use `python3` on macOS or Linux.
3. To check and apply automatically, put that `--apply` command in Task Scheduler or the OS scheduler of your choice. It selects only newer stable extension releases. Running Chrome still needs **chrome://extensions → Reload** or a browser restart to load the updated unpacked code.

The helper verifies the ZIP’s SHA-256, version, paths, and permissions before replacing the unpacked folder. It keeps the old folder as a backup, does not write the Chrome profile, and never executes programs from the downloaded ZIP or replaces itself.

Backups are kept next to the install under `.chrome-observer-previous-…/chrome-observer`. After a hard kill, first confirm the updater is stopped; if the original folder is missing, restore the backup to that path, then remove the stale `.chrome-observer-update.lock` directory. The checksum checks integrity over the same HTTPS release channel; it is not an independent signature.
