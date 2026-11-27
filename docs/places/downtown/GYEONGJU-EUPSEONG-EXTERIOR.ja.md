# 慶州邑城：向日門と東城壁の一部

[原文](GYEONGJU-EUPSEONG-EXTERIOR.ko.md) · [English](GYEONGJU-EUPSEONG-EXTERIOR.en.md) · 日本語

四つの旧城門をすべて復元した架空の邑城ではなく、現在の慶州都心に見える**2018年復元の東門・向日門**、門の左右の短い東城壁、外側に見える低い甕城の石垣が対象である。国家遺産庁と慶州市によると、旧東壁が約50m残り、2018年に向日門と東城壁324m区間の整備が完了した。本モデルは後者の全長を表現せず、新旧の石を一つずつ判別しない。OSMに別表示される発掘地や今後の整備予定地は含まない。

曲面の瓦屋根、赤い木柱、青緑と黄土色の丹青文様を個別の表面メッシュにした。市の公式写真の扁額は左から**門日向**と見える。現地写真は複製せず文字メッシュを制作した。灰褐色花崗岩のアーチと正面の黒レンガ胸壁は別々に編集できる。実際の開閉状態を断定しないよう、アーチ内側には装飾のない外観用の不透明な塞ぎを置く。歩行、開閉操作、屋内見学、城壁上への接続施設、城郭全体の歴史復元はない。

## 資料と範囲

- [慶州市文化観光の慶州邑城](https://www.gyeongju.go.kr/tour/page.do?chaNo=3269&cmd=2&mnu_uid=4798)、[市の公開正面写真付き英語行程案内](https://www.gyeongju.go.kr/tour/eng/page.do?mnu_uid=2763)、[国家遺産デジタルサービス](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333700960000&ctptUid=13898859674283300719)は、復元時期と外観・形状の根拠。[国家遺産振興院の公開資料](https://www.kh.or.kr/brd/board/715/L/menu/373?bbIdx=117583&brdType=R)で2018年整備完了を補助確認した。
- [OSM門楼1136622202](https://www.openstreetmap.org/way/1136622202)、[東城壁1136622197](https://www.openstreetmap.org/way/1136622197)、[外側石垣1136622199](https://www.openstreetmap.org/way/1136622199)、[1136622200](https://www.openstreetmap.org/way/1136622200)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)のz18航空画像で地上方向と広がりを照合した。© OpenStreetMap contributors。
- 塀の高さ、石の大きさ・色、書体、丹青の反復、瓦の曲率は写真から解釈した描画用の近似。接続部の幅と高さは実測していない。原写真・航空画像は再配布せずGLBテクスチャにも入れていない。OSMの[邑城発掘地1167540449](https://www.openstreetmap.org/way/1167540449)は別区域。

## 実都市地形と代理モデル

- WGS84中心35.847237、129.213617。プロジェクト原点から東235.9221m、北1694.2771m。都心DSMの表示高85.4351mを用いる。ビューアーの既存2倍高度方針によりPlace標高は42.7175m。実際の現地標高を公表する値ではない。
- 各城壁は都心詳細DSMの各点の高さを取り、土手の下へわずかに延ばして接地させた。既存の都心詳細地形は変えない。南側の曲がった実道路や東側道路を覆わないよう壁面を短くし、新しい道路や動線は設けなかった。元資料の代表頂点と側道中心線の最短は約10.3m（OSM 42436119）で、道路幅の実測値ではない。
- `city-detail.glb`には新アセットと重なる一般建物OSM 1136622202がある。配信用バイナリーの頂点・高さ・マテリアルと周辺のOSM所有候補を照合し、**壁16＋屋根6三角形**の所有を確認した。隣の建物・屋根頂点とも照合し、`[.2298,-1.7026,.2426,-1.6835]`に完全に入るのはこの22面のみで、部分交差はない。現GLBだけで検証した値なので、別SHAへ同じ面番号を適用しない。SHA、代理モデルの検証面数、隣接候補、マスクは`data/eupseong-proxy-triangles.json`を参照。
- 元都心資料から`scripts/derive-eupseong-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz <候補出力>`と`node scripts/derive-eupseong-proxy-triangles.mjs assets/city-detail.glb <候補出力> <検証出力>`で再導出する。周辺建物候補は一時保存のみ。建物代理モデルだけを隠し、道路・公園・地形GLBは元のまま。

## 制作と検証

地点キーは`gyeongju-eupseong`、注目点は`gyeongju-eupseong-focus`。配信ファイルは`assets/gyeongju-eupseong-exterior.glb`、編集原本は`out/native/gyeongju-eupseong-exterior.blend`。システムの[Noto Serif CJK Bold](https://github.com/notofonts/noto-cjk)から`pyftsubset ... --font-number=1 --text=門日向 --output-file=plaque.otf`で該当文字だけを抽出し、ビルダーの`--plaque-font`へ渡す。フォント本体は配布せず、変換後の文字メッシュだけを含む。

`node --test tests/gyeongju-eupseong-exterior.test.mjs`は実際のThree.js Meshopt読み込み、建物座標、門の外観用の塞ぎ、短い塀3区間の実都市DSM接地24点、代理バイナリーと頂点インデックスのチェックサム、および該当22面だけが消える条件を確認する。都心詳細GLBが別の場所にある場合は`EUPSEONG_PROJECT_CITY`で指定する。Cycles背景は市街地の地形高のみを採った検証用の演出で、実際の周辺建物や景観を描いたものではない。

| 向日門 | 東城壁と甕城の一部 |
|---|---|
| ![向日門の正面斜めレンダー](../../renders/gyeongju-eupseong-hyangilmun.jpg) | ![東城壁と向日門を斜め上から見たレンダー](../../renders/gyeongju-eupseong-east-wall.jpg) |

[第11回の編集可能なBlender原本](../../../models/night11-full/README.md)。現行の運用統合では広い矩形マスクを使わず、チェックアウトの実都心ファイルから向日門の所有面22面を再判定し、既存2地点の正確な面置換に加える。旧矩形の検証資料は、その範囲に他の建物がないことを示す独立の証拠としてのみ残す。都心GLBや向日門が不足するか基準ファイルの検証に失敗した場合は、元モデルを維持する。
