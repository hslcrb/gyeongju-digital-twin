# 慶州ワールドとドラケン × ムグンファ号

[原文](GYEONGJU-WORLD.ko.md) · [English](GYEONGJU-WORLD.en.md) · 日本語

[慶州デジタルツイン](https://twin.gyeongju.rhee.life/)の**慶州ワールド**では普門一帯と共通の座標で公園の全景を、**慶州ワールド正門**では入口の外観を表示します。**ドラケン・ムグンファ号**は架空の乗車体験です。慶州ワールドや KORAIL の公式サービスを模倣したものではなく、実車両がコースターを走行できるという意味でもありません。

## 資料と制作範囲

- 券売所と入口の位置は[OSM の公園境界](https://www.openstreetmap.org/way/132713406)内の公開施設位置に合わせました。東側は[Christophe95 の現地写真](https://commons.wikimedia.org/wiki/File:Entrance_of_Gyeongju_World_and_Draken.jpg)、反対側は[正門写真](https://commons.wikimedia.org/wiki/File:Gyeongju_World_entrance.jpg)を参照しました。写真はテクスチャにせず、入口のボリューム、柱、屋根、開口部を3Dメッシュで制作しました。写真と地図の時期が異なるため、新しい施設変更、看板交換、外部・内部の実測寸法は確定できません。
- [慶州ワールド公式ガイド](https://www.gjw.co.kr/images/contents/guidemap.pdf)は施設の種類と相対配置を示しますが、絵をメートル単位の高さや地上座標には読み替えません。建物平面と歩道は出典のある地図に基づき、未登録の外観は推定と区別しました。
- [ドラケン公式紹介](https://www.gjw.co.kr/Contents/eng_contents.php?cmsNo=ENGN100%2Fview%2F14)の高さ63 m、垂直落下2回と[観覧車からの軌道写真](https://commons.wikimedia.org/wiki/File:Draken_(Gyeongju_World).jpg)を照合しました。地図上の20線分をつないだ XY を使い、Z と傾きは視覚再現用に別途制作しました。タグが一般鉄道に見えるだけで任意の代替経路は描きません。未測量の高さ、バンク、構造荷重、締結部寸法を正確な設計値として扱いません。
- 車両は [KORAIL ツイン `5d17fcc`](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/tree/5d17fcc750de13e9c26a41fc16bc542ae1992541) の元の `.blend` を使用しました。機関車と客車は個別に動く GLB として書き出し、配置時の縮尺を調整しました。KORAIL の SVG からグラデーションを外して濃紺1色（#102849）とし、側面のロゴ4つを実際の面に変換しました。[鉄道原稿、SVG、モデル変換の記録](DRAKEN-KORAIL.ko.md)。

## 発車から同じホームに戻るまで

[エバーランドの T エクスプレス事例](https://github.com/hslcrb/everland-resort-digital-twin/blob/main/docs/MUGUNGHWA-T-EXPRESS.ko.md)から、発車待ち、乗車・空車の出発、前後台車に基づく補間、閉ループ停止を取り入れ、慶州ワールド専用の座標と別途統合しました。木製コースターのアセットやエバーランドに加えた仮想回送線は使っていません。

```mermaid
flowchart LR
  P["경주월드 · 같은 도시 장면"] --> D["드라켄 승강장 선택"]
  D --> L["원본 열차 GLB를 같은 출처에서 1회 로드"]
  L --> W["정차"]
  W --> C["탑승 또는 빈 열차 출발 · 4초"]
  C --> R["폐곡선 1바퀴"]
  R --> A["같은 승강장 복귀"]
  A --> W
  R -.-> V["운전석 · 3인칭 · 지도 시점 전환"]
  classDef park fill:#16485c,color:#fff,stroke:#71c5dd
  classDef motion fill:#633822,color:#fff,stroke:#ffaa6a
  class P,D,L park
  class W,C,R,A,V motion
```

図は同じ市街からドラケンのホームを選び、同じオリジンから車両 GLB を1回読み込む流れです。停止から4秒後に乗車または空車で発車し、1周後に同じホームへ戻ります。運転席・三人称・地図の視点を切り替えられます。

軌道とウェブのアニメーションは Blender が書き出した同一の点列とレール断面の上方向を使います。前後の台車を異なる距離でサンプルし、両点の方向と断面から車体を回転します。重複する終点は保存せず距離を折り返すため、ブラウザーのフレーム落ちでも停止位置は変わりません。縮小した車両は架空の演出で、軸重、実車輪幅とコースター軌間の互換性、全干渉の工学検証は含みません。

公園 GLB は都市の初期描画後に順次読み込みます。車両 GLB と経路 JSON は初めてホームに入った時だけ取得し、市街だけを見るとダウンロードしません。経路を起動 JS に含めると初期 gzip 容量が増えたため、同じ JSON を別ファイルに出すよう変更しました。途中で地図に戻っても運転を継続します。停止後は連続描画をやめ、従来どおり入力時だけ描画します。既存の非公開 Access 設定は変更していません。

## 単一 Blender ファイルとウェブ配布

統合原稿では公園、周辺道路、建物を同じ位置で編集できます。公園境界に床を重ねず、既存 DSM を使います。**City · Draken × Mugunghwaho** コレクションに機関車・客車を別々に収めています。Blender タイムラインの Docked、Departure、Same station はブラウザーと同じ所要時間・加減速モデルによるキーフレームです。

GitHub の `models/world-source` には上限に合わせ同じファイルをバイト順に分割して収録しています。次の復元は各断片のサイズと SHA-256、全体の SHA-256 を確認して単一ファイルを開きます。

```sh
python scripts/reassemble-world-blend.py out/gyeongju-world.blend
blender out/gyeongju-world.blend
npm test
npm run build
```

## 今回確認した範囲と数値

| 項目 | 結果 |
| --- | --- |
| 公開地図から抽出した公園データ | 線・面165点、公開地点11点 |
| Blender の公園外形 | 建物24棟と正門付近1棟の輪郭、施設平面43、水面2、内部道68、ガイドの位置だけを使ったスケッチ3 |
| ドラケンの軌道 | 公開地図線20、元の平面約798.1 m。視覚上の高さ・バンク付き Blender 経路874点、約954.3 m |
| 転送ファイル | 公園 GLB 1,087,792 B、車両 GLB 668,880 B、経路 JSON 56,390 B |
| 統合原稿 | 47,775,293 B、1,334オブジェクト、最上位21コレクション。21断片を復元し Blender 4.3.2 で再読込。 |
| 発着検査 | Blender フレーム1で停止、270で走行、最終1075で両車両が同じ位置（差0.1 mm未満）。 |
| 初期 JS | 経路内蔵197.38 kB gzip → 乗車時読み込み174.79 kB gzip。圧縮サイズであり LCP 実測ではありません。 |

公式ガイド26項目の地図対応、2018・2024年写真で確認した範囲、輪郭未確認の施設は[出典と施設別対照表](../../data/GYEONGJU-WORLD-SOURCES.ko.md)を参照してください。入口を塞いだ OSM 建物外周は地図上の輪郭だけを残し、写真の券売窓口と動線を別の正門モデルで表現しました。青緑の広場、非対称の青緑ドームと角塔、灰色柱の上の赤い星、扉、庇を分け、写真とレンダーを比較し直しました。軌道写真と色が違ったため、オレンジのレールと茶色の支柱を別に調整しました。縦断面と不足する現況情報は概算です。

![Blender の正門。平らな青緑広場、券売動線、右の丸いドーム](../../renders/gyeongju-world-gate.jpg)

![Blender のドラケン、オレンジのレールと茶色の支柱](../../renders/gyeongju-world-draken.jpg)

![Blender で元車両の両側に付けた濃紺の KORAIL ロゴメッシュ](../../renders/draken-korail-train.jpg)

### 実際に確認したウェブ画面

| ドラケン三人称 | 実運転席メッシュ内のカメラ | 390px タッチ |
| --- | --- | --- |
| ![同じレールの垂直区間を走る架空車両](../../renders/draken-ride-chase.jpg) | ![前窓から見えるオレンジ色のレール](../../renders/draken-ride-cab.jpg) | ![架空車両とタッチ操作](../../renders/draken-ride-mobile.jpg) |

Node 38テストと TypeScript/Vite 本番ビルドに合格しました。Chromium 1280px では同じ WebGL キャンバスで正門、ホームでの乗車、4秒待機、一人称・三人称・地図の切り替え、1周後の停止と再乗車を確認しました。390px タッチエミュレーションで空車運転と三人称・地図への復帰を検証しました。実機ではありません。両幅とも正門を見る前の乗車関連取得は0、ホーム到達後の車両 GLB と経路 JSON は各1回でした。大きな統合モデルを復元し、地下道路コレクションと実 KORAIL メッシュ4点を確認しました。

後続版のレール、石造ポータル、龍の彫刻を近くから見るには[ドラケン外観メッシュの精密化](DRAKEN-EXTERIOR.ko.md)を参照してください。表は最初の公園実装時の記録です。
