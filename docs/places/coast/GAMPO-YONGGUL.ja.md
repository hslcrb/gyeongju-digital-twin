# 田村の龍窟：公開写真をもとにした外部岩盤

[原文](GAMPO-YONGGUL.ko.md) · [English](GAMPO-YONGGUL.en.md) · 日本語

甘浦・田村の龍窟を、単純な二つの半円から、それぞれ異なる岩盤の節理と侵食による開口部に作り替えた。四龍窟は幅約7.7 mの不規則な開口、急な斜めの節理、外側のくさび状岩盤、濡れた砂利が特徴。単龍窟はより低く幅約5.8 mの非対称な開口と、北の低い岩棚で区別した。**幅、高さ、曲がり方、入口の向きは写真の比率から推定したモデル寸法**で、実測値ではない。開口と外から見える短い範囲のみをメッシュ化し、測量済みの洞内、周辺施設、散策路、入場・安全情報は含めていない。

## 観察と近似

- [慶州市文化観光の日の出案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4862)は田村港近くの四龍窟・単龍窟を区別し、単龍窟が北にあると紹介する。公開の日の出写真にある非対称な開口、岩盤の輪郭、海水は見た目の参考のみ。
- [慶州市文化観光の四龍窟全景](https://gyeongju.go.kr/tour/page.do?mnu_uid=4689)に掲載された[2024年の公開外観写真](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2024/240627-10.jpg)から、灰褐色の節理、斜めの傷、急傾斜、岩下の影を参考にした。[慶州市SNSの公開写真](https://www.welfarehello.com/community/hometownNews/8f292dba-61ea-48ff-8f63-6d6c7d994dcc)の入口近景は非対称な外形と露出した岩礁の補助資料。写真をモデルに投影したり再配布したりしない。参照資料を実際のアクセス案内として表示することもない。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)：四龍窟 [13763695160](https://www.openstreetmap.org/node/13763695160) (35.7920788, 129.4976747)、単龍窟 [13763695163](https://www.openstreetmap.org/node/13763695163) (35.7921328, 129.4978475)。同一ワールド投影で二つのピンは約16.7 m離れる。[OSM公開海岸線576373406](https://www.openstreetmap.org/way/576373406)は広域背景の基準であり、大縮尺撮影や洞窟の立面実測資料ではない。
- モデルにあるのは水の色と濡れた岩の効果だけで、実際の潮汐、水深、波高、通行可能な時間や経路は示さない。既存の田村松林・羅井海辺のマスクや材質には手を加えていない。

## 配置と海岸の接合

- 配置済みの `gampo-yonggul-exterior-city.blend` と圧縮版 `gampo-yonggul-exterior-city.glb` は1ワールド単位=1 km、xが東、yが高さ、−zが北。メートル単位で最初から編集する原本は `gampo-yonggul-exterior.blend`。その照明、沖の海、周辺コレクションはウェブ版に含めない。
- 既存の `gampo-nature-coast.glb` と併用する。新しい詳細レイヤーの描画準備が整い、下地があるときだけ、旧小型シェル `RockGrotto_Saryong` と `RockGrotto_Danyong` を隠す。既存自然海岸の `Terrain_GampoNature_암벽` にだけ局所範囲 `[25.8447476630, 4.4035227984, 25.9527476630, 4.4825227984]` を適用する。元の高さ場は入口を滑らかな斜面で覆っていたため、その窓の部分だけを切り分けて接合した。既存の道路・浜・海・松台末の岩は隠したり置き換えたりしない。
- 挿入窓は約108×79 m。実際に配布された基礎バイナリから外縁の三角形と交点を読み、接合部の高さを合わせた。内部岩盤は再構成した景観なので新しい高さを使う。局所の水材質は既存の海が覆っていなかった切り抜き箇所の見た目を補う水面で、周辺の既存水レイヤーは残す。
- 視点は `gampo-yonggul-exterior-placement.json` を参照。`동해_수평면_전촌용굴_입구경관` は既存の東海レンダラーの命名規則に従う任意の面である。
- 再現：`node extract-baseline-terrain.ts assets/gampo-nature-coast.glb packed-rim.json` の後、`blender -b --python-exit-code 1 --python build-yonggul.py -- models/gampo-nature-coast.blend out packed-rim.json`。`gltfpack -i out/gampo-yonggul-exterior-city-raw.glb -o out/gampo-yonggul-exterior-city.glb -cc -kn -ke -noq` で座標を維持する。JSスクリプトはプロジェクトの既存Threeを参照する。Blenderでの確認に加え、新旧を同じGLTFLoader/Meshoptで読み込んで接合を検査する。

検証対象は実測誤差ではなく**二つのデジタルメッシュの継ぎ目の誤差**。配布GLBをそれぞれThree.jsで開くと、陸側境界63本の対応レイすべてで高さがつながり、最大差は約0.41 mmだった。Blenderで共通境界点258個を再確認し、両入口の中心を通るレイが抜け、上方のレイが岩に当たることを調べた。配布アセットは背景や外部写真を含まない10メッシュで構成する。

[編集原本の田村龍窟シーン](../../../models/gyeongju-night-facilities-04.blend)

![四龍窟の外部開口と重なる岩盤のCycles](../../renders/gampo-yonggul-saryong.jpg)
![単龍窟の異なる岩の曲面と海側開口のCycles](../../renders/gampo-yonggul-danyong.jpg)
![全体：両入口と既存海岸の連続部分のCycles](../../renders/gampo-yonggul-coast-context.jpg)
