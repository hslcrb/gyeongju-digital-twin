# Place menu: one delegation point for 209 buttons

[Source](PLACE-MENU-PERFORMANCE.ko.md) · English · [日本語](PLACE-MENU-PERFORMANCE.ja.md)

The menu originally attached a separate click function to each place. The selection data still lives with its button, but clicks are handled once at the menu. Buttons, groups, and peak menus are assembled together before mounting. Disabled buttons cannot be selected; Enter, touch selection, place navigation, and selection accessibility state still work.

| Production build in real Chromium | Before | After |
| --- | ---: | ---: |
| Place buttons on desktop and touch screens | 209 | 209 |
| Click handlers on this menu, including the existing mobile helper | 210 | 2 |
| Select Hwangridan-gil → show downtown GLB | Pass | Pass |

The comparisons used the same regional and downtown GLBs, button label order, and `aria-current` state. These figures count click handlers. They do not mean the whole app loads 99% faster or uses 99% less device memory.

```sh
BEFORE_DIST=/path/to/baseline/dist AFTER_DIST=dist CHROMIUM=chromium \
  node tests/measure-place-menu.mts
```
