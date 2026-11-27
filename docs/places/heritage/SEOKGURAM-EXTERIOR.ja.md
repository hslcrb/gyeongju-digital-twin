# 慶州・石窟庵：現代の木造保護堂の公開外観

[原文](SEOKGURAM-EXTERIOR.ko.md) · [English](SEOKGURAM-EXTERIOR.en.md) · 日本語

吐含山で見える**木造保護堂の外部**を制作しました。石窟庵内部の模型ではありません。曲線の瓦屋根と瓦の端部、赤い柱、翡翠色の丹青と組物、明るい壁、青緑色の格子窓を編集できる個別メッシュにしました。正面と側面は不透明で、扉の動作、実際の視線や通路は再現しません。

## 公開資料と表現範囲

- [国家遺産庁ポータル](https://www.heritage.go.kr/heri/html/HtmlPage.do?pageNo=1_2_2_0&pg=%2Funesco%2FHeritage%2FHeritage_01.jsp)と[石窟庵公式ページ](https://www.seokguram.org/)で対象遺産を確認しました。[東国大学の仏教文化財研究](https://buddhaland.dongguk.edu/article?dataId=KBA0008714)に従い、外側の木造覆いと新羅時代の石窟本体を区別しました。
- [rinuxの公開全景](https://commons.wikimedia.org/wiki/File:Rinux1.jpg)と[Julien Ambrosianoの公開外観遠景](https://commons.wikimedia.org/wiki/File:Korea-Gyeongju-Seokguram_grotto-Outside_view-01.jpg)から屋根の曲線、色、格子を参照しました。写真を材質に入れず、寺院記録や実測から瓦の枚数や丹青文様の比率を考証したとはしていません。
- [OpenStreetMap外周 way 372401044](https://www.openstreetmap.org/way/372401044)の公開外部建物のみ使用しました（編集日2023-11-19）。[© OSM contributors、ODbL 1.0](https://www.openstreetmap.org/copyright)。地図から計算した外周は約11.30 × 7.64 mで実測ではありません。原点は慶州の既存投影とCopernicus DSM、既存の表示高2倍に従います。地形格子に約3.13シーンメートルの高低差があるため、石造基部は建物外周内でだけ地形に合わせた近似です。実際の月台の高さではありません。
- 公開訪問写真には外階段が写りますが、踏み段や月台の外周を確認できる資料は得られませんでした。**外階段、別の月台と接近動線、山側の石窟形状、通路、本尊仏などの仏像、保護施設や機器**は含めていません。広域地形を切らず既存地面を使用します。

## 成果物と検証

- [編集用Blender](../../../models/gyeongju-night-facilities-03.blend) · [外観Cycles静止画](../../renders/seokguram-exterior.jpg) · [瓦・丹青のCycles近景](../../renders/seokguram-exterior-detail.jpg) · [実ウェブGLBのChromiumキャプチャ](../../renders/seokguram-exterior-browser.jpg)。キャプチャは単体アセットの検査で、本番配備やディープリンクの完了を示すものではありません。
- `assets/seokguram-exterior.glb`：生データ2,390,168 B、Meshoptで1,047,880 B。座標量子化・三角形簡略化なし。Cyclesの微細な凹凸はBlender原本だけにあり、写真テクスチャはありません。
- 統合時は既存地点ID `seokguram` を維持し、アセットがある場合のみ `src/seokguram-exterior-place.json` を追加地点に入れます。`seokguram-exterior.glb`、正面用 `frameDirection: [0.88,.26,.46]`、`frameAsset: false`、地点の `eyeOffsetMetres` を併用します。GLB座標はワールドに適合済みで、位置移動、地形の切り抜き、飛行衝突レイヤーの追加は不要です。

```sh
python scripts/extract-seokguram-exterior.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/seokguram-exterior.blender.py -- /tmp/seokguram --render
node_modules/.bin/gltfpack -i /tmp/seokguram/seokguram-exterior.glb -o assets/seokguram-exterior.glb -cc -noq -kn -km
node --test tests/seokguram-exterior.test.mts
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/seokguram node tests/browser-seokguram-exterior.ts
```
