# 경주월드 드라켄 · 무궁화호 편성

드라켄 위의 무궁화호는 경주월드나 코레일의 실제 제휴·운영이 아닌 **팬 프로젝트의 가상 탑승**이다. 원본 차량은 8200호대 전기기관차에서 영감을 얻은 기관차와 무궁화호 여객차 모델이다. 실제 차량을 실측한 제작 도면이 아니다. 차량 모양을 유지하고 웹에서 장면에 맞게 균일 축소해 사용한다. 아래 원본 길이·높이는 팬 모델의 측정값으로, 실제 철도·놀이기구의 설계 수치나 호환 조건이 아니다.

## 실제 사용한 원본

- [Korail-digital-twin_Mugunghwaho 고정 커밋 5d17fcc](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/tree/5d17fcc750de13e9c26a41fc16bc542ae1992541)의 `models/train.blend`를 바이너리로 읽어 정확한 Git blob `bacee08d79ab3e2dc038bdb2920ea685a7222a8e`를 확인했다. 에버랜드 작업에서 한 번 재생성한 Blender 컨테이너나 차량을 새 모양으로 다시 만드는 대신, 해당 원본 파일 **자체의** 기관차와 객차를 열었다. 개방 가능한 문들의 계층과 대차, 지붕 집전장치, 객실 좌석·통로와 운전실을 보존했다. 스튜디오 조명·바닥·카메라와 코레일 트윈의 정거장은 제외했다.
- [원본 korail.svg](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/blob/5d17fcc750de13e9c26a41fc16bc542ae1992541/korail.svg) Git blob `60ed896f749f9470c108ce0da8714544da3955c0`도 대조했다. SVG의 실제 표시 경로는 세 개이며, 두 그라데이션 경로의 클리핑 윤곽이 표시 경로와 동일하므로 그라데이션·중복 정의를 제거해도 형상은 달라지지 않는다. 원래 경로와 변환을 유지하고 Blender에서 면으로 테셀레이션한 뒤 두께 5mm의 닫힌 메시로 변환했다. 양쪽에서 읽는 방향이 맞도록 각 실루엣을 적절히 회전했다. 기관차·객차 모두 밝은 띠 안쪽에 부착하고, 차체 표면 곡률에 맞추어 돌출량을 일정하게 두었다. 적용 색상은 무광에 가까운 진한 남색 `#102849` 하나이며, PNG나 SVG 텍스처는 없다.
- [에버랜드 티익스프레스 작업 기록](https://github.com/hslcrb/everland-resort-digital-twin/blob/main/docs/MUGUNGHWA-T-EXPRESS.ko.md)은 원본 차량, 촬영 지점과 편성 구성의 선례로 참고했다. 티익스프레스 선형·탑승동과 드라켄 선형을 혼용하지 않는다.

| 항목 | 편집·실행 기준 |
| --- | --- |
| 기관차 / 객차 루트 | `DrakenLocomotive` / `DrakenCoach` |
| GLB 좌표 | 미터, +Y 위, +Z 전진, 차체 중심 XZ 0 |
| Blender 좌표 | 미터, +Z 위, -Y 전진; 작업 비교를 위해 객차 루트만 X +5m에 주차 |
| 최저점 | 원본 두 차량 모두 GLB Y 0.2m. 웹 주행 변환이 모형 자산의 차량 높이를 보정한다. |
| 전장 | 연결부 포함 기관차 약 19.81m, 객차 약 23.57m |
| 로고 | 기관차 좌·우 2개, 객차 좌·우 2개. 4개 모두 Blender에서 비다양체 모서리 0개 |
| 압축 | Meshopt 단일 GLB 668,880바이트, 외부 이미지 요청 없음 |

## 재현

고정 커밋에서 원본 두 파일을 받아 경주 프로젝트 루트에서 다음 명령을 실행한다. 생성기는 두 파일을 읽기 전에 Git 객체 해시가 다르면 실패하도록 했다.

```sh
blender -b -t 4 --python-exit-code 1 --python scripts/draken-train.blender.py -- \
  --stock /path/to/upstream/models/train.blend --svg /path/to/upstream/korail.svg --out out/draken
npx --no-install gltfpack -i out/draken/draken-mugunghwaho-raw.glb \
  -o assets/draken-mugunghwaho.glb -cc -vpf -vn 12 -kn -km
blender -b -t 4 --python-exit-code 1 --python scripts/render-draken-train.py -- \
  --stock out/draken/draken-mugunghwaho.blend --out docs/renders/draken-korail-train.jpg
node --test tests/draken-train-asset.test.mjs
```

브라우저와 같은 Three.js Meshopt 디코더로 실제 배포 GLB를 재개방하고, 기관차·객차 루트가 각각 원점인지, 원래 미터 치수를 유지하는지, 차체마다 왼쪽·오른쪽 메시 한 개씩이 있는지, 렌더 재질이 정확한 남색 불투명 재질인지 확인했다. 아래 이미지는 동일 차량·로고 메시를 Blender에서 촬영한다. 레일과 스튜디오 조명은 배치 확인용으로만 넣었고 GLB에 내장되지 않는다.

![기관차와 객차의 밝은 도색 위에 남색 코레일 로고 메시가 장착된 검증 렌더](../../renders/draken-korail-train.jpg)
