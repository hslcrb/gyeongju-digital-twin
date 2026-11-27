# Scene-only view

[Source](QUIET-VIEW.ko.md) · English · [日本語](QUIET-VIEW.ja.md)

Select the icon in the upper-right corner or press **I** to collapse just the place list and instructions. The Gyeongju 3D canvas already on screen expands to fill the window. Use the same button or **I** to restore the layout. This does not split the viewer into pages or city districts, and it does not change how you choose places, schools, or coastal sites in the default view.

The active flight panel's ground and keyboard tips, Draken controls, and model error messages remain visible. Typing I into an input, composing text with an input method, invoking a browser shortcut, or holding the key does not switch modes. If the keyboard collapses the list while focus is inside it, focus moves to the existing canvas. The switch does not rebuild the view or network layers.

Local Chromium checks at 390×844 and 1280×850, with the real regional GLB and recent facilities, confirmed that the mode is off by default, expands the view without replacing the canvas, restores with I, and ignores I in the date input. The check used reduced motion in the relevant area and did not measure phone GPU performance or test production sign-in.

To open a link with the list already collapsed, simply add **quiet=1**. See the [scene-only view of the Tomb of King Munmu](https://twin.gyeongju.rhee.life/?place=munmu-daewangam&quiet=1). Place, night, date, and boundary settings continue to work independently, and the upper-right icon or **I** reopens the list. This option does not generate a share token or bypass sign-in.
