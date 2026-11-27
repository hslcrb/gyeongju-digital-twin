# 개발기: 황성공원 기존 솔숲과 공개 산책로


![기존 공원 솔숲과 공개 길의 Cycles 렌더](../../renders/hwangseong-park-overview.jpg)

[갈림길](../../renders/hwangseong-park-walk.jpg) · [솔잎 확대](../../renders/hwangseong-park-needles.jpg) · [실제 브라우저](../../renders/hwangseong-park-browser-desktop.jpg) · [390px](../../renders/hwangseong-park-browser-mobile.jpg) · [원거리](../../renders/hwangseong-park-browser-far.jpg) · [숲길 눈높이](../../renders/hwangseong-park-browser-trail.jpg)

경주 도심 황성공원에서 **기존 솔숲과 혼합 수관이 이어지는 일부 공개 구간, 산책로와 실제 갈림점**을 추가했다. 운동장, 예술의전당, 도서관, 동상, 공원 운영·부대시설과 새로 조성된 도시바람길숲 전역은 범위가 아니다.

## 공개 자료를 Blender 지형에 맞추기

- [경주시의 황성공원 여름 사진과 설명](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4690)과 [황성공원 관광 안내](https://search.gyeongju.go.kr/tour/page.do?area_uid=105&cmd=2&code_uid=1010&listType=&mnu_uid=2296&sortKwd=&srchKwd=), [경주시 공원 조성계획도의 배치·항공 참고](https://www.g2b.go.kr/pn/pnp/pnpe/UntyAtchFile/downloadFile.do?bidPbancNo=R26BK01352612&bidPbancOrd=000&fileSeq=3&fileType=&prcmBsneSeCd=05), [한국관광공사 공개 안내](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc2b4c6a-389f-4247-afba-e6f41268cf4b)를 대조했다. 풍성한 오래된 소나무, 섞여 있는 낙엽수, 길가의 낮은 맥문동을 사진의 시각 자료로 삼았다. 이 모델은 시설 전체나 [2026년 도시바람길숲 사업](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=318683&parm_mnu_uid=1334&step=258)의 조성 구간을 재현한 것이 아니다.
- [OSM 황성공원 545261145](https://www.openstreetmap.org/way/545261145)와 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 레벨 18을 겹쳐, 기존 수관 6조각 약 3.02ha를 따로 판독했다. 공원 밖과 도로·건물 바닥·운동장·동상 주변을 잘라 제외했다. 산책로 5개 공개 선형의 합은 약 422.5m다. [535902975](https://www.openstreetmap.org/way/535902975)의 지도에 기록된 아스팔트는 그대로 유지했고, 다른 세부 노면은 미표기라 중립적인 흙·다짐길 시각 근사로 두었다. [535888361](https://www.openstreetmap.org/way/535888361)과의 실제 공공 갈림만 표시했다. 폭·표면 색은 현장 측량이 아니다. © OpenStreetMap 기여자, ODbL 1.0. 결과물에 원본 사진이나 항공 타일을 넣지 않았다.
- 현재 경주 디지털 트윈의 지역 DSM GLB를 직접 디코딩해 쓴 실제 게임 월드 높이에 모델을 붙였다. 가장 가까운 작업 면에서 기존 시민운동장 외곽은 약 119.9m, 예술의전당 본체는 약 683.4m 떨어진다. 기존 지역 지형·도로·운동장·예술의전당의 모델을 수정하거나 잘라내지 않는다.

## 수목과 하층 초본

혼합 숲에 소나무형 335, 넓은 잎 수목 24그루를 대표 배치했다. 숲을 관통하는 알려진 경로는 비웠으며 개별 줄기의 실제 위치·품종·수령을 주장하지 않는다. 같은 뿌리와 자세를 보존하는 74개 낱 묶음에서 먼 거리의 열린 가지와 엽군을 가까이에서 연결된 줄기, 나뭇결 명암, 실제 바늘잎과 넓은 잎 메시로 바꾼다. 구형 덩어리나 카메라를 바라보는 숲 이미지가 아니다. 좁은 길가의 초본 507포기는 시청 여름 사진에서 보이는 팔레트의 **8월 계절 예시**임을 별도 표기한다. 지금 피었다는 의미가 아니며 현실의 식재 경계를 보고하는 자료가 아니다.

자산이 정상적으로 장착된 뒤에만 이 6개 경계 내부의 중복 전역 ESA 식생 샘플을 제외한다. 실패 시 원래 전역 식생으로 남는다. 낮은 폴리곤 수관은 약 780m까지, 작은 꽃·엽군은 약 170m까지 쓰고 그 너머에서도 같은 숲 바닥의 색상과 경계는 유지된다. 묶음마다 다른 전환 거리와 6m 여유로 한꺼번에 붙지 않는다. Near/Far가 읽는 포기 행렬은 동일하다.

GLB는 1,360,544 B, 이미지 텍스처 없음. 색과 법선만 정규화 8비트로 줄였고 위치와 근·원거리 행렬은 그대로 Meshopt 압축했다. 테스트 3개로 공원 영역, 원래 도로 표기, 다른 시설과의 비중첩, 모든 866개 뿌리 점과 근·원거리 행렬, 마스크 경계를 검증했다. 같은 지역 GLB와 새 자산을 사용하는 로컬 Chromium의 데스크톱 및 폭 390px 모바일에서 직접 열어 봤고, 무관한 상세 레이어는 검수에서 생략했다. 갈림으로 이동한 820px 검수 화면은 OSM 교점 전 22m의 실제 길 위 1.92m 높이에서 보았다. 검수 시점의 숲 묶음은 근경 갈림 9/65, 데스크톱·390px 솔숲 0/74, 멀리서 0/60, 경주시 전역 0/0이었다(상세/간결). 별도로 실제 ESA 데이터를 켠 뒤 이 모델만 차단하면 전역 대표 수목 38,293개가 남고 정상 장착 때만 38,292개인 것을 확인했다. 이 숫자는 현지 나무 집계가 아니다. 실제 출시나 현장 접근성·FPS 측정이 아니다.

## 재현

```sh
node scripts/extract-hwangseong-park-terrain.ts /path/to/gyeongju.glb raw/regional.json
PYTHONPATH=/path/to/shapely python scripts/extract-hwangseong-park.py /path/to/site.osm data/gyeongju-civic-stadium-exterior.json data/gyeongju-arts-center-exterior.json data/hwangseong-park-woodland.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-hwangseong-park.py -- data/hwangseong-park-woodland.odbl.json raw/regional.json models --render
node scripts/pack-hwangseong-park.mts models/hwangseong-park-woodland.raw.glb assets/hwangseong-park-woodland.glb
node --test tests/hwangseong-park-woodland.test.mjs
```
