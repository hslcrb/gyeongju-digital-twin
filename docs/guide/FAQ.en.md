# Frequently asked questions

[한국어](FAQ.ko.md) · English · [日本語](FAQ.ja.md) · [Documentation](../README.md)

## Who made this, and how?

Ho Se Rhee planned the project and built it with ChatGPT Dots. Dots helped write code, organize references, check models and capture stills. This is not an official OpenAI project or a partnership with the city. See the [development log](../devlog/DEVLOG.en.md) for how the work was done and what was verified.

## Is this an official City of Gyeongju service?

No. This is an independent project that combines public maps and elevation data with Blender models. The scenes are for exploring and remembering places, not for on-site guidance or surveying. The project is not affiliated with the City of Gyeongju, RESCENE, its agency or the official fan club.

## Do I have to sign in or install anything?

The [web viewer](https://twin.gyeongju.rhee.life/) and [GitHub repository](https://github.com/hslcrb/gyeongju-digital-twin) are readable without signing in. The viewer does not require an app install. Posting a GitHub issue requires a GitHub account.

## Where should I start on my first visit?

Take in the low roofs of [Hwangnidan-gil](https://twin.gyeongju.rhee.life/?place=hwangridan), go on to [Daereungwon](https://twin.gyeongju.rhee.life/?place=daereungwon), then head out to the [Songdaemal rocky shore](https://twin.gyeongju.rhee.life/?place=songdaemal-rock-shore). Use the [stills archive](../photo-gallery/STILL-PHOTO-GALLERY.en.md) if the viewer is slow or if you only want to see the images.

## How do I move on a computer or phone?

On a computer, drag to orbit and scroll to zoom. Use `G` to walk, `F` to fly, `W/A/S/D` to move and `Q/E` to change altitude while flying. `I` toggles the scene-only view. On a phone, swipe the bottom list to find places, and use the walk or flight button with the movement pad. For boundaries and time settings, open **Tools**. Not every building has a walkable interior. [Walking and flying](WALK-AND-FLIGHT.en.md) · [Mobile controls](MOBILE-PLACE-DOCK.en.md)

## Can I change day, night and weather?

Open **Data and model coverage → Sky preview** to select night, magic hour, or a date and time in Gyeongju. On mobile, open **Tools** first. Forecast data selects a corresponding sky; the scene is not a live camera feed. The gallery's day and night comparisons are renders from the same camera. [Weather and lighting techniques](../engineering/TECHNIQUES.en.md)

## Does it use a complete official building register?

No. The underlying official building register records and the Gyeongbuk integrated building SHP have not been acquired and matched. OpenStreetMap footprints, public listings, terrain and site references are separate sources. Details, height and the presence of features may differ from the actual site. [File-by-file provenance and missing sources](../data/DATA-PROVENANCE.en.md)

## What if it is slow or a model does not appear?

Wait a moment for the 3D assets to download on first load. If the same place fails again, try another browser and report the device, browser, place link and when the problem appears. Performance depends on the device. You can use the [stills archive](../photo-gallery/STILL-PHOTO-GALLERY.en.md) without opening the viewer.

## How do Blender files and GLB files differ?

A `.blend` is an editable Blender source; a GLB is a mesh prepared for the browser. The [Blender source archive](https://github.com/hslcrb/gyeongju-digital-twin/releases/tag/blender-2026.11.27) is a release snapshot, not a mirror of every commit. [Downloads and asset types](BLENDER-DOWNLOAD.en.md)

## Are the stills real photos? Can I reuse them?

No. They are still frames from the web viewer or Blender renders. Public visibility does not give blanket redistribution rights. Check the terms that apply to data and third-party assets in the [source notes](../data/SOURCES.en.md).

## Where can I request a place or report a typo?

Open a [GitHub issue](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose) for a place or facility request, or for a bug, rendering issue or feedback. Include where it happened, the context, and what you expected to see. External input is currently accepted through Issues, not code pull requests. [How to file an issue](../../CONTRIBUTING.en.md)
