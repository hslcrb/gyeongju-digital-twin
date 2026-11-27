# 공동주택 시범 · 황성현대1차 101·102동

경주시 황성동 533, 용담로92번길 27의 황성현대1차를 대상으로 했다. 이번 결과는 전체 경주시 공동주택을 만들었다는 뜻이 아니다. 근거가 맞는 두 동을 골라 기존 세계 좌표에서 빠진 건물 외곽을 더하고, 자료가 없는 세부 사항은 만들지 않는 시범이다.

## 주소와 두 동을 매칭한 과정

- [경주시 사업승인대상 공동주택 현황](https://www.gyeongju.go.kr/open_content/ko/page.do?step=258&parm_bod_uid=318046&mnu_uid=1603), 2026년 1월 31일 기준 71번: 황성동 533 외 1, 현대1차, 15층·2개동·240세대, 1991년 12월 14일 준공. 이 자료는 단지와 층·동 수의 근거이지, 위치·외벽 도면이나 실측 높이를 주지는 않는다. K-apt 기반 등록에서 보이는 황성로27번길 15는 같은 단지 관련 주소이고 모델 원점으로 쓰지 않았다.
- [건축물대장 공개 자료의 단지 집계](https://aptchu.com/apt/47130-44)는 101동과 102동이 모두 15층인 것과 상가·관리동은 별도임을 보여준다. [대한주택관리사협회에 게시된 단지 공사 공고](https://hyundaehousing.com/board/index.php?boardDataId=2014112000H&boardId=info01&boardMode=view&boardSeq=001OR&boardThread=&cpage=60&f_search_account=&f_search_string=&f_search_type=&mode=)의 건물별 남·북 관계를 대조할 때, 북쪽은 102동, 남쪽은 101동이다. 공고는 2014년 기록이라 현재 보도블록이나 주차선 배치를 추정하지 않았다.
- [OSM 101동 윤곽 1237482912](https://www.openstreetmap.org/way/1237482912)는 남쪽 ㄱ자 비대칭, [102동 윤곽 1238729751](https://www.openstreetmap.org/way/1238729751)은 북쪽 길쭉한 사각 형태다. 두 폴리곤은 2026-11-24 Geofabrik 스냅샷에서 apartments, 15층으로 태그됐다. [공개 항공영상](https://www.google.com/maps/@35.8662400,129.2123,19z/data=!3m1!1e3)에서 큰 실루엣, 두 동의 배치 및 녹색 평지붕을 교차 확인했다. 높은 건물의 옥상은 항공영상에서 기울어 보이므로 지붕 픽셀을 무리하게 건물 바닥으로 역지오리퍼런스하지 않았다.

## 이전과 달라진 것

원도심 상세 타일은 이곳을 포함하지 않아 기존에 참고할 정확한 건물 외곽이 없었다. 지역 도시 모델, 원도심 모델, 중앙 도로 타일, 가로 시설 GLB를 해시로 고정하고, 두 건물 위치에 근접한 투영 삼각형 96,529개를 대조했다. 확인한 기존 건물 외곽 및 도로 표면 중 두 필지 기준 폴리곤과 교차한 것이 없다. 따라서 이 두 건물을 추가할 때 기존 건물 프록시를 지우거나 도로 마스크를 넣을 이유가 없었다. 원도심 상세 타일 밖에서는 기존 지역 DSM이 받침이다. 중앙 도로의 다른 로딩 조건이나 다른 도시 전체 범위에 대한 확인은 아니다.

| 대상 | 위치와 형태 | 확인·가정의 구분 |
| --- | --- | --- |
| 101동 | 남쪽, ㄱ자 외곽 | OSM 외곽 그대로, 15층. 바닥에서 지붕까지 40.2m는 가정값. |
| 102동 | 북쪽, 긴 사각 외곽 | OSM 외곽 그대로, 15층. 바닥에서 지붕까지 40.2m는 가정값. |
| 지붕과 외관 | 평평한 녹색 지붕, 중립 외장색 | 지붕 형태·색 계열은 항공사진 대조. 벽 색, 테두리 두께 등은 중립적인 표현용 값. |
| 생략 | 창·발코니·현관·옥상 기기, 상가·경비·관리 동, 단지 주차 | 실제 정보가 부족하거나 이번 외피 범위 밖. 가구·거주자 정보와 내부 시설도 넣지 않았다. |

15층은 기록 기준이다. 층당 2.68m를 선택해 높이 40.2m의 비례만 맞췄으며 실측 높이, 피난 높이, 단위 호수나 발코니 형태를 추측해서 채우지 않았다. Blender 원본에 두 동의 외피와 받침을 분리해 후속 사진 근거가 확보되면 세부 외장을 교체할 수 있다.

## 같은 카메라의 낮과 밤

![낮, 기존 지역 지형과 도로](../../renders/hwangseong-hyundai1-day-before.jpg)
![낮, 두 동의 외곽을 추가](../../renders/hwangseong-hyundai1-day-after.jpg)

![밤, 기존 지역 지형과 도로](../../renders/hwangseong-hyundai1-night-before.jpg)
![밤, 두 동의 외곽을 추가](../../renders/hwangseong-hyundai1-night-after.jpg)

낮·밤 모두 같은 카메라에서 건물 표시 여부만 바꾼 Blender Cycles 렌더다. 밤은 야외 형태를 보기 위한 낮은 푸른 조명 조건이며 실제 점등 상태, 주변 가로등이나 각 집 창문을 재현하지 않았다. 밤 화면 비교와 기상·시간 연동 기능은 별개다. 비슷한 카메라와 렌즈에서도 남쪽의 ㄱ자와 북쪽의 사각 지붕이 확실히 다른 평면으로 보인다.

## 지면과 검증

- 지역 지형 면을 그대로 읽고 약 1.25m 간격의 찍은 높이에 받침을 붙였다. 101동 둘레의 기존 높이 편차는 약 1.85m, 102동은 약 1.45m다. 외피 바닥은 수평으로 두고, 얇은 받침이 지표 경사를 따른다. 기존 지형의 높이 또는 도로를 조정하지 않았다.
- 최종 Meshopt GLB 11,592바이트·700삼각형. 실제 압축 모델의 받침 정점 334개를 다시 읽어 기존 지표 아래 약 14cm에서 끝나는 것을 확인했다. 183개 옥상 내부 광선과 456개 외곽 빈 공간 광선으로 특히 ㄱ자 안쪽을 채우지 않았는지 검사했다.
- 기존 산림 자료가 만드는 가상 뿌리 표본 50개를 인근에서 확인했고 건물 폴리곤 안에는 0개였다. 숲·도로 마스크를 추가하지 않았다. 월드 상에서 야외 카메라로 보는 외부 조형이며 탐방로·통행·충돌 물리를 추가하지 않았다.

## 재현

```sh
node scripts/unpack-world-glbs.mts /tmp/hs-housing-stage gyeongju.glb road-network-central.glb
blender -b --python-exit-code 1 -P scripts/build-hwangseong-hyundai-housing.py -- --plan data/hwangseong-hyundai1-plan.json --terrain /tmp/hs-housing-stage/gyeongju.glb --repo "$PWD" --out /tmp/hs-housing-pilot
npx --no-install gltfpack -i /tmp/hs-housing-pilot/hwangseong-hyundai1-raw.glb -o /tmp/hs-housing-pilot/hwangseong-hyundai1-exterior.glb -cc -kn -ke -vpf -vn 12
blender -b /tmp/hs-housing-pilot/hwangseong-hyundai1-pilot.blend --python-exit-code 1 -P scripts/render-hwangseong-hyundai-housing.py -- /tmp/hs-housing-stage /tmp/hs-housing-pilot
node --test tests/hwangseong-hyundai1-pilot.test.mts
```

OSM 윤곽 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 원본 사진은 형상과 지붕 색 계열의 참고이며, 사진 파일·투영 텍스처는 모델에 들어 있지 않다. [계획 데이터](../../../data/hwangseong-hyundai1-plan.json)에는 공식 현황 파일 SHA, 행 번호와 원래 OSM way를 함께 남겼다. 향후 일괄 건물 작업에서 같은 두 way가 확인되면 중복 생성하지 않는다.
