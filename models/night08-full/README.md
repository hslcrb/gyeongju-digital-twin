# 8회차 Blender 원본

송대말 구등대·신등대와 주변 갯바위, 오류고아라해변 백사장 뒤 두 해송 숲, 교촌마을 최부자댁, 경주 오릉을 **네 장면이 있는 하나의 편집용 .blend**로 저장했다. 각 파일은 같은 원본 바이트를 나눈 조각이고, 개별 장면이나 압축을 다시 거친 사본이 아니다.

저장소를 내려받고 루트에서 실행한다.

```sh
python scripts/restore-night-blend.py models/night08-full/manifest.json out/gyeongju-night-facilities-08.blend
```

파트와 완성 파일의 크기 및 SHA-256을 모두 확인한 뒤에만 저장한다. 같은 이름의 파일을 덮어쓰지 않는다. 장면 메뉴에서 네 곳을 선택할 수 있다. 앞선 회차와 하나로 모으려면 [모든 밤 작업의 통합 .blend 절차](../../docs/engineering/NIGHT-BLENDER-MASTER.ko.md)를 사용한다. 이 8회차 원본도 합칠 때 자동으로 복원된다.

[진행표와 실제 렌더](../../docs/devlog/milestones/NIGHT-PROGRESS-20261127.ko.md).
