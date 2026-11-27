# Close-up exteriors of Hwangridan-gil and Gyeongju heritage sites

[Source](PHOTO-EXTERIORS.ko.md) · English · [日本語](PHOTO-EXTERIORS.ja.md)

Use the regional map to find places and routes. For a close look at a building, open its own model, based on real photographs and published dimensions. No façade or material set was copied from one site to another.

| Model | Exterior features you can see | Scope notes |
|---|---|---|
| Hwangnamgwan | Poseok-ro lobby, open main gate, two-story timber façade | [Hwangnamgwan](../places/downtown/HWANGNAMGWAN.ko.md) |
| Hwangridan-gil Living Culture Center | Front as renovated in 2026, glass balcony, tiled eaves, round columns, stairs and ramp | [Living Culture Center](../places/downtown/HWANGRIDAN-CENTER.ko.md) |
| Cheomseongdae | Two-tier base, 27 courses of stone, open window and well-frame top | [Cheomseongdae](../places/downtown/CHEOMSEONGDAE.ko.md) |
| Woljeonggyo Bridge | Piers and pavilions, roofed timber gallery, limited setting on both banks of the Namcheon | [Woljeonggyo](../places/downtown/WOLJEONGGYO.ko.md) |

## Web behavior

The viewer does not fetch all exteriors at startup. It loads one regional GLB first and fetches the independent GLB for each selected place from the same origin. Selecting the same place again reuses the asset already downloaded in the page. Close the detailed view to return to the city. During close-ups the regional model is hidden so its rough outlines do not overlap the photo-based exteriors. A seamless walking mode between regional and site layers was not part of this change.

The Blender sources include editable materials and render cameras. Only the compressed Meshopt GLBs are used on the web. Original reference photographs were not republished. Areas lacking measured dimensions are marked separately in the scope notes. This work did not change production deployment or access policy.

## Verified in the same review build

| New detail asset | GLB delivered to the browser |
|---|---:|
| Living Culture Center | 1,049,948 B |
| Cheomseongdae | 153,504 B |
| Woljeonggyo | 1,786,028 B |

- Node tests: 21/21. Inspecting the final GLBs verified the transparent railings and slope height changes at the Living Culture Center; Cheomseongdae’s opening and height; and Woljeonggyo’s pier count and 66.15 m deck length.
- TypeScript and Vite builds passed. At 1280×850 and 390×844 in Chromium, only the regional GLB loaded initially, each exterior GLB loaded after its button was selected, and the viewer returned to the whole city. The regional GLB was an existing locally regenerated asset. These checks did not measure production URL performance or test authenticated production behavior.
