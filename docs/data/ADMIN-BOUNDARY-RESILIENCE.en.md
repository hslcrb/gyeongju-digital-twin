# Administrative boundaries: no extra fetch when toggled

[Source](ADMIN-BOUNDARY-RESILIENCE.ko.md) · English · [日本語](ADMIN-BOUNDARY-RESILIENCE.ja.md)

November 27★, 2026. Symptom: selecting **Show administrative boundaries** produced “Could not load the boundaries. Select the button again to retry.”

## Reproduction and likely failure path

The previous viewer waited until the first toggle to fetch the dedicated, hashed boundary JavaScript chunk. The public viewer could open successfully, but if a newer client and a long-lived tab were out of sync, or if CDN access changed before the deferred request, failure to load the chunk could break this path. No server log for the reported production request was obtained, so expiration is not established as the actual cause.

In local Chromium, we substituted an HTTP 200 login HTML response for the boundary chunk. At both 390px and 1280px, the old app requested the dedicated JavaScript once and reached the reported error state. No change to the data parser or terrain files was needed to reproduce it. The source regression suite scored 4/5 before the fix; the failure covered the dynamic import used only by the toggle.

## Changes and checks

- The boundary renderer and JSON now load with the app entry bundle. The toggle builds line meshes from the data already loaded. It still starts hidden and can be turned off and on; the existing terrain reprojection and cache are unchanged.
- Under the same injected login HTML response, the new app made **zero** dedicated chunk requests at both widths and reported boundary state **ready** with **22** eup, myeon and dong units. This persisted after toggling off and on, with no page errors. Node tests passed 5/5, as did type checking and the Vite build.
- The initial app download and the access rules then in effect still applied. This change did not alter the existing Access configuration or headers. It removed the separately failing CDN/login-response path for the boundary feature after the app had opened.
- About 16.85 kB of compressed code moves from the old separate bundle into the initial JavaScript. Terrain work for the layer is deferred until the toggle is used. Initial load experience on production connections was not measured separately.

[390px run](../renders/admin-boundary-inline-390.jpg) · [1280px run](../renders/admin-boundary-inline-1280.jpg) · [Regression tests: normal, failure and reuse](../../tests/admin-boundary.test.mts)
