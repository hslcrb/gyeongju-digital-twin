# Gyeongju Digital Twin work plan

[Source](PLAN.ko.md) · English · [日本語](PLAN.ja.md)

1. Keep the entire city in one coordinate system. Use the land and island boundaries of Gyeongju (municipality code 47130) to set the DEM extent from the western mountains to the East Sea. Clearly distinguish background outside the city as exploration context only.
2. Use public map geometry for roads and railways wherever possible and organize it against the city boundary. Create separate collections for the publicly mapped building outlines and alleys of Hwangnidan-gil and for the gateway shape at the actual Gyeongju Tollgate site.
3. Put Hwangnidan-gil, Daereungwon, Cheomseongdae, Woljeonggyo, Donggung Palace and Wolji Pond, Bulguksa, Seokguram, Bomun, Gyeongju Station and the East Sea coast in the same scene. Distinguish point markers from modeled exteriors. Do not claim to have reproduced unverified surveyed dimensions or interiors.
4. Blender is the single editable source. Export GLBs from that scene for the static TypeScript/Three.js viewer. Use no runtime mapping API. Verify builds and loading in a real browser rather than guessing at imagery or frame rates by device.
5. Preserve the existing record of the switch to private visibility and the repository's state. If site hosting is set up, do not release public asset URLs before confirming authentication.
