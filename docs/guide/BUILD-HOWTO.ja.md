# 慶州デジタルツインの制作工程と1街区の実習

[한국어](BUILD-HOWTO.ko.md) · [English](BUILD-HOWTO.en.md) · [日本語](BUILD-HOWTO.ja.md)

## A. 慶州デジタルツインをどう制作したか

**元データ → 座標をそろえたBlenderメッシュ → GLB → 一つのThree.jsシーン**の順です。広域の背景は行政境界、Copernicusの標高、取得時点を記録したOpenStreetMap（OSM）の抽出データを組み合わせています。OSMは道路・鉄道の線形と一部建物の外形に使えますが、建物ごとの正確な高さ、屋根、窓、車線幅までは確認できません。代表施設の外観は公開写真や公式配置図と照合します。未確認の内装・正面・装飾を、検証済みのようには扱いません。CopernicusのDSMでは、樹冠や建物が地表面の高さに含まれることがあります。広域の250 m間隔の再サンプリングと標高の視覚的な2倍強調も、地面の実測を意味しません。精細なレイヤーには個別の入力と検証根拠があります。

- **準備：** `scripts/prepare.py`は東経129.211°、北緯35.832°を原点として、経緯度差をおおよその東・北方向のメートル座標に変換します。合成用のスナップショットは`data/gyeongju-scene.json.gz`です。取得時点、出典表示、抽出の入力は[出典と再生成](../data/SOURCES.ko.md)を参照してください。
- **モデリング：** `scripts/model.py`はスナップショットから広域のBlenderとGLBを作成します。詳細施設には専用の生成コードとBlender原本があります。詳細メッシュに置き換える前に地形に合わせ、道路や周辺建物との干渉を検査します。広域ベースの再生成と、市街地のレイヤーを名前付きコレクションに組み立てる作業は別です。後者は[連続シーン](../engineering/CONTINUOUS-WORLD.ko.md)を参照してください。
- **ウェブ：** `vite.config.ts`では一部のレイヤーについてファイルの有無とメッシュ検証の結果を確認します。例えば、詳細施設が残すべき道路を塞がないかをチェックします。`src/main.ts`は`GLTFLoader`と`MeshoptDecoder`でGLBを読み込み、詳細モデルも広域背景と同じ座標系に配置します。見学場所を変えると主にカメラが移動します。出力は静的ファイルで、アクセスのたびにブラウザーが全国のOSMデータを取得するわけではありません。
- **検証：** 同じカメラ角度で資料と以前のレンダーを比較し、位置のずれ、重複面、道路の干渉、地形の継ぎ目を確認します。HTTPステータスだけでなく、実際にメッシュが見えることも確認します。

アクセス権があり、必要なアセットがそろったチェックアウトでNode **22.18.0以降**を使います。以下は実際のパッケージスクリプトに対応しています。`build`はViteの実行前に型を検査します。

```sh
npm ci
npm test
npm run build
npm run dev
```

**広域ベースを別の作業フォルダーに再生成**するには、Blender 4.3.2と内蔵PythonのABIに合うShapely 2.1.2を用意します。Blenderの既定環境で読み込めない場合、対応するパッケージのディレクトリーを`BLENDER_VENDOR`に指定します。以下は追跡中のファイルを上書きしません。`--render`と元データの再取得は[出典と再生成](../data/SOURCES.ko.md)を参照してください。

```sh
mkdir -p out/howto
blender -b --factory-startup --python-exit-code 1 \
  --python scripts/model.py -- data/gyeongju-scene.json.gz out/howto
npx --no-install gltfpack -i out/howto/gyeongju.glb \
  -o out/howto/gyeongju-packed.glb -cc -vpf -vn 12 -kn -km
```

この再生成手順はリポジトリのソースと既存文書に基づくもので、広域の全工程を今回実行したわけではありません。以下の実習は、Blender 4.3.2の書き出し、Viteのビルド、ローカルHTTPでのファイル配信を別途確認しました。NodeのThree.jsでGLBを読み込み、想定どおりの寸法が得られることも確認しました。端末ごとの描画性能は測っていません。

## B. はじめて作る1街区のデジタルツイン

### 1. 確認できる規模で始める

一般に公開されている100〜300 mの道路区間を選び、目印となる建物1棟と交差点1か所を対象にします。道路の角2か所と建物の入口を地図に記し、3つの照合点とします。最初はテクスチャ集めより、道路の縁と周辺建物のおおまかな形を合わせます。資料ごとにURL、取得・観察日、ライセンス、出典表示、再配布条件、精度、確認できる事実を表に残します。

- [OpenStreetMapの抽出データ](https://download.geofabrik.de/)は、地図に記録された道路中心線と外形の取得に使えます。使用する場合はビューアーに[OpenStreetMapの出典](https://www.openstreetmap.org/copyright)を表示します。派生データベースを配布する場合、オリジナルのメッシュやコードのライセンスとは別にODbLの条件を確認します。
- 目的に合う利用条件の標高資料を選び、地面を表すDTMか、樹冠や建物を含みうるDSMか、サンプル間隔がどれくらいかを記録します。粗い標高データで縁石の高さは決められません。平坦な場所での初回実習は仮の平面から始めても構いませんが、その旨を明記します。
- 公開写真でも、自由にテクスチャとして使えるとは限りません。自分で撮った画像や用途に合うライセンスの画像だけを素材にし、その他は形状の参考にとどめ、マテリアルは自作します。公式地図、フォント、画像、看板素材はそれぞれの再配布条件を確認してください。

### 2. Blenderを設定してからモデリングする

1. 現場近くに原点を決め、その経緯度、水平座標参照系（CRS）、高さの基準を記録します。経緯度を対象地に合う投影座標系に変換してから、その投影座標上の原点を引きます。単位はメートルとし、経緯度の角度をそのままBlenderに入力しません。
2. **Scene Properties → Units → Metric**で、スケールを**1.0**にします。Blenderでは**Xが東、Yが北、Zが上**です。原点から東5 m、北7 mの基準面上の点は**(5, 7, 0)**です。建物ごとに高さを別々に決めず、共通の高さ基準を使います。
3. `Terrain`、`Roads`、`Buildings`、`Details`と、書き出し対象外の`Checks`を作成します。実習では原点を中心に40 mの平面を作り、**(5, 7, 2)**に**6 × 4 × 4 m**の直方体を配置します。直方体の底面を地面に接触させてから、本物の地形と建物に置き換えます。道路と地形の接続高さを合わせ、車道・縁石・歩道が別々に見える部分は別メッシュにします。同一平面に二つの面を重ねないでください。
4. 編集用の`.blend`を保存します。**File → Export → glTF 2.0**で、形式を**glTF Binary (.glb)**、軸を**+Y Up**にします。書き出す対象だけを選んでいる場合は**Selected Objects**を有効にします。カメラ、照明、照合用オブジェクトは書き出しません。通常の変換では**(東、北、上)**がThree.jsで**(東、上、−北)**になります。読み込み時に再び回転させず、照合点で確認してください。プロシージャルノードがそのまま書き出せるとは限らないため、最初はPrincipled BSDFとPNG/JPEGを使います。

### 3. 小さなウェブビューアーで開く

空の親フォルダーで以下を実行し、モデルを`public/site.glb`として書き出すかコピーします。実習は**非圧縮**のGLBを使います。広域モデル用のgltfpackコマンドを使う場合は、ビューアーにも対応するデコーダーを追加してください。

```sh
mkdir one-block-twin
cd one-block-twin
npm init -y
npm install three@0.180.0
npm install --save-dev vite@7.2.2
npm pkg set type=module scripts.dev=vite "scripts.build=vite build" "scripts.preview=vite preview"
mkdir -p public
```

`index.html`を作成します。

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

`main.js`を作成します。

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

ターミナルに表示されたアドレスを開きます。平面と直方体の境界ボックスが**40.00 × 4.00 × 40.00 m**と表示されれば、高さがThree.jsのY軸に載っています。東と北の向きは別々に照合します。カメラを低くして道路と地形の接続を見て、`site.glb`のネットワーク応答とスマートフォン相当の画面サイズも確認します。ウィンドウサイズを変え、モデルの周囲を回って、隙間、裏返った面、重なった面のちらつきを探します。静的ホスティングに載せる前にローカルでビルドとプレビューを行い、`dist/`を公開したら配信先のパスでもGLBを開けるか確認します。利用制限のある資料画像、APIキー、実測していない正確な寸法は公開しません。

### 4. 最初の街区を検証してから広げる

少数のマテリアルを共有し、同じオブジェクトはインスタンスとして再利用します。2街区目を追加するときも同じ原点と単位を使います。最適化の効果を述べる前に、GLB容量、三角形数、PCとモバイルでのフレーム時間を記録します。施設の詳細化を比較するときは、カメラ位置、画角、照明をそろえます。モデルのそばに前後の画像と資料の確かさを残し、結果は測量図や交通案内ではなく視覚的な再構成として説明します。

## Chromiumで実際に動かした結果

Blender 4.3.2で出力し、Vite 7.2.2でビルドしました。ChromiumのWebGLでGLBのHTTP 200、40.00 × 4.00 × 40.00 mの表示、1080×720から390×700への切り替えを確認しました。ページエラーは0件で、実機スマートフォンのFPSは測定していません。

![Chromiumで実際に動かした結果](../renders/build-guide-one-block.webp)
