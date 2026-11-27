# 경주 디지털 트윈 제작 과정과 한 블록 실습

[한국어](BUILD-HOWTO.ko.md) · [English](BUILD-HOWTO.en.md) · [日本語](BUILD-HOWTO.ja.md)

## A. 경주 디지털 트윈은 어떻게 만들었나

**원자료 → 좌표를 맞춘 Blender 메시 → GLB → 하나의 Three.js 장면** 순서다. 광역 배경은 행정 경계, Copernicus 표고, 시점을 기록한 OpenStreetMap(OSM) 추출본을 결합한다. OSM으로 도로·철도의 선형과 일부 건물 외곽을 얻을 수 있지만, 모든 건물의 높이와 지붕, 창문, 차로 폭까지 확인되는 것은 아니다. 대표 시설의 바깥 형태는 공개 사진과 공식 배치도로 대조한다. 확인하지 못한 실내, 정면, 장식은 검증한 것처럼 만들지 않는다. Copernicus의 DSM은 지면 위 수관과 건물 높이의 영향을 받을 수 있다. 광역 배경의 250 m 재표본화와 화면용 표고 2배 강조도 지면 실측을 뜻하지 않는다. 정밀 레이어는 별도 입력과 검수 근거를 둔다.

- **준비:** `scripts/prepare.py`는 동경 129.211°, 북위 35.832°를 기준으로 경도·위도 차이를 동·북 방향의 근사 미터 좌표로 바꾼다. 합성용 스냅샷은 `data/gyeongju-scene.json.gz`다. 원자료의 시점, 출처 표기, 추출에 필요한 파일은 [출처와 재생성](../data/SOURCES.ko.md)에 있다.
- **모델링:** `scripts/model.py`는 스냅샷으로 광역 Blender와 GLB를 만든다. 더 정밀한 시설에는 전용 생성 코드와 Blender 원본을 둔다. 상세 메시로 교체하기 전에 지형에 맞추고 도로·주변 건물 간섭을 검사한다. 광역 베이스를 재생성하는 것과 도시 레이어를 이름 있는 컬렉션으로 조립하는 것은 다르다. 후자는 [연속 장면 문서](../engineering/CONTINUOUS-WORLD.ko.md)를 참고한다.
- **웹:** `vite.config.ts`는 일부 레이어에 대해 파일 유무와 실제 메시 검증 결과를 확인한다. 예를 들어 상세 시설이 유지해야 할 도로를 가리는지 검사한다. `src/main.ts`는 `GLTFLoader`와 `MeshoptDecoder`로 GLB를 읽으며 상세 모델도 광역 배경과 같은 좌표에 둔다. 관람 장소 전환은 주로 카메라를 옮기는 동작이다. 출력물은 정적 파일이고 브라우저가 접속할 때마다 전국 OSM 원본을 받지 않는다.
- **검수:** 원본 자료와 기존 렌더를 같은 카메라 각도로 대조한다. 위치 오차, 겹친 면, 도로 침범, 지면 이음을 눈으로 확인한다. 네트워크 상태 코드뿐 아니라 실제 메시가 보이는지도 확인한다.

접근 권한과 필요한 자산이 있는 체크아웃에서 Node **22.18.0 이상**을 사용한다. 아래 명령은 실제 패키지 스크립트에 맞췄다. `build`는 Vite로 빌드하기 전에 타입을 검사한다.

```sh
npm ci
npm test
npm run build
npm run dev
```

**광역 베이스를 별도 폴더에 재생성**하려면 Blender 4.3.2와 내장 Python ABI가 맞는 Shapely 2.1.2를 준비한다. Blender 기본 환경에서 불러오지 못할 때는 해당 패키지가 들어 있는 경로를 `BLENDER_VENDOR`에 지정한다. 아래는 추적 중인 파일을 덮어쓰지 않는다. `--render`와 원자료 재수집 방법은 [출처와 재생성](../data/SOURCES.ko.md)을 참고한다.

```sh
mkdir -p out/howto
blender -b --factory-startup --python-exit-code 1 \
  --python scripts/model.py -- data/gyeongju-scene.json.gz out/howto
npx --no-install gltfpack -i out/howto/gyeongju.glb \
  -o out/howto/gyeongju-packed.glb -cc -vpf -vn 12 -kn -km
```

이 명령은 저장소 소스와 기존 문서에 맞춘 절차이며, 이번에 광역 전체를 처음부터 빌드했다는 뜻은 아니다. 아래 한 블록 예제는 Blender 4.3.2에서 내보내고 Vite 빌드 및 로컬 HTTP 파일 전송까지 별도로 확인했다. Three.js가 Node에서 GLB를 읽고 예상 크기를 반환하는 것도 확인했다. 기기별 렌더링 성능은 측정하지 않았다.

## B. 처음 만드는 한 블록 디지털 트윈

### 1. 확인할 수 있을 만큼 작게 시작하기

100–300 m 길이의 공개 도로 구간에 대표 건물 1개와 교차로 1개를 고른다. 도로 모서리 두 곳과 건물 입구를 지도에 표시해 점검 기준점 3개로 삼는다. 시작할 때는 텍스처를 모으기보다 도로 가장자리와 주변 건물 덩어리부터 맞춘다. 자료별 URL, 자료·관찰 시점, 라이선스, 출처 문구, 재배포 조건, 정확도와 해당 자료로 확인할 수 있는 사실을 표로 남긴다.

- [OpenStreetMap 추출본](https://download.geofabrik.de/)은 지도에 기록된 도로 중심선과 외곽 확보에 쓴다. 사용했다면 뷰어에서 [OpenStreetMap 출처](https://www.openstreetmap.org/copyright)를 볼 수 있게 한다. 파생 데이터베이스를 배포할 때는 직접 만든 메시나 코드의 라이선스와 별도로 ODbL 조건을 확인한다.
- 의도한 결과물에 사용할 수 있는 표고 자료를 고르고 지표의 DTM인지 수관·건축물을 포함할 수 있는 DSM인지, 표본 간격은 얼마인지 기록한다. 성긴 표고 표본으로 보도 턱까지 맞출 수는 없다. 평탄한 곳의 첫 실습은 임시 평면으로 시작해도 되지만 그 사실을 문서에 표시한다.
- 공개 사진이라는 이유만으로 텍스처 재사용이 가능한 건 아니다. 직접 찍었거나 필요한 이용 허락이 있는 사진만 재질에 쓰고, 나머지는 형태 참고 후 오리지널 재질을 만든다. 공식 지도, 폰트, 이미지, 간판 에셋은 각각의 재배포 조건을 확인한다.

### 2. Blender 설정 후 모델링하기

1. 현장 가까이에 원점을 정하고 경도·위도, 수평 좌표계(CRS), 표고 기준을 메모한다. 경위도를 현장에 맞는 투영 좌표계로 바꾼 뒤 투영된 원점을 빼서 미터 좌표를 만든다. 위도·경도 각도를 Blender 좌표에 그대로 넣지 않는다.
2. **Scene Properties → Units → Metric**, 배율 **1.0**을 사용한다. Blender 기준은 **X 동쪽, Y 북쪽, Z 위**다. 동쪽 5 m, 북쪽 7 m에 있는 지면 점은 해당 기준면에서 **(5, 7, 0)**이다. 고도는 건물마다 따로 잡지 않고 같은 표고 기준을 쓴다.
3. `Terrain`, `Roads`, `Buildings`, `Details` 컬렉션과 내보내지 않을 `Checks` 컬렉션을 만든다. 실습에서는 원점 중심에 40 m 평면을 놓고 **(5, 7, 2)**에 **6 × 4 × 4 m** 직육면체를 둔다. 아래 면이 지면과 맞닿아야 한다. 이후 실제 지형과 대표 건물로 교체한다. 도로와 지형 접촉 높이를 맞추고, 각각 드러나는 차도·연석·보도는 다른 메시로 둔다. 같은 평면에 두 면을 포개지 않는다.
4. 편집용 `.blend`를 저장한다. 모델만 선택하고 **File → Export → glTF 2.0**, 형식은 **glTF Binary (.glb)**, **+Y Up**으로 내보낸다. 내보낼 대상을 선택했다면 **Selected Objects**를 켠다. 카메라·조명·검수 기준점은 빼 둔다. 일반적인 변환에서 **(동, 북, 높이)**는 Three.js에서 **(동, 높이, −북)**이 된다. 불러온 뒤 또 회전시키지 말고 기준점으로 축이 맞는지 확인한다. 첫 모델은 절차적 노드가 그대로 변환되리라 가정하지 말고 Principled BSDF와 PNG/JPEG를 쓴다.

### 3. 작은 웹 뷰어에서 열기

빈 상위 폴더에서 아래 명령을 실행한 뒤, 파일을 `public/site.glb`로 내보내거나 복사한다. 예제는 **비압축** GLB를 읽는다. 광역 모델용 gltfpack 명령을 이 파일에 쓰려면 뷰어에도 대응 디코더를 추가해야 한다.

```sh
mkdir one-block-twin
cd one-block-twin
npm init -y
npm install three@0.180.0
npm install --save-dev vite@7.2.2
npm pkg set type=module scripts.dev=vite "scripts.build=vite build" "scripts.preview=vite preview"
mkdir -p public
```

`index.html`을 만든다.

```html
<!doctype html>
<html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>One-block twin</title>
<style>body{margin:0}canvas{display:block}#status{position:fixed;top:1rem;left:1rem;background:white;padding:.5rem}</style>
<div id="scene"></div><output id="status" aria-live="polite">Loading…</output>
<script type="module" src="/main.js"></script>
</html>
```

`main.js`를 만든다.

```js
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new T.Scene();
scene.background = new T.Color(0xcbdceb);
const camera = new T.PerspectiveCamera(55, innerWidth / innerHeight, 0.1, 500);
camera.position.set(24, 18, 32);
const renderer = new T.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
document.querySelector('#scene').append(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1, 0);
controls.update();
scene.add(new T.HemisphereLight(0xffffff, 0x655846, 2));
const sun = new T.DirectionalLight(0xffedd8, 2);
sun.position.set(-15, 30, 10);
scene.add(sun);

const status = document.querySelector('#status');
new GLTFLoader().load(
  new URL('site.glb', new URL(import.meta.env.BASE_URL, location.origin)).href,
  ({ scene: site }) => {
    scene.add(site);
    const size = new T.Box3().setFromObject(site).getSize(new T.Vector3());
    status.textContent = size.toArray().map(n => n.toFixed(2)).join(' × ') + ' m';
  },
  undefined,
  error => {
    status.textContent = 'GLB load failed.';
    console.error(error);
  },
);
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
renderer.setAnimationLoop(() => renderer.render(scene, camera));
```

```sh
npm run dev -- --host 127.0.0.1
# In a second terminal after stopping or leaving dev running:
npm run build
npm run preview -- --host 127.0.0.1
```

터미널에 나온 주소를 연다. 평면과 직육면체의 경계 상자가 **40.00 × 4.00 × 40.00 m**로 표시되어야 한다. 이 값으로 높이가 Y축임을 보되, 동쪽·북쪽 방향은 기준점을 이용해 별도로 확인한다. 카메라를 낮춰 도로와 지면 접합부를 보고, 네트워크에서 `site.glb` 응답을 확인한 다음 휴대폰 크기로도 띄운다. 화면을 리사이즈하고 모델 주변을 돌며 빈틈, 뒤집힌 면, 겹침 깜빡임을 확인한다. 정적 호스팅을 쓰기 전에 로컬 빌드와 미리보기를 확인하고, 배포할 때는 `dist/`를 올린 뒤 배포 경로에서도 GLB가 열리는지 확인한다. 제한된 참고 이미지, API 키, 실제로 재지 않은 치수를 공개하지 않는다.

### 4. 첫 블록 검수 후에만 넓히기

같은 재질을 나눠 쓰고 동일한 오브젝트는 인스턴스로 재사용한다. 두 번째 블록을 추가할 때도 원점과 단위를 유지한다. 최적화 효과를 말하기 전에 GLB 용량, 삼각형 수, PC·모바일 프레임 시간을 기록한다. 시설 세부 작업의 전후 비교는 카메라 위치, 화각, 조명을 동일하게 맞춘다. 모델 옆에 전후 이미지와 출처별 신뢰도를 남기고, 결과는 측량·공식 교통 안내가 아닌 시각적 재구성으로 설명한다.

## 레퍼런스 예제의 실제 Chromium 검증

Blender 4.3.2에서 직접 만들고 Vite 7.2.2로 빌드했습니다. 실제 Chromium WebGL에서 GLB HTTP 200, 40.00 × 4.00 × 40.00 m 표시와 1080×720에서 390×700으로의 리사이즈를 확인했습니다. 브라우저 페이지 오류는 없었고, 실제 스마트폰의 FPS는 측정하지 않았습니다.

![레퍼런스 예제의 실제 Chromium 검증](../renders/build-guide-one-block.webp)
