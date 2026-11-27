# 월정교 외관

경주시 교동 남천 위에 현재 보이는 **2008–2018년 복원 월정교**를 대상으로 한다. 통일신라 당시 건축의 실측 원본으로 설명하지 않는다.

| 근거 | 반영 |
|---|---|
| [경주시 문루 복원 막바지 현장 자료](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1340&pageNo=446&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=127370&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) | 다리 부분 66.15m, 양쪽 문루는 정면 5칸·측면 3칸, 17.7m×9.6m의 구조 여유와 15.67m 최고 높이를 기준으로 삼았다. |
| [경주시 상량식 기록](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=88632&step=258) · [한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0067041) | 상량식의 9m 폭을 목조 교량 상판 표현 기준으로 삼았다. 대백과사전의 13m와는 기준이 다를 수 있어 같은 부위의 실측치로 혼용하지 않았다. 처마는 상판보다 넓게 만들었다. |
| [경주문화관광 월정교](https://www.gyeongju.go.kr/tour/page.do?area_uid=49&cmd=2&code_uid=1012&mnu_uid=4716) · [공개 측면 사진](https://img.trippose.com/thum/1094021/800/533) | 수면 위에 드러나는 네 석조 교각과 긴 목조 누교, 붉은 기둥, 녹색 단청, 지붕 기와선, 양쪽 문루 및 강둑 계단을 대조했다. 사진 원본은 텍스처로 옮기지 않았다. |
| [국가유산 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333704570000&ctptUid=13898859678292301065) · [OSM 위치 외곽](https://www.openstreetmap.org/way/712570832) | 현재 복원 범위와 기존 지도 중심·남북 축을 확인했다. OSM © OpenStreetMap contributors. |

네 석조 교각은 층별 줄눈·명암·뾰족한 물받이 방향을 따로 모델링했다. 보행 누교는 옆면이 비치는 반복 기둥·난간·공포, 바닥 판재, 별도 기와 골과 처마 끝을 갖는다. 양쪽 문루의 입구는 막힌 상자가 아니라 좌우 기둥 사이가 보이도록 구성했다. 단청은 사진의 색대와 간격을 참조한 단순화다. 문양, 편액 서체, 세부 돌 배치 및 좌우 강둑의 측량 형태는 재현하지 않았다. 전시실과 내부 관람 동선은 제외했다.

편집 가능한 Blender 원본은 m, 웹 GLB는 기존 경주 좌표계 km 단위다. 물과 둔치는 짧은 맥락만 제공하는 근사다. 기존 지명 투영점에 맞추었지만 사진 기반 외관으로 내수면·고저 및 폭의 정밀성을 단정하지 않는다.

```sh
blender -b -t 8 --factory-startup --python-exit-code 1 --python scripts/woljeonggyo.py -- out-woljeonggyo --render
npx --no-install gltfpack -i out-woljeonggyo/woljeonggyo-raw.glb -o assets/woljeonggyo.glb -cc -vpf -vn 12 -kn -km
node --test tests/woljeonggyo-exterior.test.mjs
```

![월정교 복원 외관을 남천 건너편에서 조망한 Blender 렌더](../../renders/woljeonggyo-exterior.jpg)
