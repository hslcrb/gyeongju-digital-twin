# 감포 중앙도시계획도로: 개통 전후 자료 대조

감포의 마지막 개통 구간을 기존 웹 지형 위에 옮기기 전에 날짜, 노선, 관측 가능한 형상을 분리했다. 기준 저장소는 `c888dc4aac723986ed7d2491be469f9adc391afe`다. [앞선 도로 검수](ROAD-AND-FACADE-EVIDENCE.ko.md)의 19개 GLB 카탈로그와 [기존 감포 접근 회랑](../places/coast/GAMPO-CORRIDOR.ko.md)의 범위를 그대로 구분한다. 후자는 대체로 국도 4호선을 따르는 **38.245km** 도시–항구 회랑이며, 이 문서의 **3.97km** 감포 읍내 간선도로가 아니다.

![2019년 3.105km, 2023년 865m, 2025년 730m가 서로 다른 자료·범위임을 표시한 감포 개통 도식](../renders/gampo-evidence-timeline.svg)

## 날짜와 길이를 같은 숫자로 합치지 않는다

| 자료 | 확인된 내용 | 이 자료만으로 판단할 수 없는 것 |
| --- | --- | --- |
| [2020년 3월 협약·사업 보도](https://gyeongju.go.kr/news/page.do?mnu_uid=1328&parm_bod_uid=182448&step=258) | 당시 감포 육거리와 송대말 입구 사이에서 약 830m의 미개설 사업을 설명했다. | 실제 완공 위치·길이, 현재 만들어진 차로 폭이나 포장 상태. |
| [민선 7기 계획서, 인쇄 162–163쪽](https://www.gyeongju.go.kr/design/mayor/img/sub/7th_plan_down.pdf) | 계획상 3.14km 및 감포수협 냉동공장–감포고 앞의 0.83km 후속 구간을 기술했다. | 나중의 730m와 시·종점 및 공사 경계가 같다는 추정. |
| [2023년 1월 경주시 중간 발표](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=251323&step=258) | 2019년 초 3.105km 선개통, 당시 남은 옛 수협–국제통상마이스터고 구간 865m를 제시했다. | 2023년 발표 당시 예정대로 개통됐다는 확인이나 준공 도면. |
| [2025년 12월 12일 시 공식 준공 보고와 사진](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=310160&step=258) | 12월 11일 준공식. 전촌사거리–오류해수욕장 3.97km, 사업 폭 15m. 마지막 읍사무소–감포중·고교 삼거리 730m에는 절개지와 송태교 공사가 포함됐다. | 15m가 아스팔트 폭이라는 결론, 옹벽 높이, 교량의 상판·하부 실측 형상, 사진 밖 구간. |
| [2026년 시의회 감사 자료](https://search.gyeongju.go.kr/council/viewer/minutes.do?uid=11785), [가로등 공사 공고](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=424&parm_bod_uid=316426&step=258) | 구간별 절개·옹벽과 후속 설비가 별도 검토 대상이라는 근거. | 옹벽과 설비를 도로 전체에 복제하거나 설비 공고를 설치 완료로 보는 것. |

## 사진과 좌표를 연결하는 절차

1. 시 게시물의 [준공식 원본 사진](https://www.gyeongju.go.kr/upload/board/board_1334/bod_310160/56A0CC9C20DB4DE2A3D993000C84C932.jpg)(첨부명 `1765438723323.jpg`, 3000×1999, EXIF 2025-12-11)을 확보해 확인했다. 사진은 행사 무대를 촬영했고 배경의 항공 그림은 촬영 시점과 축척이 확인되지 않는다. 주행면·교량 단면의 직접 증거로 사용하지 않았다. 원본 SHA-256: `55e3eb60be01400161ec9e1e5f6226ff3cc2407409821da2777b8cf865e1c15c`.
2. [감포읍 행정복지센터](https://www.gyeongju.go.kr/village/gampo/page.do?mnu_uid=352) 감포로8길 14-8, [감포중·고교 캠퍼스](https://www.gbe.kr/gj/na/ntt/selectNttList.do?bbsId=2748&mi=5135) 감포로12길 20은 자료를 찾는 기준점이다. 기관 출입구·주소 핀과 삼거리 또는 도로 중심선은 다르다.
3. 정확한 구간에 가까운 공개 지도와 이미지의 시점을 먼저 맞춘다. 고가·교량·일반 포장·옹벽·별도 보행/자전거 연결을 한 덩어리로 만들지 않는다. 이전 지형과 새 도로가 겹쳐 보이면 상판 소유 레이어를 GLB에서 먼저 찾는다.
4. 검증된 새 형상만 별도 Blender 메시로 만들고, 실제 호스트의 원본 바이트와 주변 도로 유지 여부를 확인한다. 렌더는 같은 카메라로 전후를 비교한다. 이 문서의 도식은 자체 제작이며 원본 사진은 참조 링크만 제공한다.

```mermaid
flowchart LR
    A[공문과 정확한 사진 날짜] --> C{같은 구간인가?}
    B[지도 중심선과 현행 호스트 GLB] --> C
    C -- 불명확 --> D[기존 메시 유지 / 미확인 기록]
    C -- 근거 합치 --> E[도로 상판·가장자리·교량 분리]
    E --> F[새 메시 및 겹침·원본 보존 시험]
    F --> G[같은 카메라 렌더와 검증 수치]
```

## 후속 시설 자료

- [카페 미실의 경주시 공개 기사](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6) 원본 사진 3장을 확보했다. [마당 사진](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231115.jpg)은 꺾인 한옥 날개의 목재와 기와, [위쪽 사진](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231149.jpg)은 기와면과 처마를 비교할 수 있다. 유리 뒤의 내부나 반대편 벽으로 증거를 확장하지 않는다.
- [성동시장 시 공식 영상](https://www.youtube.com/watch?v=vScSMC9TdD0), [상인회가 의뢰한 2024 제작 영상](https://www.youtube.com/watch?v=4PIUiK8nHbU), [시의 동·서·남문과 중앙 통로 정비 기록](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=239376&step=258)을 비교 대상으로 남긴다. 현재 입구 모델의 제작 범위와 시장 전체 지붕·통로 길이는 다르다. 어느 방향의 지붕인지 독립적으로 확인하기 전까지 새 통로를 그리지 않는다.
