# 황리단길 포석로 상점 외관 3곳 · 1차 기록

> 현재 입면과 낮·밤 재현, 새 제작 명령은 [2차 기록](HWANGRIDAN-DAY-NIGHT.ko.md)을 참조한다.

## 범위와 지도 배치

황리단길 도심 모델의 무명 건물 외곽 위에 상점 세 곳의 외관을 배치한다. 별도의 전시용 원점에 뜨는 장식이 아니다. 기존 OSM 건물 외곽을 선택하고 같은 원점, 투영과 높이 함수에서 Blender 메시와 GLB를 만든다. 포석로 원본 중심선 OSM [1000945164](https://www.openstreetmap.org/way/1000945164)를 대조하여 황남쫀드기는 도로 동쪽의 서향 입면, 1083 경주 황금십원빵과 가배향주는 도로 서쪽의 동향 입면으로 잡았다. 주소 좌표와 폴리곤은 서로 대체할 수 없는 자료다. 주소 핀이 보행 공간 또는 건물 뒤쪽에 찍혀 있으면 지번과 근접 외곽을 대조하고 건물의 도로 쪽 긴 변에 외관을 놓되, 추정이라는 점도 유지한다.

| 모델 | 주소·자료 | 적용한 형상 |
| --- | --- | --- |
| 황남쫀드기 | 포석로 1078, 황남동 283-2. [한국관광공사 점포 사진](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a8264a27-3b43-4d3a-9f9b-d1312b293148), [도로명 주소·건물번호 사본](https://findby.co.kr/details/38166-471303305063-st-652b3d998c641f9e389cc302), [현장 사진 2026년 6월](https://gosary.tistory.com/449), [OSM 1480931697](https://www.openstreetmap.org/way/1480931697) | 왼쪽 목판, 목제 배식 창, 붉은 하부, 청회색 기와 골과 둥근 서까래 끝, 주문 창 위의 별도 문자와 가로 간판. 다른 황남쫀드기 지점 사진을 이 외관과 합치지 않음. |
| 경주 황금십원빵 | 포석로 1083, 황남동 278-1. [주소가 일치하는 2024년 사진](https://www.diningcode.com/profile.php?rid=6gSqby0EyG05), [주소와 1층 공개 요약](https://www.zimssa.com/real-estate/4713011000102780001009702), [OSM 1480372693](https://www.openstreetmap.org/way/1480372693) | 노란색 전면, 두 개의 배식 구획과 가운데 기둥, 목판 박공과 회청 지붕선. 본점이라는 표현이 검색되는 다른 포석로점은 사용하지 않음. 10 숫자 원형 표찰은 단순 모티프이며 실제 화폐 도안을 복제하지 않음. |
| 가배향주 | 포석로 1063, 황남동 303-9. [경주시 관광 안내·공개 사진](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=6866&mnu_uid=2287), [공식 정면 사진](https://gyeongju.go.kr/upload/content/thumb/20211230/C584E454C7244DC7BE5291A400B16032.jpg), [OSM 1483599815](https://www.openstreetmap.org/way/1483599815) | 사진에서 확인한 회베이지 벽돌, 금속 프레임, 왼쪽 출입구와 오른쪽 큰 유리창, 중앙 주소판. |

## 건축물대장과 추정치 분리

- [국토교통부 건축물대장 표제부](https://www.data.go.kr/data/15044720/fileData.do), [건축HUB 조회 API](https://www.data.go.kr/data/15134735/openapi.do), [건물 공간정보](https://www.data.go.kr/data/15029175/standard.do)를 대상 자료로 확인했다. API는 서비스키를 요구했고 세 필지의 원본 표제부 레코드나 도면을 직접 대조하지 못했다. 따라서 공식 대장상 실측 높이·면적·벽 길이가 반영됐다는 뜻이 아니다.
- 십원빵 포석로 1083은 재공개 요약의 지상 1층을 참고했다. 상점 지도의 핀과 건물 중심 주소의 차이는 약 16m였다. 건물 중심 주소와 가장 가까운 외곽의 거리는 약 1.38m이며 도로 서쪽 면을 골랐다. 지번별 대장·현장 실측으로 확정한 배치는 아니다. 1078·1083에 기록한 번호는 공개 주소용 **건물관리번호**이며 건축물대장 표제부 식별키와는 다르다. 가배향주의 제3자 대장 요약에는 1층과 약 21㎡ 건물이 나타나지만, 같은 주소 내 별도 동 또는 점포와 외곽 매칭이 확정되지 않아 면적은 메시 계산에 쓰지 않았다.
- 평면 외곽은 저장소 OSM 발췌본, 바닥 고도는 기존 전역 DSM 표본 기반이다. 도로의 폭과 보도 단차, 후면, 구조·높이·실내는 사진에서 읽을 수 없는 만큼 근사다. 사진 자체를 텍스처로 넣지 않았다. 글자, 유리, 기와, 벽돌, 간판 판넬은 각각 메시다. 현장 사진 날짜가 서로 다르므로 지금의 광고판·메뉴·영업 상태를 표현하지 않는다.
- 메시의 앵커는 경주 월드에서 쓰는 X/Z 위치, Blender 원본의 단위는 킬로미터 좌표로 맞췄다. 건물의 바닥에서만 표고를 2배 표시한다. cut은 [minX,minZ,maxX,maxZ]에 0.30m 여유를 더한 대체용 외곽 범위다. 모델 루트 노드로 매장 하나의 카메라 프레이밍이 가능하다.
- 이번에 사진으로 확인한 대상은 **3곳**이다. 황리단길 전체 카페·상점의 외관 재현이 완료된 것은 아니다. 나머지 동의 도시 외곽은 그대로 유지해야 한다.

## 제작 스틸

아래는 직접 생성한 모델의 스틸이다. 검산용 포장 바닥 카드만 렌더에 존재하며 Blender 원본·GLB에는 포함하지 않았다. 자료 사진을 재게시하지 않는다.

| 황남쫀드기 | 경주 황금십원빵 | 가배향주 |
| --- | --- | --- |
| ![황남쫀드기 목제 창호와 붉은 하부](../../renders/hwangnam-jjondeugi-streetfront.jpg) | ![경주 황금십원빵 박공과 노란색 간판](../../renders/gyeongju-sipwonppang-streetfront.jpg) | ![가배향주 좌측 문과 우측 넓은 창](../../renders/gabae-hyangju-streetfront.jpg) |

## 재생성과 검산

```sh
blender -b --python scripts/hwangridan-streetfronts.py -- /tmp/hwang-shops --batang /path/to/GowunBatang-Bold.ttf --dodum /path/to/GowunDodum-Regular.ttf --places src/hwangridan-streetfronts-places.json --render
npx --no-install gltfpack -i /tmp/hwang-shops/hwangridan-streetfronts-raw.glb -o assets/hwangridan-streetfronts.glb -cc -vpf -vn 12 -kn -km
cp /tmp/hwang-shops/hwangridan-streetfronts.blend models/
node --test tests/hwangridan-streetfronts.test.mts
```

Noto Sans CJK Bold가 기본 경로에 없으면 Blender 호출에 --font 경로를 추가한다. 문자는 메시로 변환되므로 웹에서 별도의 글꼴 요청을 하지 않는다. 시험은 Three.js GLTFLoader·Meshopt로 실제 최종 파일을 읽어 모델 세 곳, 중복 없는 원본 way, 지형 위의 유효한 위치·높이, 간판·유리 메시, 전역 범위에서의 위치와 크기 상한을 검사한다.

