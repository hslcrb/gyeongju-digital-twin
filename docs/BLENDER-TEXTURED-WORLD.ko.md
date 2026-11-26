# 텍스처가 있는 GLB를 Blender 도시 원본에 넣기

계림 GLB처럼 잎 재질에 이미지가 내장된 곳이 들어오면, 예전 도구는 실제 파일을 디코딩하기 전에 작업을 중단했다. 이제 웹 GLB를 Three.js 씬으로 올렸다가 다시 내보내지 않고, [Khronos의 Meshopt 버퍼 규칙](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Vendor/EXT_meshopt_compression/README.md)에 따라 압축된 버퍼 뷰만 풀어 준다. PNG 원본 바이트, 재질·노드·변환, 인스턴스 데이터는 그대로 남는다. 웹 배포 GLB 자체를 바꾸거나 새로운 텍스처를 외부에서 받아오지 않는다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/assemble-world.blender.py -- \
  out/world-editable out/gyeongju-editable.blend
```

특정 모델만 조사하려면 디렉터리 뒤에 `gyerim-woodland.glb east-historic-garden.glb`처럼 파일 이름을 지정할 수 있다. 첫 명령은 선택 파일만 만들고, 두 번째 명령으로 도시를 조립할 때는 지역 모델(`gyeongju.glb`)과 도심 기본 레이어도 있어야 한다. 전역 숲의 웹 전용 스톡은 조립 목록에 넣지 않는다. 일반적인 외부 URI·DRACO 또는 모든 GPU 압축 텍스처 형식을 변환하는 도구는 아니다. 필요한 형식을 지원하는 Blender의 glTF 가져오기가 전제다.

동부사적지의 근거리 꽃과 원거리 실루엣은 같은 뿌리를 쓴다. 웹은 둘을 거리별로 교체한다. Blender 도시 편집본에서는 처음부터 두 겹이 겹쳐 보이지 않도록 원거리 꽃의 화면·렌더 표시를 끈다. 원거리 데이터도 편집용으로 남는다.

`node --test tests/world-unpack.test.mjs`는 실제 계림 GLB의 모든 버퍼, 문서의 재질·인스턴스 정보, 내장 이미지가 같은지 검사한다. 단일 도시 조립은 밤 작업의 저작 장면을 원본 그대로 모으는 [별도 단일 파일 절차](NIGHT-BLENDER-MASTER.ko.md)와 용도가 다르다.

실제 Blender 4.3.2로 지역·도심·계림·동부사적지 4개 선택 레이어를 조립해 저장한 뒤 다시 열었다. 계림의 512×384 내장 잎 이미지가 남았고, 꽃의 원거리 배치 10,554개와 그 원형 8개의 렌더 중복이 없는 상태를 확인했다. 이는 전체 실서비스 자산 성능을 측정한 것이 아니다.
