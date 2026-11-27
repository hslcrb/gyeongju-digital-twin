# Apartment pilot · Hwangseong Hyundai Phase 1, Buildings 101 and 102

[Source](HWANGSEONG-HYUNDAI1-HOUSING.ko.md) · English · [日本語](HWANGSEONG-HYUNDAI1-HOUSING.ja.md)

This pilot covers Hwangseong Hyundai Phase 1 at 533 Hwangseong-dong, 27 Yongdam-ro 92beon-gil, Gyeongju. It does not cover all city apartments. Two evidence-backed buildings fill missing outlines in the existing world coordinates; undocumented detail is not invented.

## Matching the address and the two buildings

- The [city approved apartment inventory](https://www.gyeongju.go.kr/open_content/ko/page.do?step=258&parm_bod_uid=318046&mnu_uid=1603), January 31, 2026, row 71 lists Hwangseong-dong 533 and one more parcel, Hyundai Phase 1, two 15-story buildings and 240 units, completed December 14, 1991. This establishes the complex and counts, not building locations, elevations, or measured heights. The K-apt-based 15 Hwangseong-ro 27beon-gil address also relates to the complex but was not used as the model origin.
- The [public building register aggregation](https://aptchu.com/apt/47130-44) puts both Buildings 101 and 102 at 15 stories and identifies shops and management buildings separately. The north–south relationships in the [complex work notice on the Korea Housing Managers Association website](https://hyundaehousing.com/board/index.php?boardDataId=2014112000H&boardId=info01&boardMode=view&boardSeq=001OR&boardThread=&cpage=60&f_search_account=&f_search_string=&f_search_type=&mode=) put 102 north and 101 south. The notice is from 2014 and did not inform present paving or parking markings.
- [OSM Building 101 outline 1237482912](https://www.openstreetmap.org/way/1237482912) is a southern asymmetrical L; [Building 102 outline 1238729751](https://www.openstreetmap.org/way/1238729751) is a long northern rectangle. Both 2026-11-24 Geofabrik polygons were tagged apartments and 15 stories. [Public aerial imagery](https://www.google.com/maps/@35.8662400,129.2123,19z/data=!3m1!1e3) corroborates the major silhouettes, relative placement, and green flat roofs. Tall roofs lean in the image, so roof pixels were not forced into ground footprint georeferencing.

## What changed

The downtown detail tile does not reach this site and supplied no accurate outline. We hash-pinned the regional city model, old-town model, central road tile, and street-furniture GLB, then compared 96,529 projected triangles near the buildings. None of the checked outlines or road surfaces crossed the two plot reference polygons. No existing building proxy needed removal and no road mask was added. Outside the downtown detail tile, the base remains the regional DSM. This does not verify other road loading conditions or citywide coverage.

| Item | Position and form | Checked versus assumed |
| --- | --- | --- |
| Building 101 | South, L-shaped outline | Unchanged OSM outline and 15 stories; 40.2 m base-to-roof is assumed. |
| Building 102 | North, long rectangle | Unchanged OSM outline and 15 stories; 40.2 m base-to-roof is assumed. |
| Roof and exterior | Flat green roof, neutral cladding | Roof form and color family verified with aerial imagery. Wall color and trim thickness are neutral display values. |
| Omitted | Windows, balconies, entries, roof equipment, shops, guard or management buildings, parking | Insufficient evidence or out of shell scope. No furniture, residents’ information, or interior fixtures. |

The 15 floors are documented. We chose 2.68 m per floor for a 40.2 m proportional height; measured height, evacuation height, unit numbers, and balcony forms were not guessed. The Blender source separates shells and bases, so the exterior can be refined if photographic evidence is found.

## Day and night from the same camera

![Day: existing regional terrain and roads](../../renders/hwangseong-hyundai1-day-before.jpg)
![Day: both building envelopes added](../../renders/hwangseong-hyundai1-day-after.jpg)

![Night: existing regional terrain and roads](../../renders/hwangseong-hyundai1-night-before.jpg)
![Night: both building envelopes added](../../renders/hwangseong-hyundai1-night-after.jpg)

Blender Cycles uses the same camera per comparison, changing only building visibility. The dim blue night lighting shows exterior form, not actual lights, streetlamps, or individual windows. This comparison is separate from weather and time integration. The southern L and northern rectangular roof read distinctly even with a similar camera and lens.

## Terrain and verification

- Existing regional terrain heights sampled about every 1.25 m ground the bases. Around Building 101 the change is about 1.85 m; around 102 it is about 1.45 m. Shell bottoms are level, thin bases follow the slope. Terrain heights and roads are unchanged.
- Final Meshopt GLB: 11,592 bytes and 700 triangles. The actual compressed model’s 334 footing vertices end about 14 cm beneath existing terrain. The 183 roof-interior rays and 456 exterior void rays checked that the L-shaped recess remains empty.
- Fifty nearby virtual forest roots were checked and zero lie inside either polygon. No forest or road masks were added. These are exterior shapes for an outdoor camera, not paths, access, or collision physics.

## Reproduction

```sh
node scripts/unpack-world-glbs.mts /tmp/hs-housing-stage gyeongju.glb road-network-central.glb
blender -b --python-exit-code 1 -P scripts/build-hwangseong-hyundai-housing.py -- --plan data/hwangseong-hyundai1-plan.json --terrain /tmp/hs-housing-stage/gyeongju.glb --repo "$PWD" --out /tmp/hs-housing-pilot
npx --no-install gltfpack -i /tmp/hs-housing-pilot/hwangseong-hyundai1-raw.glb -o /tmp/hs-housing-pilot/hwangseong-hyundai1-exterior.glb -cc -kn -ke -vpf -vn 12
blender -b /tmp/hs-housing-pilot/hwangseong-hyundai1-pilot.blend --python-exit-code 1 -P scripts/render-hwangseong-hyundai-housing.py -- /tmp/hs-housing-stage /tmp/hs-housing-pilot
node --test tests/hwangseong-hyundai1-pilot.test.mts
```

OSM outlines © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Source photos inform shape and roof color; no files or projected textures are included. The [plan data](../../../data/hwangseong-hyundai1-plan.json) records the official file SHA, row number, and original OSM ways. Future batch building generation should not duplicate the same two ways.
