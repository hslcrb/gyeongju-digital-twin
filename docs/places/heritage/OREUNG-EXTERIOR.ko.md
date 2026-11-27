# 개발기: 경주 오릉 공개 봉분·송림 산책로

경주 탑동 오릉에 현재 보이는 **외부 봉분 5기, 남동쪽 표주박형 1기의 두 봉우리, 공개 관람 중심선과 주위 송림**을 추가했다. 색채·수목 모양은 외부 사진을 참고한 시각 근사다. 봉분 내부, 피장자의 신원, 숭덕전·제향시설·행사·입장 운영은 만들거나 단정하지 않았다.

![오릉 공개 봉분과 주변 송림의 Cycles 렌더](../../renders/oreung-overview.jpg)

[잔디 공터 Cycles](../../renders/oreung-lawn.jpg) · [소나무와 길 Cycles](../../renders/oreung-pines.jpg) · [실제 데스크톱](../../renders/oreung-browser-desktop.jpg) · [390px](../../renders/oreung-browser-mobile.jpg) · [원거리](../../renders/oreung-browser-far.jpg) · [송림 시점](../../renders/oreung-browser-trail.jpg) · [Blender 편집 원본](../../../models/night08-full/README.md)

## 자료에서 메시로

- [국가유산포털 오릉](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333701720000&pageNo=1_1_1_1), [국가유산 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333701720000&ctptUid=13898859675106300791)의 설명과 사진, [경주시 공식 공개 지도](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap4_front.pdf), [경주시 조감 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2021/210802_29.jpg)을 대조했다. 다섯 묘 중 가장 큰 봉분은 국가유산청 안내의 약 10m를 기준으로 했다(모델 발치 중앙값부터 최고점 10.03m). 국가유산청과 [한국학중앙연구원](https://encykorea.aks.ac.kr/Article/E0032846)의 표주박형 묘 번호가 달라 번호를 확정 표기하지 않았다. 나머지 높이와 비례, 발치 윤곽, 표주박형 두 봉우리의 낮은 이음새는 외부 시각 근사다.
- [OpenStreetMap 공원 477256796](https://www.openstreetmap.org/way/477256796)의 범위 내에서 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18, [공개 정사형 보조사진](https://blog.naver.com/jw1405/222643339990), 공식 조망사진을 교차 확인했다. 보조사진은 공공 길의 교차점과 지붕 모퉁이 등 공공 가시 기준점 6개로 등록했다(보조 이미지 교차 등록 잔차 약 2.55m이며 측량 오차가 아니다). 5개 윤곽은 실측이나 발굴 기록이 아니라 이 자료의 표면 판독이다. 주변 지형을 자르거나 새로 만들지 않고, 기존 경주시 DSM에서 발치와 공개 산책로 표면 높이를 읽었다.
- 공공 관람 구간 [372398307](https://www.openstreetmap.org/way/372398307), [372398317](https://www.openstreetmap.org/way/372398317), [941771649](https://www.openstreetmap.org/way/941771649), [941771654](https://www.openstreetmap.org/way/941771654) 약 912.6m를 경내·행사시설 외부로 잘라 사용했다. 사진에 보이는 낮은 기하무늬 난간의 공개측 일부만 표현했다. 길 폭과 난간 위치는 시각 근사이며 실제 출입 가능 범위를 보장하지 않는다. © OpenStreetMap 기여자, ODbL 1.0. 참조 이미지 원본은 결과와 함께 배포하지 않는다.
- [오릉 식생 현황 연구](https://db.koreascholar.com/Article/Detail/334256)는 소나무 등을 기록한다. OSM 수목 폴리곤 [941771655](https://www.openstreetmap.org/way/941771655)·[941771656](https://www.openstreetmap.org/way/941771656)·[941771657](https://www.openstreetmap.org/way/941771657)에서 시각상 336그루를 대표 배치했다. 잔디 공터·보행로·별도 숭덕전 경내는 비웠다. 두 원본 수형은 휜 줄기, 열린 가지와 휘어진 잎 팬을 공유하고, 가까이서만 잔가지·개별 솔잎 메시를 추가한다. 수종 단위 실제 분포·수고·나이 및 개별 식재 위치의 전수조사가 아니다.

## 기존 경주와의 결합 및 검증

기존 regional GLB에 오릉이라는 이름의 중복 봉분 모델이 없었고, 동부 도심 자산 영역 밖이다. DSM·도로·물·주변 시설을 삭제하거나 클리핑하지 않았다. 다만 GLB가 **정상적으로 장착된 뒤에만** 전역 ESA의 대표 수목이 같은 송림/공터 안에 중복 배치되는 것을 폴리곤으로 제외했다. 자산이 실패하면 기존 숲을 그대로 유지한다. 수관의 동일 행렬을 가진 근·원거리 80개 묶음을 사용하며 61–96m의 분산 경계와 6m 전환 여유, 810m까지 낮은 폴리곤 수관 유지, 그 밖에는 같은 산림 지형색을 적용한다. 지표와 길은 잎 상세 여부에 따라 변경되지 않는다.

날것 GLB의 구획과 인스턴스 행렬을 보존하고, 색·법선을 정규화 8비트로 줄인 후 Meshopt로 무손실 압축했다. 1,509,900 B, 텍스처 없음. 세 검사에서 봉분 5개, 표주박의 양 봉우리와 연결 안장·막힌 바닥, 수목 336개의 원래 폴리곤·근원거리 행렬, 전역 숲 제외 범위를 확인했다. 실제 Chromium 소프트웨어 WebGL과 390px에서 봉분 화면과 원거리 화면, 송림 시점, 리셋 뒤 근·원경 0을 확인했다. 이 검수는 기존 지역 GLB와 오릉을 로드하고 관계없는 도시 상세 레이어만 빼서 수행했다. 별도 실패 케이스에서 실제 ESA 모델을 사용해 전역 대표 수목 개수가 장착 성공 시 38,288, 오릉 자산만 차단했을 때 38,293임을 재현했다. 원래 대체 수목 5개만 제외된 것이다(실제 현장의 수목 수가 아니다). 공개 배포·관람 안내·현장 FPS를 뜻하지 않는다.

## 재현

```sh
node scripts/extract-oreung-terrain.ts /path/to/gyeongju.glb raw/regional.json
PYTHONPATH=/path/to/shapely python scripts/extract-oreung.py /path/to/site.osm data/oreung-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-oreung-exterior.py -- data/oreung-exterior.odbl.json raw/regional.json models --render
node scripts/pack-oreung-keep-instances.mts models/oreung-exterior.raw.glb assets/oreung-exterior.glb
node --test tests/oreung-exterior.test.mjs
```

Blender 검수용 원래 DSM·카메라는 원본 편집 파일에는 있으나 웹 GLB에는 없다. 이미지 다운로드와 정사형 대조는 로컬 재현용이다.
