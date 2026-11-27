# 11.27★ Development notes: Hwangnidan-gil paving

[한국어](POSEOK1068-PAVING.ko.md) · [日本語](POSEOK1068-PAVING.ja.md) · [Evidence and renders](../../transport/POSEOK1068-PAVING.en.md)

The first decision was not material choice but separating two streets. The city's 2022 side-street photograph shows dark irregular paving and pale joints through the middle of the lane, while a 2026 on-location photograph shows a main-road asphalt lane beside a curb and rectangular sidewalk blocks. We projected the city's original EXIF coordinates onto the existing public map and checked the nearby road against Poseok-ro 1068beon-gil. Neither the whole road nor the background buildings could be inferred from that photo.

The coarse regional mesh, the city-detail roads, and the current central road tile overlap here. Sitting the tiles on the lower city layer would make them disappear under asphalt as the road network streamed in. Instead we decoded the current central tile and fitted the 18 m bay to four original triangles, away from junctions. Dense checks from end to end also looked for nearby building proxy intrusion. The renders use existing city context and isolate the paving change, not the façades.

The first render made the joints too thin and dark, so we widened the gaps and lightened the joint bed. Lengths, chamfered corners, widths, and vertex colour were varied before repeating the low-angle inspection. The environment's Blender lacked OpenImageDenoise and failed before saving, so both matched views were rerun with the same 18 undenoised Cycles samples.

We kept the 890 shapes real but grouped the stone, joint bed and two paint strips into four draws. Meshopt packing with 16-bit position quantization reduced the direct Blender export from about 3.09 MB to 516,244 bytes. Automated checks decode the packed vertices again. Original asphalt stays active for walking and flight; we do not add thousands of decorative triangles to collision queries.

```mermaid
flowchart LR
    A["City photo and public map"] --> B["Bounded bay"]
    R["Current road GLB"] --> F["Four triangles / 7,421 checks"]
    B --> M["Blender relief"]
    F --> M
    M --> T["Packed mesh / decoded fit checks"]
    T --> G{"Road tiles and SHA-256 match?"}
    G -->|Yes| Z["Show paving"]
    G -->|No| U["Keep original road"]
```

The main-road curbs and sidewalk blocks need their own model. Gutter alignment, painted text, stone construction method, and pavement beyond this bay require different viewing angles or survey evidence.

## Follow-up: the main-road sidewalk

We kept the main asphalt and added an 11 m bay of 744 rectangular pavers and 18 curb units on the western sidewalk near number 1089. The photo, address, and public alignment were checked separately from the two original asphalt triangles and 4,551 contact probes. A decoded GLB test exposed the unnamed child under the support node, so we registered only the named substrate for walking and kept the lane height unchanged. [Evidence, section diagram and matched renders](../../transport/POSEOK-MAIN-SIDEWALK.en.md)

## Production and verification boundaries

Cloudflare Pages deployed alley commit `c4207b3` at 20:06:48 KST and main sidewalk commit `76ac5bd` at 20:14:13 KST. Both public URLs opened without login, their same-origin JavaScript included the correct feature, and the served GLBs matched the exact SHA-256 values: 516,244 bytes (`2ce17c7967ed…`) and 214,824 bytes (`848ca7f54731…`). Production verification covers asset delivery; local Chromium and decoded tests independently covered rendering and the walking regression. The combined default suite passed 589 tests with no failures; two historical checks requiring optional files were skipped.

[Live alley](https://twin.gyeongju.rhee.life/?place=poseok1068-road-paving) · [Live sidewalk](https://twin.gyeongju.rhee.life/?place=poseok-main-sidewalk) · [Alley PR #158](https://github.com/hslcrb/gyeongju-digital-twin/pull/158) · [Sidewalk PR #159](https://github.com/hslcrb/gyeongju-digital-twin/pull/159)
