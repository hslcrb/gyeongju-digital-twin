# 전촌 용굴, 공개 사진 기반 외부 암반

감포의 전촌 용굴을 단순 반원 두 개가 아닌 서로 다른 암반 절리와 침식 입구로 바꿨다. 사룡굴은 불규칙한 약 7.7m 폭의 조형 개구부, 가파른 사선의 절리, 바깥 쐐기 암반과 젖은 자갈이 중심이다. 단용굴은 더 낮은 약 5.8m 폭의 비대칭 개구부와 북쪽 낮은 암대로 구별했다. **폭과 높이·굴곡·입구 방향은 사진 비례를 토대로 한 모델 치수**, 실제 치수가 아니다. 개구부와 외부에서 보이는 짧은 범위에만 메시를 만들었고, 조사된 동굴 내부, 인근 별도 시설, 산책 경로나 출입·안전 정보는 포함하지 않았다.

## 관찰한 것과 근사한 것

- [경주시 문화관광, 경주 일출 명소](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4862)는 전촌항 인근 사룡굴·단용굴을 구분하고 북쪽에 단용굴이 있다고 소개한다. 공개 일출 이미지 속 비대칭 개구부, 암반 실루엣과 바닷물은 시각 참고만 했다.
- [경주시 문화관광, 사룡굴 전경](https://gyeongju.go.kr/tour/page.do?mnu_uid=4689)의 [2024년 공개 외부 사진](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2024/240627-10.jpg)에 보이는 회갈색 절리, 긁힌 사선, 급경사와 암반 아래 그늘을 참고했다. [경주시 SNS 공개 사진](https://www.welfarehello.com/community/hometownNews/8f292dba-61ea-48ff-8f63-6d6c7d994dcc)의 입구 근경은 비대칭 윤곽과 노출된 리프의 보조 근거다. 사진을 모델에 투영하거나 재배포하지 않는다. 참고 자료는 모바일 지도처럼 실제 접근 안내로 표시하지 않는다.
- © [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright), 사룡굴 [13763695160](https://www.openstreetmap.org/node/13763695160) (35.7920788, 129.4976747), 단용굴 [13763695163](https://www.openstreetmap.org/node/13763695163) (35.7921328, 129.4978475). 두 지도 핀은 동일 세계 투영으로 약 16.7m 간격이다. OSM [공개 해안선 576373406](https://www.openstreetmap.org/way/576373406)은 지역 맥락의 기준이고, 해안 대축척 촬영이나 동굴 입면 실측 자료가 아니다.
- 모델에는 물의 색과 젖은 돌 효과만 있다. 실제 조석, 수심, 파고, 보행 가능 시간·경로는 나타내지 않는다. 기존 전촌솔밭·나정 해변의 마스크나 재질을 전혀 건드리지 않는다.

## 배치 및 해안 접합

- 위치가 포함된 `gampo-yonggul-exterior-city.blend`와 메시 압축 `gampo-yonggul-exterior-city.glb`는 1월드 단위=1km, x=동쪽, y=높이, −z=북쪽이다. 미터 단위의 처음부터 편집하는 파일은 `gampo-yonggul-exterior.blend`; 이 파일의 렌더 조명, 먼바다와 주변 맥락 컬렉션은 웹 모델에 포함하지 않는다.
- 기존 지형 `gampo-nature-coast.glb`에 함께 사용한다. 새 정밀 레이어가 실제 렌더 준비됐고 기반 레이어가 있을 때만 옛 소형 쉘 `RockGrotto_Saryong`, `RockGrotto_Danyong`을 숨긴다. 기존 자연 해안의 `Terrain_GampoNature_암벽`에만 국소 영역 `[25.8447476630, 4.4035227984, 25.9527476630, 4.4825227984]`를 적용한다. 원래 높이장은 동굴 입구를 매끈한 사면으로 덮고 있었으므로 해당 창만 나누어 접합한다. 기존 도로·해변·바다·송대말 바위는 숨기거나 대체하지 않는다.
- 삽입창은 약 108×79m이며, 실제 배포돼 있던 기반 바이너리의 바깥 경계 삼각형과 교차점을 읽어 접합 높이를 맞췄다. 내부 암벽은 재구성한 경관이라 새 높이를 쓰며, 기존 자료와 같지 않다. 로컬 물 재질은 기존 바다가 덮지 않던 절개 영역에 쓰는 시각용 수면이다. 주변 기존 물 레이어는 그대로 남긴다.
- 보기 지점은 `gampo-yonggul-exterior-placement.json`을 참고한다. `동해_수평면_전촌용굴_입구경관`은 기존 East Sea 렌더러 대상 명명 규칙을 따르는 선택적 표면이다.
- 재현: `node extract-baseline-terrain.ts assets/gampo-nature-coast.glb packed-rim.json` 후 `blender -b --python-exit-code 1 --python build-yonggul.py -- models/gampo-nature-coast.blend out packed-rim.json`. `gltfpack -i out/gampo-yonggul-exterior-city-raw.glb -o out/gampo-yonggul-exterior-city.glb -cc -kn -ke -noq`로 좌표를 유지한다. JS 스크립트의 Three는 기존 프로젝트 설치를 참조한다. Blender와 같은 GLTFLoader/Meshopt 조합으로 기존·신규를 로드해 접합부를 검사한다.

검증 기준은 현장 측량 오차가 아닌 **두 디지털 메시의 이음 오차**다. 배포용 GLB를 각각 Three.js로 열어 63개 육지 경계의 대응 레이에서 모두 높이가 이어졌고 최대 차이는 약 0.41mm였다. Blender에서 공통 경계점 258개를 다시 확인하고, 두 입구 중심의 레이는 뚫리고 위쪽 레이는 암석에 부딪히는지 확인했다. 배포 에셋은 배경과 외부 사진 없이 10개 메시로 구성된다.

[편집 원본의 전촌 용굴 장면](../../../models/gyeongju-night-facilities-04.blend)

![사룡굴의 바깥 입구와 겹친 암반 Cycles](../../renders/gampo-yonggul-saryong.jpg)
![단용굴의 다른 암반 굴곡과 바다 쪽 개구부 Cycles](../../renders/gampo-yonggul-danyong.jpg)
![전체 범위: 두 입구와 기존 해안 연속부 Cycles](../../renders/gampo-yonggul-coast-context.jpg)
