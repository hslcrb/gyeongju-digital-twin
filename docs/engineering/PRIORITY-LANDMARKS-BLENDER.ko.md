# 우선 시설 6곳 편집용 Blender 한 파일

[경주 우선 시설 Blender 원본](../../models/gyeongju-priority-landmarks.blend). 시설 6개의 고유 편집 씬을 한 파일에 담았다. 광역 도시 전체와 127개 갤러리 모델을 모두 담았다는 뜻은 아니다.

| 편집 씬 | 메시 객체 | 개별 개발기 |
|---|---:|---|
| 경주시청 | 88 | [본관 보존과 신관·별관·증축관](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) |
| 대릉원 서남 돌담길 | 4 | [돌·기와와 기존 도로 접합](../places/downtown/DAEREUNGWON-STONEWALL.ko.md) |
| 경주타워 · 음각 | 49 | [음각 절개와 유리](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) |
| 황룡원 중도타워 · 양각 | 50 | [층별 처마와 난간](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) |
| 화랑전시관 · 지형 정합 | 26 | [사각 함몰 보정](../transport/HWARANG-ROAD-GRADE.ko.md) |
| 프리미엄댄스학원 · 동쪽 외관 | 78 | [2024년 도로 사진의 간판·3층](../places/civic/PREMIUM-DANCE-BUILDING.ko.md) |

Blender 4.3.2에서 저장하고 새 프로세스로 다시 열었다. **6개 씬, 295개 메시 객체**, 외부에 링크된 씬·컬렉션·객체·메시·재질·이미지 0개다. 원래 데이터 블록을 복사했고, 씬 안의 카메라·조명은 유지한다. 현장 치수와 추정의 구분은 각 개발기에 따른다.

```sh
blender -b --python scripts/combine-priority-landmarks.blender.py -- /path/to/new-landmarks.blend
```

[광역 편집 원본](../../models/gyeongju-world.blend)은 기존 상태다. 최신 개별 조경·학교 접지·조명이 광역 월드에 자동 삽입됐다고 보지 않는다.
