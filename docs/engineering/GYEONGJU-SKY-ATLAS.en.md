# Gyeongju nature system: forecast-driven skies

[Source](GYEONGJU-SKY-ATLAS.ko.md) · English · [日本語](GYEONGJU-SKY-ATLAS.ja.md)

The viewer reads an **hourly forecast** at central Gyeongju (35.837° N, 129.210° E) and automatically selects the sky for the visit time in the same 3D scene. The main screen gets no weather banner or time controls. Open **Sources and model scope → Sky preview** to change date or time or preview magic hour when needed.

## From Gyeongju forecast to scene

1. Same-origin Cloudflare Pages `/api/weather` reads four days of hourly WMO weather codes, cloud cover, visibility and precipitation from the [Open-Meteo Forecast API](https://open-meteo.com/en/docs). The project uses a fixed location, not the user's location. Upstream caching and browser rechecks both use 45 minutes. A failed request falls back to the latest valid forecast, then seasonal and time calculations. The [free noncommercial API terms](https://open-meteo.com/en/terms) and source attribution appear in documentation and on the site.
2. Solar altitude and azimuth, evening horizon color, and stellar altitude and azimuth are recalculated from **date and Gyeongju coordinates**, not a fixed CSS night filter. Magic-hour preview sits about nine minutes before calculated local sunset. This does not predict when the sun slips behind terrain, the moon, or measured cloud positions.
3. Forecasts choose **clear, partly cloudy, overcast, fog, rain, snow, magic hour, or night**. Each family has 12 presets with different solar height, scattering, rotation, cloud cover and color. Dates cycle through variants within a family. Visibility and precipitation affect fog and exterior roughness; more cloud reduces starlight. Individual precipitation and accumulation are not modeled yet.

## 96 Blender worlds and actual renders

- [Editable Blender world library](../../models/gyeongju-weather-worlds.blend): 8 families × 12 scenes = 96. Four panoramas are packed; example names are `clear-01` and `golden-12`. Blender links a shared catalog to Nishita and photo nodes; Three.js uses matching values, not Blender playback pixels.
- [12 clear and 12 magic-hour Cycles renders](../renders/sky-atlas-clear-golden.jpg) · [72 other actual Cycles renders](../renders/sky-atlas-weather.jpg).
- Photographed panoramas: [clear](https://polyhaven.com/a/kloofendal_43d_clear_puresky), [partly cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky), [overcast](https://polyhaven.com/a/kloofendal_overcast_puresky), [night](https://polyhaven.com/a/moonless_golf). Greg Zaal and Jarod Guest / Poly Haven CC0. These are actual sky images but not Gyeongju skies. The night exposure is blurred so stars are not visible and only zenith color is used; stellar positions are recalculated for Gyeongju. The [shared presets](../../src/gyeongju-sky-presets.json) reproduce rotation and normalization.

```sh
python scripts/sky-presets.py
blender -b --python-exit-code 1 -P scripts/build-gyeongju-sky-lab.py -- out/sky-lab --render
node --test tests/street-astronomy.test.mts tests/street-weather.test.mts
npm run build
```

## Render contact sheets

![Actual Blender contact sheet comparing 12 clear and 12 magic-hour presets](../renders/sky-atlas-clear-golden.jpg)

![Actual Blender contact sheet: 12 each for partly cloudy, overcast, fog, rain, snow and night](../renders/sky-atlas-weather.jpg)

## Separating fog, rain and snow on the same night

Night astronomy and presets remain. Previously the night family was drawn at almost the same brightness regardless of precipitation and visibility. Now WMO code, precipitation and visibility affect nighttime horizon scattering, stellar attenuation, and local air depth even under the same cloud cover. Astronomical directions and times, 96 presets, cloud rotation, and terrain do not change. The effect ramps gently at dusk; the global camera's near fog retains a cap. This is not a verified forecast of observed visibility or real-time stellar occlusion. No rain or snow particles or accumulation were added.

We fixed November 26 at 22:00 KST, camera and night preset 11, then injected clear, dense fog, heavy rain and snow forecasts, all at 4% cloud. Actual Chromium at 900 and 390 px reported stellar transmission **1.000 / 0.037 / 0.240 / 0.747**, with different surface fog values. The clear-night verification region (600×650 at 900 px) had **zero changed pixels** before vs. after. Dense fog, rain and snow produced different new pixels. The inputs below are regression samples, not live observations.

![Actual Chromium night sky with four forecast inputs at the same camera and date](../renders/night-weather-browser-comparison.jpg)

The [editable Blender optics comparison](../../models/gyeongju-night-optical-lab.blend) has four scenes copied from night preset 11. The four worlds use the same example coefficients exported from the web code. Cycles checks sky materials; the separate comparison file does not compute live celestial positions or localized fog. The original 96 presets are unchanged.

![Actual Blender Cycles night light across four scenes](../renders/night-weather-blender-comparison.jpg)

```sh
mkdir -p out
node scripts/export-night-optics.mjs > out/night-optics.json
blender -b --python-exit-code 1 -P scripts/build-night-optical-lab.blender.py -- models/gyeongju-weather-worlds.blend out/night-optics.json out/gyeongju-night-optical-lab.blend --render
node --test tests/night-weather-optics.test.mts tests/street-weather.test.mts tests/street-astronomy.test.mts
npm run build
# Actual render check in an environment with Playwright and Chromium
node tests/browser-night-weather.ts
```
