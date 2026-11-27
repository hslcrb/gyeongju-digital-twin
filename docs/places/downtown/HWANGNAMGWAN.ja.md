# 皇南館の布石路側外観 · 2026-11-26

[原文](HWANGNAMGWAN.ko.md) · [English](HWANGNAMGWAN.en.md) · 日本語

市街地図の輪郭を拡大しても、素材や道路側の立面は見えなかった。今回は布石路1038の皇南館を、道路から見える正面を写真で確認して別のBlenderシーンにした。左の平屋ロビー、中央の門、右の二階建て木造正面は一つの塊にまとめていない。

| 原資料 | 確認して反映した点 |
|---|---|
| [慶州市の皇理団キル紹介](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4722) · [慶州市の皇南館項目](https://gyeongju.go.kr/tour/page.do?cmd=2&con_uid=478&listType=list&mnu_uid=4133&pageNo=21) | 皇理団キルの布石路区間と観光施設の住所。 |
| [2026年10月4日の現地写真](https://perfume700.tistory.com/6679) | 正面の左右の順と高さの対比、ロビーの暗いガラス窓列、二階の木製手すり、駐車前庭と道路線。門内側の写真から左右の板戸、金物、石敷き、中庭の眺め、低い花壇も反映した。 |
| [HotelsCombined提供の正門写真](https://brunch.co.kr/@hotelscombined/61) | 濃緑の縁を持つ「皇南館」の扁額、露出した木の垂木の明るい先端、門周辺の木組みと灯具の位置を照合。文字は書体で組み直した。 |
| [OpenStreetMap 道路 way 638246395](https://www.openstreetmap.org/way/638246395)、[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | 門前のアプローチ軸を既存の広域座標に合わせた。道路線の端は門の敷居を測量した点ではない。 |

## 実装と試行錯誤

- 地図ポリゴンを単に押し上げたのではない。緩やかな側線と反り上がった角を持つ屋根面に連続した瓦の谷を作り、軒瓦・棟・垂木を分離した。平屋ロビーのガラスと二階棟の障子紙は別材質。階段室や営業空間の内部は作っていない。
- 門は通り抜ける空間が開いている。壁側に開いた板戸、鉄鋲、枠、扁額、照明を別形状にした。初回レンダーではロビーと門の屋根が重なり、扁額の字も小さすぎた。接点の張り出しを縮め、文字サイズと板戸位置を調整した。門の奥は写真に見える舗装、低い花壇、遠い立面だけを近似した。
- 隣店、室内、車、通り全体は対象外。寸法、柱間、扁額書体、彩色、中庭の遠近は写真比率による推定。原写真はテクスチャにもリポジトリにも複製していない。外観の一部からの3D再構成であり、測量や実写スキャンではない。
- Blenderはメートル座標で編集する。ウェブGLBは既存座標系の東−126.0 m、北＋200.7 m付近で回転・配置し、既存地形の補間標高の2倍を適用する。近距離選択で正面を開き、広域の初期表示は維持する。合わない広域輪郭を外観に重ねないため、この選択時だけ別に拡大する。

## 再ビルド

BlenderとNoto Serif CJK Boldが必要。フォントファイルは同梱せず、変換済み文字メッシュだけをBlenderに保存した。内蔵デノイザーなしでCPU Cyclesレンダーを行った。

```sh
blender -b -t 10 --factory-startup --python-exit-code 1 --python scripts/hwangnamgwan.py -- out-hwangnam --render
npx --no-install gltfpack -i out-hwangnam/hwangnamgwan-raw.glb -o assets/hwangnamgwan.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
node tests/browser-smoke.ts
```

![低いロビー、中央の門、二階の楼閣を並べた布石路正面のBlenderレンダー](../../renders/hwangnamgwan-street.jpg)

![扁額、軒、金物付き板戸、内側の石敷き通路のBlenderレンダー](../../renders/hwangnamgwan-gate.jpg)

## 検証結果

- 最終ウェブアセット：1,193,680バイト、67メッシュ、115,032三角形。既存の広域モデルと先行取得せず、場所を初めて選んだときに要求する。
- Nodeテストは18/18通過。実際のThree.js GLBデコーダーで範囲を確認した。地上1.65 m、正門前5 mからのレイキャストで、正面は通り抜けられ、横は扉・壁に当たることを確認した。
- TypeScriptとViteの本番ビルドが通過。Chromiumの1280×850と390×844で、広域→写真ベースの正面→広域への復帰、重複要求防止を確認した。広域GLBは既存の再生成用試験アセットを使用。本番ドメインやAccess設定は変更していない。Viteの既存500kBバンドル警告は残る。
