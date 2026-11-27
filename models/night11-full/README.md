# 11회차 Blender 편집 원본

이 묶음은 서천 남쪽 연결, 동성벽과 향일문, 경주시립도서관의 현존 본관, 전촌 해송 두 숲의 네 장면을 원본 그대로 담았다.

저장소 루트에서 실행하면 하나의 Blender 파일이 생성된다.

```sh
python scripts/restore-night-blend.py models/night11-full/manifest.json out/gyeongju-night-facilities-11.blend
```

두 파트를 합친 결과의 크기와 SHA-256을 모두 비교한 뒤에만 파일을 쓰고, 기존 파일을 덮지 않는다. 모두 한 파일로 모아 열 때는 [전체 야간 Blender 원본 조립 절차](../../docs/engineering/NIGHT-BLENDER-MASTER.ko.md)를 사용하면 이 원본도 자동으로 포함된다. 서천은 예전 회차의 변경 전 장면과 이번 연결 이후 장면이 각각 보존된다. 웹에는 최신 연결 장면만 한 번 올라간다.

[진행표와 실제 렌더](../../docs/devlog/milestones/NIGHT-PROGRESS-20261127.ko.md).
