# 경주 분황사 · 현존 모전석탑 외관

분황사 장소 링크를 기존 사찰 전체의 대표점에서 현존 모전석탑 기단 중심으로 옮기고, 사진과 공개 지도를 참고한 3D 외관을 연결했다. **현존 3층**만 제작했다. 녹색과 회흑색이 섞인 안산암 벽돌, 자연석 기단, 층마다 좁아지는 계단식 처마, 넷으로 나뉜 감실 면의 돌틀과 인왕상, 기단 모퉁이 사자상, 상륜부 연꽃을 각각 Blender 메시로 나눴다. 사진의 옥외 윤곽·비례를 근사한 것이며, 내부 구조·석재 전수 측량이나 조각 스캔은 아니다. 기록에만 남은 상층·고대 가람을 복원하거나 사실로 주장하지 않았다.

## 자료 및 좌표

| 자료 | 반영 |
| --- | --- |
| [국가유산청 지정유산 기록](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1113700300000) 및 [경주시 문화관광 상세·다각도 사진](https://gyeongju.go.kr/tour/page.do?chaNo=330&cmd=2&mnu_uid=2515) | 현존 3층, 자연석 기단, 회흑색 안산암, 4개 면 감실 돌틀 및 인왕상, 모서리 사자상과 상부 연꽃·처마 형태 |
| [한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0024896), [국립전주박물관](https://jeonju.museum.go.kr/download.es?bid=0001&f_path=board&filename=79869582908463699998.pdf&list_no=1547780&seq=7436&type=board) | 높이 9.3m와 약 13m의 기단 치수를 참고. 각 탑신 폭, 개별 벽돌과 조각은 근사 |
| [BAEK SEOK BUN이 공개한 외관 사진](https://commons.wikimedia.org/wiki/File:%EA%B2%BD%EC%A3%BC%EB%B6%84%ED%99%A9%EC%82%AC_%EB%AA%A8%EC%A0%84%EC%84%9D%ED%83%91.jpg) | 공개 정면 사진을 추가 시각 참조. 원본 이미지, 관람객, 행사·조명 등 일시 요소는 내장하지 않음 |
| [OSM 기단 외곽](https://www.openstreetmap.org/way/1421237327), [분황사 공개 부지](https://www.openstreetmap.org/way/479216009), [주변 사찰 건물](https://www.openstreetmap.org/way/1421237326) | 위·경도를 경주 프로젝트의 좌표와 Copernicus DSM 표면에 투영. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. 부지 표면은 원래의 경사에 맞춰 덮어씌웠고 광역 지형을 자르지 않음. 보조 건물의 지붕은 외곽에 맞춘 일반 형태이며 실측 자료가 아님. |

## 산출물·검증

- [편집용 Blender 묶음의 분황사 장면](../../../models/gyeongju-night-facilities-02.blend) · [전체 Cycles 스틸](../../renders/bunhwangsa.jpg) · [감실·기단 상세 Cycles 스틸](../../renders/bunhwangsa-detail.jpg) · [실제 브라우저 캡처](../../renders/bunhwangsa-browser.jpg).
- 웹 파일 `assets/bunhwangsa.glb`는 Meshopt 압축 2,170,056 B, 원시 6,172,484 B에서 좌표 양자화·폴리곤 간소화 없이 압축했다. 웹에서는 색상과 기하를 유지하며, Blender Cycles의 절차적 미세 표면 요철은 Blender 원본에만 있다.
- 실제 Chromium에서 `?place=bunhwangsa` 엔트리에서 전용 GLB가 불러와지고, 기존 위치 대신 현존 탑을 중심으로 첫 화면이 잡히는 것을 확인했다. Geo/GLB 단위 테스트로 외부 부재, 위치, 높이와 딥링크를 검증했다.

```sh
# OSM API의 해당 경주 구간 공개 XML을 준비한 뒤:
python scripts/extract-bunhwangsa-georef.py --osm /path/to/local.osm
blender -b --python-exit-code 1 --python scripts/bunhwangsa.blender.py -- /tmp/bunhwangsa --render
node_modules/.bin/gltfpack -i /tmp/bunhwangsa/bunhwangsa.glb -o assets/bunhwangsa.glb -cc -noq -kn -km
node --test tests/bunhwangsa.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/bunhwangsa node tests/browser-bunhwangsa.ts
```
