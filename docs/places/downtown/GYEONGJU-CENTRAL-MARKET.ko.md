# 경주 중앙시장: 화랑로 북편 외관과 야시장 입구

민트빛 부채꼴 아치와 얇은 리브, 파란 철제 루버, 붉은 입체 한글, 기둥과 얕은 차양막을 각각 Blender 메시로 만들었다. ‘중앙야시장’ 표지와 공개 보행면도 별개 메시다. 간이 외부 매대와 벽화는 분위기를 보여주는 도식이며 점포 배치도·실내·비공개 동선이 아니다.

![경주 중앙시장 북편 입면 Blender Cycles 렌더](../../renders/gyeongju-central-market-exterior.jpg)
![중앙야시장 입구 Blender Cycles 렌더](../../renders/gyeongju-central-market-gate.jpg)

## 확인한 것과 근사한 것

- [경주시 문화관광: 중앙시장](https://gyeongju.go.kr/tour/page.do?mnu_uid=4826)의 주소는 금성로 295. [시 공개 사진](https://www.gyeongju.go.kr/upload/content/thumb/20200629/FE34D730E5024104B59B30C670B7032E.jpg)에서 색과 아치 종류를 확인했다. 업로드 경로는 2020년 6월이며 최근 도색 상태를 확인한 자료는 아니다.
- [2022년 경주시정뉴스](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&pageNo=1&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=246931&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-12-31&step=258)에서 화랑로 북측 기존 아케이드는 75m, 금성로 동측 정비 사업은 90m로 구분한다. 모델은 그 가운데 62.4m짜리 북편 외관이라 75m 전부나 동쪽 90m가 아니다.
- [경주시 매거진 중앙야시장](https://www.gyeongju.go.kr/webzine/GJstory/vol149/html/sub3-2.html), [한국관광공사 열린관광](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc6715a7-13dc-4ea2-9ec7-f8be5600993b)에서 공개 입구·접근 방향을 확인했다. 표지의 세부 재료나 정확한 이격 거리는 비례 근사다.
- [OSM 477075259](https://www.openstreetmap.org/way/477075259) 시장 부지, [1414187048](https://www.openstreetmap.org/way/1414187048) 북편 윤곽, [1167540438](https://www.openstreetmap.org/way/1167540438) 공용 보행로를 사용했다. © [OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright). 모델 기준점 약 35.8445657°N, 129.2062394°E. 상호·실사진·다운로드 텍스처를 내장하지 않았다.

## 재현과 검증

시장 GLB를 정상 적재한 뒤에만 기존 도시 합성의 벽·지붕 중 보정 창 `[-0.46113, -1.40388, -0.39811, -1.39560]` 안의 중복 부분을 제외한다. 바로 옆 지형·일반 도로에는 적용하지 않는다. 새 보행 포장은 기존 도시 지면보다 약 3.4cm 위다. 기준 원본과 대조해 포장 정점 414개를 검증했다. Blender 60개 메시와 Triangles 34,139, 웹 GLB 약 569KB. 현장 측량이나 운용 안내가 아니다.

```sh
blender -b --python-exit-code 1 -P scripts/build-central-market.py -- out/city-detail.blend out/central-market
npx --no-install gltfpack -i out/central-market/gyeongju-central-market-city-raw.glb -o assets/gyeongju-central-market-city.glb -cc -kn -ke -noq
node --test tests/gyeongju-central-market.test.mts
```

출력 원본은 도시 작업의 편집용 Blender 파일에서 `terrain/land`를 읽는다. 원근 렌더용 길 건너 바탕과 스튜디오 소품은 GLB에서 제외했다.
