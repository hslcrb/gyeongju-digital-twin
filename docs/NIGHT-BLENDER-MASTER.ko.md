# 밤사이 편집 원본을 Blender 한 파일로 열기

각 회차에 추가한 편집 원본들을 한 파일의 여러 장면으로 합칠 수 있다. 같은 도시의 월드 좌표로 배치하는 데 쓰는 웹 GLB나, 기존 경주시 전역 기본 도시는 바꾸지 않는다. 이 통합본은 밤사이 작업한 시설·공원·해안에 쓰인 편집 장면 목록이다.

저장소를 내려받아 그 루트에서 실행한다.

```sh
blender -b --python-exit-code 1 -P scripts/assemble-night-packages.blender.py -- out/gyeongju-night-master.blend
```

완료 후 Blender에서 `out/gyeongju-night-master.blend`를 하나만 열고, 화면 위쪽의 장면 메뉴에서 회차와 장소를 선택하면 된다. 보문·감포 묶음처럼 큰 전체 보관본이 있는 회차는 크기와 SHA-256을 확인한 뒤 자동으로 합쳐 사용한다. 직접 열어 볼 수 있는 작은 묶음 역시 그대로 남기며, 이미 존재하는 출력 파일은 덮어쓰지 않는다.

## 경주시 연속 월드와 편집 장면도 한 파일로 열기

앱에 쓰는 월드 좌표를 가진 도시 장면까지 같이 열려면, 도시를 먼저 조립하고 그 Blender에 더할 장면을 함께 지정한다. 저장소 루트에서 사용한다.

```sh
npm ci
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-editable.blend
blender -b --python-exit-code 1 -P scripts/assemble-night-packages.blender.py -- out/gyeongju-everything.blend --world out/gyeongju-editable.blend
```

최종 `out/gyeongju-everything.blend` 파일 하나를 열면 첫 장면이 **경주시 연속 도시 편집 월드**이고, 장면 메뉴에서 저작 원본들을 고를 수 있다. 첫 장면은 미터 단위이며 각 GLB 지형·시설 레이어가 따로 남는다. 원본 편집 장면을 동일 좌표에 또 포개거나 편집 구조를 하나로 합치지 않는다. 첫 단계는 갖고 있는 GLB를 사용하므로 빠진 기존 자산까지 새로 만들지는 않는다. 웹 전용 렌더 동작과 예보 API는 Blender 안에서 그대로 실행되지 않는다. 최종 파일에는 이미지와 메시가 내장되고, 입력 파일을 덮어쓰지 않는다.

실제 재개봉 시험은 지역·도심·감포·학교와 여러 신규 문화시설을 포함한 15개 GLB를 도시 1장면으로 구성해, 저작 원본 66장면과 함께 열었다. 검수 파일은 총 67장면, 도시 메시 477개, 전체 메시 객체 18,562개, 내장 이미지 9개였다. 도시가 첫 화면으로 열리고 원본 파일 링크에 의존하지 않는다. 앱 전체 자산을 재현한 성능 시험은 아니다. 이후 16회차 최종 원본을 더해 같은 도시 입력으로 다시 연 검수본은 71장면, 메시 객체 18,679개, 내장 이미지 9개이며 첫 도시 장면은 여전히 메시 477개였다.

## 실제 확인

1~19회차를 가지고 단일 파일을 만들었고, Blender 4.3.2에서 재개봉해 **82개 장면, 장면별 총 18,502개 메시 오브젝트, 내장 이미지 9개**를 확인했다. 보문정의 가을 수목과 별도로 편집할 수 있는 동부사적지 꽃 포기까지 포함됐다. 이 출력을 읽는 데 원본 묶음 연결이나 온라인 텍스처를 다시 요구하지 않는다. 이후 같은 규칙으로 이름을 붙인 저작 묶음을 넣으면 통합 시 자동으로 더해진다.

[각 회차의 실제 렌더, 지도 출처·한계 및 배포 검증](NIGHT-PROGRESS-20261127.ko.md).
