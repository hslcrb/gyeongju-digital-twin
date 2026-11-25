# 경주 교육시설 외부 위치 표시

이 패스는 공개 주소와 지도상의 위치를 기존 경주 지형에 연결한다. 실제 외벽·출입구·시설 배치·운영을 재현한 모델이 아니다. 세 지점 모두 외부용이며 실내, 정문·후문, 경계·보안 시설, 교내 이동선 및 학생 정보를 입력에 넣지 않았다. 시설과 관련 없는 검색 이미지, 개인 인물이 포함된 사진, 학교 이름이 비슷할 뿐인 자료는 사용하지 않았다.

| 위치 | 위치 확신 | 화면에 들어가는 것 |
| --- | --- | --- |
| 불국유치원 | [유치원알리미](https://e-childschoolinfo.moe.go.kr/presch/preschSumry.do?pPresch=R100005897) 공시 주소와 [주소 연결 지도 지점](https://map.kakao.com/link/map/%EB%B6%88%EA%B5%AD%EC%9C%A0%EC%B9%98%EC%9B%90,35.8504380936575,129.239182939805) | 지점의 주황 원형 표식만. 공시 화면의 상태 표시와 부속 정보가 일치하지 않아 현 운영·이전 여부를 모델에서 판정하지 않았다. 실제 건물 모양으로 해석하면 안 된다. |
| 황성초등학교 | [전국초중등학교위치표준데이터](https://www.data.go.kr/data/15021148/standard.do)의 B000006977 지점 및 학교알리미의 도로명주소 | [경상북도의회 공개 자료](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&sch=&sdate=&search_code=C190&uid=656C0937BA06D56747A1AE27706858B0)의 본관 3층·후관 2층을 층별 띠로만 표현한다. 두 덩어리의 화면 방향·간격·높이·재료는 도식이며 공사 완료 상태나 실제 배치가 아니다. |
| 근화여자중학교 | [경주교육지원청 학교 위치도](https://www.gbe.kr/gj/cm/cntnts/cntntsView.do?cntntsId=860&mi=4920)와 [공개 지도상 여중·여고 공유 부지](https://mapcarta.com/W480573276) | 보라 원형 표식만. 지도 값은 두 학교 공유 부지의 대표점이다. 해당 점을 여중 교사동이나 입구라고 간주하지 않았다. © OpenStreetMap contributors (ODbL). |

## 재생성과 통합

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/education-exteriors.py
node --test tests/education-exteriors.test.mjs
```

원본은 Blender 4.3.2로 생성하고, 해당 장면을 독립 GLB로 내보낸다. 원본 도시 장면 및 원본 GLB는 덮어쓰지 않는다. 소스 스냅샷의 DEM 삼각형 보간, 투영 원점 및 2배 표고를 동일하게 사용한다. 생성된 장소 메타데이터 `src/education-exteriors.json`은 기존 장소 데이터와 같은 단위이며, glTF 배치와 일치한다. 네트워크나 외부 이미지가 없는 GLB다. 위성 사진·약도·로고를 복제하여 배포하지 않았다.

테스트는 파일 스코프, 실제 Three.js GLTFLoader를 통한 로딩, 지면과의 앵커 일치 및 도식 층수 보존을 확인한다. 이 테스트는 실제 학교 외벽의 정확성, 호스팅 인증 또는 브라우저 상호작용을 판정하지 않는다. 사이트 통합·배포는 별도 검증이다.
