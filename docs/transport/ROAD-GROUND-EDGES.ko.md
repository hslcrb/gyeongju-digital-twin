# 경주 동남 산지도로 · 얇은 포장 끝을 지면에 연결

기존 광역 도로는 이미 Copernicus 지표를 따라 삼각형으로 굽고, 가려지는 지점에는 표본을 촘촘히 넣는다. 다만 지상 도로 가장자리는 대개 열린 한 면이어서 측면에서 보면 지면 위에 얇은 종이가 놓인 것처럼 보인다. 이번에는 **확인된 가장자리의 기존 정점에서 시작하는 좁은 두 단계 사면**을 추가했다. 기존 도로 상판·차선·넓이·종단, 지형 높이, 충돌 규칙은 그대로다. 큰 절토·성토, 옹벽, 열린 배수로, 연석, 차선의 실물 재건은 아니다.

## 자료

- [국립공원공단 경주 안내도](https://www.knps.or.kr/front/portal/visit/parkMap.do?parkId=121900)의 노선 번호와 산악 관계를 대조했다. [경주시의 토함산 945호선 공개 현장 자료](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=149&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=251979&parm_mnu_uid=1334&step=258), [경주시의 904호선 도로변 작업 사진·설명](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1341&pageNo=666&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=171975&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258), [시의회의 외남로 904·14호선 안내](https://gyeongju.go.kr/council/kr/minutes/fiveFreeview.do?cl_cd_sch=&cmt_sch=&flag=all&item_sch=&list_style=&mem_sch=&page=2&schwrd=&schwrp=&th_sch=&uid=161)를 참고했다. 사진 속 시설의 위치를 추정하지 않고 사진 픽셀도 배포하지 않는다.
- [국토교통부 도로배수시설 설계·관리 자료](https://www.codil.or.kr/filebank/original/RK/OTKCRK220754/OTKCRK220754.pdf)는 도로·길어깨·사면을 구분하는 참고다. 아래 폭·높이는 기존 가상 자산의 단면 값이며 법규 적합성·배수·교통안전·현장 설계 도면이 아니다.
- 기존 저장소의 road-detail ODbL 스냅샷에서 중심선과 노선 번호를 읽었다. © [OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright). 동남 타일의 실제 아스팔트 삼각형 외곽을 얻고, 위치·폭·방향이 [945호선 way 132428950](https://www.openstreetmap.org/way/132428950), [14호선 way 153504476](https://www.openstreetmap.org/way/153504476), [904호선 way 576325321](https://www.openstreetmap.org/way/576325321) 등 OSM 길 하나와 맞을 때만 판정했다. 기본 폭은 기존 모델과 같은 설계값이자 가상 폭이다.

## 범위와 판정

| 도로 태그 | 검증 조각 | 가장자리 길이 합 |
|---|---:|---:|
| 지방도 945 | 153 | 3,437.559m |
| 국도 14 | 9 | 230.219m |
| 지방도 904 | 6 | 27.142m |
| 합계 | 168 | 3,694.919m |

3.695km는 중심선 길이가 아니라 양쪽 및 분리된 가장자리의 합이다. 실제 노면 열린 가장자리 67,461쌍 중 4,566쌍을 후보로 대조했고, 4,398쌍은 지면 높이·원 포장 대응·중복 검사에서 제외했다. 31·929호선은 통과한 부분이 없다. 교량, 터널, 입체 분리 구간, 명시 보도, 접속부, 기존 주변 자산과 겹치거나 큰 단차인 위치는 보류했다.

1. 실제 가장자리에 같은 정점을 두고 첫 0.16m의 얕은 자갈 턱과 바깥 1.10m까지 떨어지는 별도 사면을 추가했다. 끝은 기존 DSM 32mm 밑으로 닿는다. 모델 높이차는 0.165–0.889m, 중앙값 약 0.423m다.
2. 최대 0.65m 간격의 5,934개 섹션에서 기존 포장과 바깥 4개 위치를 확인했다. 합계 23,736개 바깥 레이 이후, 사면의 바깥 면과 기존 삼각형 투영 교차도 검사했다. 공유 접합 첫 25mm는 수치 허용 범위다.
3. 정확한 비교 원본 12개 및 새 메시 SHA-256은 [검증 메타데이터](../../data/road-ground-edges-proof.json)에 있다. 배치 제안은 빌드에서 해당 바이트가 모두 일치할 때만 새 자산을 등록한다. 런타임은 광역 지형·도로 5타일·도색·신규 메시의 바이트와 원본 표시 상태가 맞을 때만 새 측면을 켠다. 실패하면 기존 도로는 그대로다. 운영 배포·실기기·지역 상세 조합 전체를 검증한 것은 아니다.

## 결과물과 그림

- [편집용 Blender](../../models/road-ground-edges.blend) · [Meshopt GLB](../../assets/road-ground-edges.glb) · [위치와 섹션](../../data/road-ground-edges.fit.json).
- 프로덕션 Vite를 별도 복사본에서 빌드했다. 실제 Chromium에서 관련 GLB만 허용한 960px 조건으로 신규 파일 요청 1회·검증 표시·캔버스 유지·JS 오류 0을 확인했다. 390px 조건에서 동남 타일 요청을 차단하자 새 층은 기다림으로 남고 캔버스는 유지됐다. 전체 지역 자산을 동시에 읽은 검사는 기기 환경에서 중단되어 이 비교에 포함하지 않았다.
- GLB를 실제 Meshopt로 열어 두 재질의 정점, 단면 폭과 지면 연결, 노선 수량, 입력 GLB 바이트까지 3개 테스트에서 확인했다.
- 각 위치에서 같은 Cycles 카메라와 조명으로 실제 동남 포장 옆의 새 사면만 켜고 끈 비교다. 지형 프리뷰는 실제 DSM을 표본으로 생성했고 새 자산에 포함되지 않는다. 운영 사이트나 현장 사진은 아니다.

| 노선 | 전 | 후 |
|---|---|---|
| 945 | ![945호선 전](../renders/road-ground-edges-945-before.jpg) | ![945호선 후](../renders/road-ground-edges-945-after.jpg) |
| 14 | ![14호선 전](../renders/road-ground-edges-14-before.jpg) | ![14호선 후](../renders/road-ground-edges-14-after.jpg) |
| 904 | ![904호선 전](../renders/road-ground-edges-904-before.jpg) | ![904호선 후](../renders/road-ground-edges-904-after.jpg) |

[굽기](../../scripts/build-road-ground-edges.py), [동일 시점 렌더](../../scripts/render-road-ground-edges.py). 저장소의 unpack-world-glbs로 12개 소스 GLB를 풀고, Blender Python의 Shapely 2.1을 BLENDER_VENDOR로 설정한다. 저장소 경로, 풀어 둔 GLB 경로, 출력을 생성기에 준다. 압축은 gltfpack -cc -noq -kn -km. GJ_EDGE_ASSETS에 실제 원본 assets를 넣어 node --test tests/road-ground-edges.test.mts를 실행한다.
