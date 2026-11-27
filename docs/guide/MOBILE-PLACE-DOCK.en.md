# Mobile place dock and controls

On portrait phones, the old place panel took up roughly 38% of the bottom of the screen, and the long list had to be scrolled vertically. A landscape phone wider than 690px also switched back to the desktop sidebar. The new layout puts **the place buttons in a single row at the bottom** and lets you swipe sideways. The map takes the remaining height, while the group names, selected-place indicator, and mountain list remain. Short landscape viewports use the same layout. On desktop, the existing left sidebar stays in place.

- The place row does not carry long descriptions or settings. Tap **Tools** on the left to see the world overview, administrative boundaries, and model and sky information. Tap outside the panel or press Escape to close it. When Escape closes just the Tools panel, flight continues. Choosing a place closes the panel.
- Scene-only view, Free Flight, and Walk each have a tap target of at least 44px above the map. The movement pad stays on the map rather than moving into the place row. Tools has its own space so that expanding it does not cover the pad in use. The pad moves when the Draken panel is open to prevent overlap.
- Browser safe-area insets are applied to the bottom gesture area, landscape notch, and top buttons. The menu itself uses native horizontal scrolling. Map interaction, camera and flight collision logic, meshes, and renderer performance code were not changed.

## Verification

After serving a production build locally, we used the Chromium Playwright touch smoke test **scripts/smoke-mobile-dock.ts**. Set **GJ_DOCK_URL** to the local URL, and use **GJ_DOCK_SCREENSHOTS** and **CHROMIUM** as needed. **PLAYWRIGHT_MODULE** can point to an installed Playwright module when necessary. The test uses the web viewer’s actual map and city GLBs, but limits unrelated background asset loads on the slow software renderer. It is not a physical-phone performance test or verification on iOS Safari hardware.

- **390×844 portrait / 844×390 landscape:** actual Chromium touch events swiped the place row and moved it only horizontally. Tapping a place updated the selection and loaded the Hwangridan-gil city model. Holding the flight ascent button changed the camera coordinates, and switching to Walk worked. The pad and buttons did not overlap with Tools open.
- Chromium’s native safe-area override applied 19px left, 23px right, 11px top, and 17px bottom. The menu and controls stayed within those insets. Hiding the bottom list in Scene-only view restored full map height.
- The separate desktop check at 1280×800 confirmed that the sidebar is on the left, the map is on the right, and the mobile Tools button is hidden.

| Portrait 390×844 | Landscape 844×390 |
| --- | --- |
| ![Portrait touch flight with the bottom place dock](../renders/mobile-dock-portrait.jpg) | ![Landscape touch flight with the bottom place dock](../renders/mobile-dock-landscape.jpg) |
