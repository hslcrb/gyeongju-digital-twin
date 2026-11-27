# 경주 통일전: 현재의 본전 정면과 앞마당

남산 자락 칠불암길 6에 1977년 세운 기념전각이다. 신라 시대 건물, 서원 또는 사찰을 복원한 것이 아니다. 경주시 공개 정면 사진에서 식별되는 본전의 어두운 기와와 팔작 지붕 외곽, 밝은 황토색 원기둥 여섯 개와 다섯 칸, 짙은 가운데 칸과 밝은 가장자리 칸, 낮은 화강석 기단·중앙 계단, 잔디 사이의 석재 포장을 그렸다. 양편 회랑은 사진에서 본전의 배경과 좌우 가장자리로 이어져 보이는 면 일부만 만들었다. 전시실·영정·기록화, 방과 뒤편 동선, 문을 여닫는 장치, 출입통제 구조, 연못과 외곽 정원은 포함하지 않았다.

| 자료 | 확인한 내용 | 모델에서 근사한 내용 |
|---|---|---|
| [경주시 문화관광 소개](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865), [공개 정면 사진](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=3408), [한국학중앙연구원 자료](https://dh.aks.ac.kr/Encyves/wiki/index.php/%EA%B2%BD%EC%A3%BC_%ED%86%B5%EC%9D%BC%EC%A0%84) | 현존 전각의 연혁, 전면의 기단·회랑·잔디와 명판이 보이는 구성 | 높이, 기와 골 굴곡, 목재 톤, 포장 분할, 기단 석재와 줄눈 간격은 외관상 근사다. 명판의 글자는 사진을 베끼지 않고 글꼴로 입체화했다. |
| [OSM 본전 712571649](https://www.openstreetmap.org/way/712571649), [회랑 712571654](https://www.openstreetmap.org/way/712571654), [중앙 포장 축 712571648](https://www.openstreetmap.org/way/712571648), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | 중심·방향, 직사각형 본전, 회랑과 짧은 전면 포장의 위치를 항공영상 z18과 대조 | OSM 윤곽의 약 21×17m는 측량치가 아니다. 바깥 처마 돌출과 보이는 영역 경계는 사진을 참고했다. © OpenStreetMap contributors. |

원본 이미지·항공영상은 회전, 너비 및 색감의 참고용으로만 썼다. 사진과 지도를 모델의 텍스처로도 포함하지 않았다. 사진에 보이지 않는 깊이라든지 현장의 최신 상태는 단정하지 않는다.

## 도시 지형, 검증, 통합

- 중심은 WGS84 위도 **35.79849180**, 경도 **129.23878745**. 경주 프로젝트 원점 기준 동쪽 2505.03m, 북쪽 -3725.94m(즉 남쪽 3725.94m)다. 원본 DSM 시각 높이 212.9297m, 모델 본전 기단 아래에 적용한 시각 지면 212.0297m다. 둘 다 프로젝트의 2배 지형 배율 값이며 현장 고도가 아니다.
- 기존 지역 DSM은 이 자리를 가로질러 상당히 기울어, 그대로 본전을 올리면 지형이 한쪽을 가린다. 편집 원본의 `Tongiljeon_DSM_PhysicalInset`은 사진에서 읽히는 낮은 테라스와 좁은 마당을 근사하면서, 주변 네 변에서는 원본 DSM 표본값에 돌아온다. 법정 경계가 아니며 이 밖의 남산 지형은 남긴다. 지역 DSM은 앞의 지형 메시가 로드된 경우에만 metrics의 `terrainCutKm` 사각형을 가려 두 메시가 겹치지 않게 한다. 비행 지면 샘플에도 통일전 보정 메시를 기본 DSM보다 우선한다.
- 장소 키 `tongiljeon`, 초점 노드 `tongiljeon-focus`, 뷰어 파일 `assets/tongiljeon-exterior.glb`. Blender 편집 원본 `out/native/tongiljeon-exterior.blend`. 해당 오브젝트를 통합 도시 Blender에 병합할 수 있다. 공개 정면·마당과 범위가 겹치는 기존 고유 전각 프록시는 소스 이름 검색에서 확인되지 않았다.
- `node --test tests/tongiljeon-exterior.test.mts`에서 Three.js Meshopt 로더, 좌표, 노드, 실제 배포 지역 DSM과 보정의 네 경계 높이, 내부 테라스와 마당의 높이, 주요 메시와 타일 지붕 폭을 검증한다. 별도 개발 폴더에서는 `TONGILJEON_PROJECT_TERRAIN`에 배포용 `gyeongju.glb`를 지정한다.
- 명판 글자 재생성이 필요하면 시스템의 Noto Serif CJK Bold(폰트 자체는 이 에셋에 포함하지 않음)를 `pyftsubset /usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc --font-number=1 --text=統一殿 --output-file=plaque.otf`로 필요한 글자만 준비하고 Blender 빌더의 `--plaque-font`에 지정한다. 배포 모델에는 변환된 문자 메시만 들어간다.

| 본전 정면 | 마당과 회랑 |
|---|---|
| ![통일전 정면 작업 렌더](../../renders/tongiljeon-facade.jpg) | ![통일전 측상방 작업 렌더](../../renders/tongiljeon-courtyard.jpg) |
