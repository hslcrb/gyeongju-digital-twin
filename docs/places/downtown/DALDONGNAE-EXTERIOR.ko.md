# 추억의 달동네 · 보불로의 공개 전시 외관

경주시 하동 보불로 216-8, 민속공예촌 옆의 근현대 생활사 **테마 전시장**이다. 경주의 실제 옛 판자촌이나 그곳 주민을 추정해 재현한 것이 아니다. 공개 소개에 나온 마당 쪽 붉은 박공 건물과 두 깃발, 옹기 소품, 장수약국 외벽과 맞은편의 짧은 돌담·전신주를 모델링했다. 매표 동선, 관광 운영 시간, 실내 전시, 각 점포의 평면도, 주차장 및 공예촌은 재현하지 않았다.

## 현장 단서와 위치

- [경주시 불국사권 장소 안내](https://www.gyeongju.go.kr/tour/page.do?area_uid=82&cmd=2&code_uid=1015&listType=&mnu_uid=4717&pageNo=2&sortKwd=&srchKwd=)의 주소와 길찾기 원본 좌표 **35.8036219726°N, 129.3122600492°E**를 적용했다. [공개 항공지도](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)에서 이 점의 보불로 동쪽 건물군을 확인했다. [OSM의 같은 이름 점](https://www.openstreetmap.org/node/312232380)은 공식 길찾기 점과 약 135m 떨어져 모델 기준으로 쓰지 않았다. +7° 방향과 모델 폭·길이는 지도 및 사진 해석이며 실측이 아니다.
- [경주시 버스 여행의 전경](https://www.gyeongju.go.kr/design/tour2019/img/sub/bustago1-13.jpg)과 [경주시 전시 마당 사진](https://www.gyeongju.go.kr/upload/content/thumb/20200626/F50D1274E39A4C8497134DF39C136D7E.jpg)에서 붉은 삼각 박공, 검은 기와·처마의 굴곡, 태극기/녹색 새마을기, 앞쪽 옹기 배치를 확인했다. 사진 속 자동차 번호판이나 인물, 포스터 원문은 재현하지 않았다.
- [경주시 전시 골목 사진](https://www.gyeongju.go.kr/upload/content/thumb/20200326/75C3339F8DD64BF5B3744D69F8D01EC8.jpg)에서 누런 2층 장수약국, 목재 창살, 저층 차양, 슬레이트색 지붕, 세로 한약조제 글자와 전신주를 확인했다. [한국관광공사의 7080 전시 소개](https://korean.visitkorea.or.kr/detail/rem_detail.do?cotid=824a2e2c-ee35-4d54-a2fe-c55ec8152a28)로 역사 주택단지가 아닌 체험·전시 세트임을 교차 확인했다. 두 입면의 정확한 거리와 같은 시기의 상태를 확인할 도면은 없다. 마당과 골목이 한눈에 보이게 한 배치는 프로젝트용 근사다.
- 공식 사진을 텍스처로 덧씌우지 않았다. 깃발 문양, 기와, 지붕, 옹기와 문자까지 전부 메시다. 설치된 Noto Sans CJK의 글자 윤곽을 메시로 변환했으며 폰트 파일 자체는 내보내지 않는다.

## 메시와 경사 접합

기와를 단일 삼각형 판으로 처리하지 않고 처마가 들리는 굽은 단면과 물매, 용마루, 개별 기와골로 만들었다. 태극과 네 괘, 녹색 표지판의 잎 문양은 면을 따로 붙였으며 글자를 벽보다 약간 앞으로 두어 깊이가 겹치지 않게 했다. 옹기는 기물 입구가 오목하도록 외곽·내곽 링을 만들었다.

처음에는 건물 뒤쪽 급경사에서 가장 높은 표고에 맞춘 결과 앞마당이 비정상적으로 높은 벽에 막혔다. 앞 공개 입면의 중간 지면을 기준으로 낮추고 산쪽은 별도로 평탄화하지 않았다. 마당 자갈과 경사진 골목 포장에 원래 Copernicus DSM 레이를 적용했다. 마당과 골목이 만나는 부분은 중복 타일을 생략해 동일 높이의 면이 겹치지 않는다. 기존 베이스 지형·보불로·건물 프록시에 삭제 마스크를 추가하지 않았다. 배치 보고서의 지표 약 +350.29m는 **프로젝트의 고도값**이지 실제 측량 표고가 아니다.

## 검증과 렌더
 
- Meshopt GLB 168,968바이트, 49개 메시·13,333개 삼각형·23개 재질. Blender 원본 편집 씬은 미터 단위이며 배포 레이어의 좌표는 기존 도시 좌표계에 맞춘다. 장소 카메라가 저장된 고도의 두 배를 사용하므로 메타데이터에 절반을 저장하고 두 화면 너비에서 다시 확인했다.

- GLB 좌표·구간별 메시·저용량·사진/카메라 미포함·지형 접합을 검증했다. 골목·마당 62개의 수직 표본은 기준 지형 위 약 35mm이고 동남부 도로 메시와 겹친 표본은 0개다.
- 같은 카메라로 비교하기 위해 이전 빌드에 장소 표식만 놓고 모델은 등록하지 않았다. 따라서 ‘이전’은 원본 지형을 같은 각도로 맞춘 합성 비교이며 당시 사이트의 선택 메뉴를 보존한 스크린샷은 아니다. 수정본은 실제 Vite 빌드와 GLB 로딩을 사용한다.
- Cycles 자료는 Blender 원본과 운영 맵의 지형 표본을 불러와 촬영했다. 연출 조명·단색 지형은 비교용이며 현장 사진은 아니다.

| 구도 | 기존 지형 | 외관 추가 |
| --- | --- | --- |
| 390px | [같은 구도](../../renders/daldongnae-base-390.jpg) | [같은 구도](../../renders/daldongnae-candidate-390.jpg) |
| 1280px | [같은 구도](../../renders/daldongnae-base-1280.jpg) | [같은 구도](../../renders/daldongnae-candidate-1280.jpg) |

![공개 마당과 붉은 박공·두 깃발의 Blender 렌더](../../renders/daldongnae-arrival-blender.jpg)

![장수약국에 이르는 경사 골목의 Blender 렌더](../../renders/daldongnae-alley-blender.jpg)

## 재생성

    node scripts/extract-daldongnae-ground.ts assets/gyeongju.glb data/daldongnae-ground.json
    blender -b --python-exit-code 1 --python scripts/build-daldongnae-exterior.py -- build-daldongnae
    gltfpack -i build-daldongnae/daldongnae-exterior-raw.glb -o assets/daldongnae-exterior.glb -cc -kn -ke -vpf -vp 16 -vn 12
    blender -b --python-exit-code 1 --python scripts/render-daldongnae-exterior.py -- build-daldongnae/daldongnae-exterior.blend data/daldongnae-ground.json docs/renders
    node --test tests/daldongnae-exterior.test.mts
