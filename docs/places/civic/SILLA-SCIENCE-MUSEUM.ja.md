# 慶州・新羅歴史科学館：公開されている石造正面

[原文](SILLA-SCIENCE-MUSEUM.ko.md) · [English](SILLA-SCIENCE-MUSEUM.en.md) · 日本語

慶州市ハドン工芸村ギル33にある新羅歴史科学館の公開写真から確認できる、**石造アーチ、左右の積石壁と青灰色の外壁区画、上部の四角い格子、公開の漢字扁額、手前の低い階段と2体の石像・石灯、弧状の石舗装の一部**だけを再現しました。仏国寺・石窟庵本体、同じ民俗工芸村の別棟、花郎教育院・花郎村とは別です。入口を見える分だけ浅くくぼませ、不透明な背面で閉じています。展示、背面、地下、非公開施設、新たな通行経路は制作していません。

![石造正面の Blender Cycles レンダー](../../renders/silla-science-museum-facade.jpg)

## 公開資料と限界

- 場所と建物の照合：[慶州文化観光・ユネスコと近隣博物館](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4729)、[韓国観光公社 VisitKorea](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=78381)。韓国観光公社の公開正面が写る[外観写真](https://img.trippose.com/thum/1048953/800/533)、[正面石造部分の詳細](https://travellingwheels.com/_images/asia/korea/gyeongju-12.jpg)、[外装材と広場の写真](https://media.triple.guide/triple-cms/c_limit%2Cf_auto%2Ch_1024%2Cw_1024/b2683549-28ba-469f-8d16-d2b425f6b331.jpeg)に見える範囲のみを照合しました。写真、フォントファイル、地図タイルはモデルに含めていません。
- [OSM の現位置ピン12265454207](https://www.openstreetmap.org/node/12265454207)、[別座標ピン368632971](https://www.openstreetmap.org/node/368632971)。位置の異なる2点はいずれも屋根の測量線ではありません。[Esri 公開航空画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)のズーム18で手前の石舗装と後ろの石造正面を照合し、およそ [35.80713341,129.31123585]、約 −36.83° としました。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。配置、幅、石材寸法、標高は複数の公開画像をもとにした視覚的近似で、測量値ではありません。
- 扁額「新羅歷史科學館」は公開写真に写る常設表記のみです。一時的な横断幕、広告、電話番号、入場案内を省き、写真で確認できない紋様、観覧者、運営状態は加えていません。石像・石灯は外形の再造形にとどめました。背面・屋内・地下は作らず、正面の後ろ最大約1.6 mの浅い支持部で終わります。公開博物館と世界遺産の石窟庵は別施設です。

## 接合と検証

- 1ワールド単位=1 km、x=東、y=高さ、−z=北。アンカーは [9.0464094905,.3797198006,2.7634736043]。実際のアプリで使う地域 Copernicus DSM にレイキャストして支持部を配置しました。既存の斜面側では石垣の高さが異なり、接点の高さは現地測量値ではありません。弧状の敷石を地形に少し重ね、外端を埋めました。地形の切り取りや道路の置換はありません。
- ワールド座標の編集用 Blender と最適化 GLB には公開外観とわずかな前面舗装だけを入れました。ローカルのレンダー原稿は既存地面、カメラ・照明を別に保存しています。Blender での再読込と実際の Three.js Meshopt ランタイムで、基壇・舗装の接地、開いて見えるアーチが後ろの閉塞を通過できないこと、仏国寺・石窟庵の既存モデルと重ならないことを確認します。
- 再現：`scripts/derive-silla-science-museum.py`（写真・航空画像・座標比較）、`scripts/sample-silla-science-museum.ts`（配布地面）、Blender の `scripts/build-silla-science-museum.py`、gltfpack -cc -kn -ke -vpf -vn 12、`scripts/verify-silla-science-museum.blender.py`、`tests/silla-science-museum.test.mjs`。

![造形と前面石像に近い斜め視点の Cycles レンダー](../../renders/silla-science-museum-stone.jpg)

[第14回 Blender バンドルの石造正面シーン](../../../models/gyeongju-night-facilities-14.blend)。ウェブでは公開正面と石造アーチの2視点を選べます。Blender のカメラ高は既存の地域表示規則に換算しました。

![既定ビューアーで選択した公開正面と既存地形、実 Chromium 1280 px](../../renders/silla-science-museum-browser.jpg)
