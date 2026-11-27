# Gyeongju building and apartment footprints: comparing existing data, candidates for gaps, and modeling criteria

November 27★, 2026. A city scene containing building meshes is not the same as having independent observations for every building in the city. This first stage obtains citywide building candidates. It does not claim that new models of all buildings are complete or deployed.

## Sources and criteria

1. [Geofabrik South Korea OSM](https://download.geofabrik.de/asia/south-korea.html) snapshot, replication timestamp **2026-11-24 21:21:23 UTC**, sequence 4503. The existing administrative polygon for Gyeongju code 47130 constrains representative points. We collected closed OSM ways and multipolygons. Buildings under construction, demolished or proposed buildings, ruins, and detached roof-only features are not counted as current buildings. OSM geometry is **© OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)**.
2. [Gyeongju apartment inventory](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1603&pageNo=1&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=318046&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchEDate=9999-12-31&step=258), [Public Data Portal 15052317](https://www.data.go.kr/data/15052317/fileData.do). The XLSX obtained from city hall and dated 2026-01-31 contained **246 numbered rows**. One row does not represent one block. Rows may split the same development and may include mixed-use or small multi-unit housing; we therefore do not describe them as “246 apartment complexes.” We kept only the complex, partial location, road-name address, floors and block counts.
3. [Ministry of Land, Infrastructure and Transport integrated GIS building data](https://www.data.go.kr/data/15083092/fileData.do) is an official candidate for supplementation, listed as SHP under Korea Open Government License Type 1. The VWorld request returned 503 and we did not obtain an unauthenticated Gyeongju geometry file. We did not substitute OSM and claim to have acquired the complete official register. If official geometry becomes available, it will be clipped to the administrative boundary and added as a comparison reference for other sources.

## Gyeongju OSM geometry obtained for this review

- **7,814** valid building footprints met the criteria; OSM explicitly tags 824 of them as `building=apartments`. A physical footprint does not map one-to-one to an apartment unit in an administrative inventory.
- The baseline is three existing files: regional, downtown detail and Gampo. As with the downtown generator, we clip to its window and count only footprints over 8m² in the downtown base. For Gampo, we look only at the building entries in the existing asset. When the current website requests each file and how individual facility models remove original geometry remain separate verification steps.
- The three sets have **4,069 unique original OSM IDs** combined. Regional has 2,189 records, downtown 4,000 and Gampo 63; their sum is greater because of overlap.

| Category | All | Tagged as apartments |
|---|---:|---:|
| Same source ID, matching geometry (IoU ≥ 90%) | 4,020 | 90 |
| Same source ID, outline needs validation | 38 | 4 |
| No match in the three baseline files | 3,756 | 730 |
| Significant area overlap with another ID | 0 | 0 |

IoU divides the intersection area of two footprints by their union area. If, for example, an outline is clipped at the edge of a downtown asset, the same building can still have a low IoU. We do not treat them all as errors or automatically replace them. “No match” can include places with an existing hand-authored GLB, places in another area asset, actual demolitions or outdated map errors. It does not mean “730 apartment blocks are missing on screen.” The presence of source data also does not imply that accurate heights, materials and openings are in the model.

## How to apply improvements, and what did not work

We first considered immediately extruding every unmatched ID. But because the existing downtown file groups many outer walls into a single mesh group and handmade buildings can load as separate GLBs at the same location, a simple “missing” comparison can double walls. Shadows, near/far toggling and alignment with road elevations can all break. We therefore save the results as a candidate queue and review actual buildings in this order only:

1. Examine the public exterior in on-site photos and separately document what can be inferred about entrances, windows, finishes and upper floors. Do not copy original photos or personal information into the project.
2. Compare the original ID's footprint, address, public floor count and building register. If a floor count is unavailable, do not invent it as an observed value. For uphill or sloping sites, first verify road elevations and differences in terrain reference levels.
3. Check the actual GLB roof and floor projections against the building footprint; begin Blender mesh work with candidates that do not overlap adjacent roads or layers. Give simple massing and researched exteriors separate quality labels in missing areas.
4. Once the target position is confirmed, replace only that one building in the existing asset. Do not force a replacement that makes a new building appear to float if its baseline building, roads or forest are not ready in the scene. Retain actual before-and-after renders from the same camera and regression checks.

## Code and data

- [Derived database of Gyeongju OSM footprints](../../data/gyeongju-buildings-20261124.odbl.json.gz), [comparison database and official city inventory fields](../../data/gyeongju-building-coverage-audit.odbl.json.gz), [numerical summary](../../data/gyeongju-building-coverage-summary.json).
- [OSM extractor](../../scripts/extract-gyeongju-buildings.py), [comparison tool](../../scripts/compare-gyeongju-buildings.py). Uses Python PyOsmium and Shapely 2.x; point them at the existing Gyeongju boundary file, city XLSX and Geofabrik PBF as local inputs. The app does not download this list separately when a visitor connects.
- Add only verified Blender/web coordinates, materials and renders to the development log. Do not label unverified exteriors as perfect.
