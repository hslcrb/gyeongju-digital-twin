# 황성초등학교 본관 외관: 2025~2026 공개 사진 재검토

**결론: 모델 유지.** 학교알리미와 전국초중등학교위치표준데이터에서 같은 경주 황성초등학교(경상북도 경주시 양정로287번길 12, 학교 코드 B000006977)를 확인했다. 하지만 검토한 최신 공적 공개 자료에는 현재의 본관 외피에서 창틀·벽돌·지붕 또는 입면 마감 등을 근거리에서 바꿀 만한, 촬영 연도와 대상이 모두 확인되는 사진 증거가 부족했다. 신축·리모델링 완료 상태도 추정하지 않았다.

| 확인 자료 | 판단 |
| --- | --- |
| [전국초중등학교위치표준데이터](https://www.data.go.kr/data/15021148/standard.do) · [학교알리미](https://www.schoolinfo.go.kr/ei/ss/Pneiss_b01_s0.do?SHL_IDF_CD=8264b788-fb7d-45d9-819a-f6e5b2b91255) | 기관명과 주소를 확인하는 자료이며 본관 외피 상태를 보여 주지 않는다. |
| [공식 학교 누리집](https://school.gyo6.net/hwangsung/main.do?sysId=hwangsung) | 대표 이미지는 기존 모델 제작 때도 대조한 자료다. 페이지에서 촬영 일자나 최신 외관으로 갱신된 시점을 확인하지 못했다. |
| [경주교육지원청 2026-10-21 자료](https://www.gbe.kr/gj/na/ntt/selectNttInfo.do?mi=5382&nttSn=1657253) | 날짜 있는 실외 사진이지만 행사 및 배경 중심이다. 본관의 상세 외피를 고쳐 그리는 근거로 쓰지 않았다. |
| [경주시 2026-11-05 자료](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=338651&step=258) | 같은 학교 부근으로 확인되지만 시가 공개한 사진의 대상은 인근 공공 산책로에서 열린 행사다. 본관 근접 외관 자료에서 제외했다. |
| [경상북도의회 2026-10-06 교육위원회 심사보고서](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&pcode_sch=&proc_sch=&prop_sch=&sdate=&search_code=C190&uid=B14636D413E0FD91F99EFDFAD75CFE49) | 같은 주소의 기존 본관과 후관을 확인했다. 2027년 본예산 신청의 리모델링 계획을 다룬 것으로, 공사 완료나 현재 입면 상태를 보여 주는 사진은 아니다. |
| [경주신문 2013년 외관 사진](https://www.gjnews.com/news/view.php?idx=35218) | 기존 대표 외관의 출처 중 하나지만 최신 실물 비교 목적에는 사용하지 않았다. |

기존 공개 대표 외관 외에 새 입면, 내부, 부지, 동선은 만들지 않았다. 출처의 인물·행사·표지판 이미지를 산출물에 복제하지 않았다. 모델이 바뀌지 않았으므로 교체 Blender·GLB 및 차이가 있는 것처럼 보이는 전후 렌더를 만들지 않았다. 기존 이름·학교 주소와 과거 사진 근사 모델이라는 설명은 그대로 유효하다.

기존 `node --test tests/hwangseong-exterior.test.mts` 3개 통과(월드 위치, Meshopt 로드 및 외관 이름, 새 GLB 장착 시에만 기존 도식이 숨는 동작).
