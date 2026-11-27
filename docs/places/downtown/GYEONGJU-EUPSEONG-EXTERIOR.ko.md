# 경주읍성: 향일문과 동성벽 일부

본보기는 옛 사대문을 모두 복원한 가상 읍성이 아니라, 지금 경주 도심에서 볼 수 있는 **2018년에 복원된 동문 향일문**과 문 양옆의 짧은 동성벽 및 바깥쪽에 보이는 낮은 옹성 돌담이다. 국가유산청 및 경주시는 옛 동벽 일부 약 50m가 남아 있었고 2018년에 향일문과 동성벽 324m 구간 정비를 마쳤다고 설명한다. 이 모델은 후자의 전체 길이를 표현하지 않으며 새 석재와 옛 석재를 블록 하나씩 판별하지 않는다. OSM에서 별도로 표시한 발굴지와 향후 정비 예정 부지는 담지 않았다.

곡면 기와 지붕, 적색 목기둥, 청록 계열과 황토색의 단청 무늬를 별도 표면 메시로 제작했다. 시 공식 사진의 현판은 왼쪽에서 오른쪽으로 보면 **門日向**이며, 현장 사진을 복사하지 않고 별도 글자 메시를 만들었다. 회갈색 화강석 홍예와 정면의 검은 벽돌 난간은 분리 편집할 수 있다. 실제 열림·폐쇄 상태를 단정하지 않도록 홍예 안쪽에는 장식 없는 불투명한 외관용 막음을 둔다. 보행·개폐·내부 관람, 성벽 위로 연결되는 시설, 성곽 전체 역사적 복원은 없다.

## 자료와 범위

- [경주시 문화관광: 경주읍성](https://www.gyeongju.go.kr/tour/page.do?chaNo=3269&cmd=2&mnu_uid=4798), [시의 공개 정면 사진이 있는 영문 일정](https://www.gyeongju.go.kr/tour/eng/page.do?mnu_uid=2763), [국가유산 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333700960000&ctptUid=13898859674283300719): 복원 시점, 외관 및 형태의 근거. [국가유산진흥원 공개 자료](https://www.kh.or.kr/brd/board/715/L/menu/373?bbIdx=117583&brdType=R)에서 2018년 정비 완료 항목을 보조 확인했다.
- [OSM 문루 건물 1136622202](https://www.openstreetmap.org/way/1136622202), [동성벽 1136622197](https://www.openstreetmap.org/way/1136622197), [바깥쪽 돌담 1136622199](https://www.openstreetmap.org/way/1136622199), [1136622200](https://www.openstreetmap.org/way/1136622200), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 항공에서 지상 방향과 범위를 대조했다. © OpenStreetMap contributors.
- 담장 높이, 석재 크기·색, 글씨체, 단청 반복, 기와 곡률은 참고 사진에서 해석한 렌더링 근사다. 연결부의 폭과 높이를 실측한 자산이 아니며, 원본 사진·항공영상은 재배포하거나 GLB 텍스처로 넣지 않았다. OSM [읍성 발굴지 1167540449](https://www.openstreetmap.org/way/1167540449)는 본 모델과 다른 구역이다.

## 실제 도시 지형과 프록시

- WGS84 중심 35.847237, 129.213617. 경주 프로젝트 원점에서 동쪽 235.9221m, 북쪽 1694.2771m. 도시 DSM의 시각 높이 85.4351m를 씀. 도시 뷰어의 기존 2배 고도 정책 때문에 Place 고도는 42.7175m를 지정한다. 현장 표고를 발표하는 수치가 아니다.
- 개별 성벽들의 형태는 도시 상세 DSM에서 점별로 높이를 얻고, 둔덕 아래로 아주 조금 연장해 지면에 닿도록 만들었다. 기존 도시 상세 지형을 바꾸지 않는다. 실제 남쪽 굽은 도로와 동쪽 도로를 덮지 않도록 면을 짧게 끝냈으며 새 도로·동선을 추가하지 않았다. 원자료에서 대표 정점과 측면 도로 중심선의 최소 거리는 약 10.3m(OSM 42436119)였으며 도로 폭 실측값을 뜻하지 않는다.
- `city-detail.glb`에는 이미 새 자산과 겹치는 OSM 1136622202 일반 건물이 있다. 배포용 바이너리의 정점·높이·재질과 그 주변 OSM 소유 후보를 다시 대조하여 **벽 16개 + 지붕 6개 삼각형**의 소유권을 확인했다. GLB의 인접 건물·지붕 정점과도 대조했으며, `[.2298,-1.7026,.2426,-1.6835]` 구간에 이 22면만 전부 포함되고 부분 교차 삼각형은 없다. 현재 GLB에 한해 검증된 값이므로, 다른 SHA에 같은 면 번호를 그대로 적용하지 않는다. `data/eupseong-proxy-triangles.json`의 SHA, 프록시 검증 면수, 인접 후보, 마스크를 참조한다.
- `scripts/derive-eupseong-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz <후보 출력>`, `node scripts/derive-eupseong-proxy-triangles.mjs assets/city-detail.glb <후보 출력> <검증 출력>`으로 기존 도시 원자료를 사용해 재도출한다. 지역 건물 후보는 임시에만 저장한다. 건물 프록시만 가리고 도로·공원·지형의 GLB는 원상태를 유지한다.

## 제작과 확인

장소 키는 `gyeongju-eupseong`, 초점은 `gyeongju-eupseong-focus`. 배포 파일은 `assets/gyeongju-eupseong-exterior.glb`, 편집 소스는 `out/native/gyeongju-eupseong-exterior.blend`. [Noto Serif CJK Bold](https://github.com/notofonts/noto-cjk) 시스템 폰트에서 `pyftsubset ... --font-number=1 --text=門日向 --output-file=plaque.otf`로 특정 글자만 빌더의 `--plaque-font`에 제공한다. 폰트 파일을 배포하지 않고 변환된 글자 메시만 포함했다.

`node --test tests/gyeongju-eupseong-exterior.test.mjs`는 실제 Three.js Meshopt 로딩, 건물 좌표·문 외관 막음, 짧은 담장 구간 3개의 실제 도시 DSM 접지 24점, 프록시 바이너리와 정점 인덱스 체크섬 및 해당 22면만 제거되는 조건을 확인한다. 도시 상세 GLB가 다른 경로에 있으면 `EUPSEONG_PROJECT_CITY`로 지정한다. Cycles의 배경은 도시 지형 높이만 샘플한 검증용 연출로, 실제 주변 건물이나 풍경을 렌더한 것은 아니다.

| 향일문 | 동성벽·옹성 일부 |
|---|---|
| ![향일문 정면 측각 렌더](../../renders/gyeongju-eupseong-hyangilmun.jpg) | ![동성벽과 향일문 측상방 렌더](../../renders/gyeongju-eupseong-east-wall.jpg) |

[편집 가능한 Blender 11회차 원본](../../../models/night11-full/README.md). 현재 운영 통합은 큰 영역에 사각 마스크를 적용하는 대신, 체크아웃의 실제 도심 파일에서 향일문의 소유 면 22개를 재판별해 기존 두 장소의 정확한 면 교체에 합산한다. 과거 사각형 검증 자료는 위치에 다른 건물이 없어야 한다는 독립적인 검수 증거로만 남긴다. 도심 GLB나 향일문이 빠졌거나 기준 파일 검증에 실패하면 기존 모형을 유지한다.
