# Gyeongju Digital Twin development · Diagonal edge enhancement and motion ghosts

[Source](SPATIAL-AA.ko.md) · English · [日本語](SPATIAL-AA.ja.md)

![Data paths for current-frame edge correction vs TAA and upscalers](diagrams/SPATIAL-AA-PIPELINE.svg)

## Decision

The default remains native MSAA. **Current-frame spatial edge enhancement** activates only with `?aa=edge`. Resolution, maximum DPR 1.65, camera projection, depth, terrain and models, weather and UI layout are unchanged. This refines final city color at small boundaries, not FXAA/TAA/FSR/DLSS or frame generation.

Render the original scene to the default framebuffer, then copy it with [Three.js r180 FramebufferTexture](https://github.com/mrdoob/three.js/blob/r180/src/textures/FramebufferTexture.js). Existing color management and MSAA resolve already apply. The copy matches native display coordinates, so there is no second sRGB conversion or tone mapping. One screen-space triangle outputs display colors, and the browser composites CSS/HTML separately as before.

## Conditions and exclusions

1. Inspect the luminance range of the center and four cardinal neighbors. Preserve low contrast, nearly achromatic boundaries and the outer one-pixel border.
2. Compare horizontal and vertical gradient dominance. Skip axis-aligned lines and small letters or thin features with symmetric opposite changes. Read four corner samples only for likely diagonals.
3. Only on clear diagonals sample up to 0.69 device pixel on each side along the tangent. If both samples are abruptly lighter or darker than the center, skip to avoid blending small lines or corners with their background. Otherwise blend only partially, preserving the central value. The goal is to retain low-contrast and thin straight details without adding sharpening rings.
4. No prior images, matrices, jitter, velocity buffer, upscale or reconstruction history. Identical current images should be independent of prior-state order. Moving waves or objects cannot make this filter ghost, but motion created by the model, inter-frame flicker and monitor response are separate concerns.

Nondefault framebuffer, scissor, partial viewport or XR keeps the original renderer. Above 1.85 million device pixels no copy texture is allocated (about 7.40 MB at 4 B/px, excluding canvas and driver memory). Copy failure retains the already rendered frame; composition exceptions redraw the native scene. A failed context stays native until WebGL context restoration triggers a recheck.

## Technique comparison

| Technique | Input and output | Ghosting and thin lines | Use in Gyeongju web |
| --- | --- | --- | --- |
| Native MSAA | Multiple coverage samples within one pixel; same resolution | No temporal ghosting. Does not solve all shader and texture flicker. | Default; driver and device sample count may vary. |
| [FXAA principle and Three.js reference](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/shaders/FXAAShader.js) | Edge-direction estimate and resampling from current display color; same resolution | Reduces jaggies but can blur thin lines and small text. | Current-frame/color idea only; does not run supplied FXAA. |
| [Intel CMAA2](https://github.com/GameTechDev/CMAA2) | Shape patterns in one color frame, selectively rewritten | Selectivity matters so edges are not all blurred. | D3D compute reference not imported into the web. |
| [TAA and Three.js accumulation example](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/postprocessing/TAARenderPass.js) | Jittered subpixel samples and history; real-time TAA typically reprojects past colors with motion vectors and depth. | History can ghost when a pixel moves to a new surface; simple averaging is for steady cameras, not moving trains or water. | Not implemented. |
| [AMD FSR 1](https://gpuopen.com/fidelityfx-superresolution/) | Antialiased current low-resolution color → edge-adaptive spatial upscale (EASU) → sharpening (RCAS) | No temporal ghosts, but missing subpixel details cannot always be restored. | No upscaling or sharpening. |
| [AMD FSR 2](https://gpuopen.com/manuals/fsr_sdk/techniques/super-resolution-temporal/) | Current low-res color, depth, motion, history and optional reactive masks/exposure → target resolution | Disocclusion and history of untracked waves or transparency may linger. | Not implemented; required buffers unavailable. |
| [NVIDIA DLSS Super Resolution / DLAA](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS.md) | Dedicated SDK with current color, depth, motion, jitter and exposure. DLAA is AA without reducing spatial resolution. | Requires compatible SDK, runtime and GPU distribution; algorithm alone is not a substitute. | Not implemented. ‘DLAS’ is unidentified and not equated to DLSS/DLAA. |
| [Intel XeSS Super Resolution](https://github.com/intel/xess/blob/main/doc/xess_sr_developer_guide_english.md) | SDK handles temporal information with motion/depth at target resolution. | Motion/depth and jitter consistency matter; SDK API is not a WebGL 2 filter. | Not implemented. |
| [Epic TSR](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine) | History reprojection and rejection, with selective high sample counts | Beware excessive history for transparent material and high-frequency changes. | Future research. |

Temporal methods first need a velocity pass with consistent camera/object transforms, history rejection at depth boundaries, history resets on camera jumps, layer changes and dynamic resolution, and spatial reactive masks for waves, vegetation and lamps. If any verification fails, keep the spatial mode for motion-heavy scenes. Do not rename public SDKs or promise unavailable native features in the menu.

## Measurements

We directly compared saved color buffers in Chromium WebGL 2 / SwiftShader. A common scene has diagonals, fine parallel lines, fixed background DOM signs and a moving object. CSS size 288 × 196; per-mode supersampled references render at 4× linear buffer dimensions and downsample by area averaging. These are mean per-pixel maximum RGB-channel errors against reference.

| Device DPR | Actual buffer | Native MSAA samples | Native → Edge reference error | Same current state with changed history order | Approx. median time |
| --- | --- | --- | --- | --- | --- |
| 1 | 288 × 196 | 4 | 0.3474 → 0.2963 (−14.7%) | Zero different pixels in three pairs | 0.1 → 0.2 ms / 0.1 → 0.1 ms |
| 2 | 475 × 323 (DPR capped at 1.65) | 4 | 0.4173 → 0.3903 (−6.5%) | Zero different pixels in three pairs | 0.1 → 0.1 ms |

After warming up, we alternated 25 pairs from `renderer.render()` to `gl.finish()`. Timer resolution, overlapping runs and small view make this unsuitable as speed/FPS evidence. A native scene of 15 draws gets one optional composite and is not redrawn except in recovery. Projection matrix and DOM sign text, position and size match in both modes. Fine axis-aligned center pixels (312/924) and uniform backgrounds (182/529) match exactly at each DPR. Forced copy failure produces zero changed pixels; `WEBGL_lose_context` verifies the option can reactivate after real context loss and restoration. Other resolutions, devices and distant textures can differ. A differing neighbor distribution increased some maximum errors against the HR reference, e.g. DPR1 maximum 8-bit channel error 56 → 61.

| DPR1 still | DPR2 (1.65 cap) moving |
| --- | --- |
| [Native](../renders/spatial-aa-dpr1-native.png) · [Edge](../renders/spatial-aa-dpr1-edge.png) | [Native](../renders/spatial-aa-dpr2-motionNative.png) · [Edge](../renders/spatial-aa-dpr2-motionEdge.png) |

[Raw measurements](measurements/spatial-aa-measurements.json) · Reproduce:

```sh
node --test tests/spatial-aa.test.mjs
CHROMIUM=/path/to/chromium SPATIAL_AA_CAPTURE_DIR=/tmp/spatial-aa node tests/measure-spatial-aa.ts
```
