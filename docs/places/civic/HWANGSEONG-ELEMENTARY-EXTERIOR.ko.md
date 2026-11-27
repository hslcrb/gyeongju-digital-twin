# 경주 황성초등학교 본관 외관

기존 교육시설 다이어그램을, 공개 사진과 공개 지도에서 확인되는 **본관 외관**으로 교체한다. 연한 황토빛 벽돌, 밝은 창틀의 층별 창 줄, 두 개의 녹청색 수직 유리 면, 짙은 적색 박공지붕, 얕은 곡면 캐노피 외형을 개별 Blender 메시로 제작했다. 유리 뒤에는 불투명 셸이 있어 내부는 없다. 건물 실측본이나 공간재구조화 이후의 예측 모델은 아니다.

## 자료 및 해석

- [학교알리미 황성초등학교](https://www.schoolinfo.go.kr/ei/ss/Pneiss_b01_s0.do?SHL_IDF_CD=8264b788-fb7d-45d9-819a-f6e5b2b91255)에서 경주시 학교의 위치 및 학교 누리집을 확인했다.
- [학교 공식 누리집의 공개 대표 이미지](https://school.gyo6.net/hwangsung/main.do?sysId=hwangsung)에 나타나는 정면 외관과 [경주신문 2013년 공개 외관 사진](https://www.gjnews.com/news/view.php?idx=35218)을 교차 비교했다. 공식 대표 이미지의 촬영 날짜는 확인되지 않는다. 사진 자체나 인물, 배너나 학교 로고, 임시 행사물은 복제하지 않았다. 일부 창간 폭·유리 색상·박공·캐노피의 곡률은 사진에 근거한 근사 표현이다.
- [경상북도의회 공간재구조화 검토 자료](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&page=1&uid=656C0937BA06D56747A1AE27706858B0)는 기존 본관과 후관을 구분한다. 영상 모델은 정면을 확인한 본관만 만들었고, 확인되지 않은 후관 외관·시설 배치나 계획 사업을 추정해 추가하지 않았다.
- [OpenStreetMap 건물 외곽 Way 1333352583](https://www.openstreetmap.org/way/1333352583), [학교 부지 Way 471355156](https://www.openstreetmap.org/way/471355156)을 [Geofabrik 한국 PBF](https://download.geofabrik.de/asia/south-korea.html) 2026-11-24T21:21:23Z 기준으로 검증했다. [© OSM contributors, ODbL](https://www.openstreetmap.org/copyright). 본관 외곽만 발췌했고 전면 길이는 지도에서 산출한 약 118.7m다. 기존 경주 Copernicus 표면과 투영식을 사용하여 GLB 원점을 맞췄다. 부지 내부·통행 동선·입구/출입 제어·보안 및 운영 정보는 다루지 않는다.

## 산출물과 확인

- [편집용 Blender 원본](../../../models/hwangseong-elementary-exterior.blend) · [본관 전체 Cycles 스틸](../../renders/hwangseong-elementary-exterior.jpg) · [벽돌·유리 상세 Cycles 스틸](../../renders/hwangseong-elementary-exterior-detail.jpg) · [정식 엔트리 브라우저 캡처](../../renders/hwangseong-elementary-browser.jpg).
- `assets/hwangseong-elementary-exterior.glb`: 컴팩트 웹 형식(357,796 B). 원시 1,064,128 B에서 Meshopt로 압축했으며, 좌표 재양자화나 폴리곤 간소화는 하지 않았다. 원본 Blender는 보기·편집을 위한 미터 좌표, GLB는 웹/경주 통합용 월드 좌표다.
- 실제 Chromium에서 `?place=hwangseong-elementary`로 열어 전용 GLB가 한 번 읽히고 지도 외관으로 표시되는 것을 확인했다. 새 모델이 성공적으로 탑재되어야 기존 황성초 다이어그램이 숨겨진다. 다른 학교 카드나 기하를 변경하지 않았다.

```sh
python scripts/extract-hwangseong-georef.py --pbf /path/to/south-korea-snapshot.osm.pbf
blender -b --python-exit-code 1 --python scripts/hwangseong-elementary-exterior.py -- /tmp/hwangseong --render
node_modules/.bin/gltfpack -i /tmp/hwangseong/hwangseong-elementary-exterior.glb -o assets/hwangseong-elementary-exterior.glb -c -noq -kn -km
node --test tests/hwangseong-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/hwangseong node tests/browser-hwangseong.ts
```
