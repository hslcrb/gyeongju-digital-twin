# 慶州・皇南パン本店の外観

[原文](HWANGNAM-BREAD-MAIN-EXTERIOR.ko.md) · [English](HWANGNAM-BREAD-MAIN-EXTERIOR.en.md) · 日本語

慶州の**皇南パン本店、太宗路783（皇吾洞）**の南向き外観だけを制作した。店名の由来である皇南洞と現在の本店住所を区別する。ファンナム・チョンドゥギ、もち麦パン、10ウォンパンとは別の場所である。太宗路から見える明るい石板、非対称の屋根、右のガラス面と看板を合わせた。

## 資料とモデルの範囲

- [皇南パン公式店舗案内](https://hwangnam.com/shopinfo/store.html)で本店住所と店名を確認し、[2023年公開の本店正面写真](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE003111813)と[2025年の慶北毎日写真](https://www.kbmaeil.com/article/20251103500187)を照合した。写真から読める`황남빵`、`경주시 지정 전통음식`、`천년약속 경주의 맛`、`千年約束 慶州神味`をメッシュにした。Noto Sans CJKの輪郭による近似書体で、公式ロゴファイルや写真は再利用していない。
- [OSMの皇南パン地点](https://www.openstreetmap.org/node/4297810997)、[西側外形](https://www.openstreetmap.org/way/1414185327)、[正面東側の外形](https://www.openstreetmap.org/way/1414185329)、[背面の外形](https://www.openstreetmap.org/way/1414185328)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)を照合した。OSM点は店舗の代表位置だが、モデルの注目点はそのまま使わず、写真に見える南正面の中央へ移した。[OpenStreetMapの貢献者](https://www.openstreetmap.org/copyright)。
- 地上から見える低い枠と金色の縦ルーバー、白い石材の目地、右の反射ガラスと横フレーム、前へ出たオレンジ文字は個別のメッシュである。ガラスは不透明で、色と反射だけで表現する。店内、陳列・生産・販売情報、駐車枠・横断歩道・車両・隣の店は新規制作していない。
- 壁幅約29.2mと最高高約9.19mは、公開航空画像と写真の比率から定めたモデル値で、実測ではない。正面から見えない背面寄りの両側はOSM外形に従う無装飾の閉じた外皮。既存の背面本館は保存する。

## シーン統合と保全

- WGS84正面アンカーは`129.2137068267619, 35.840765687692894`。プロジェクト原点から東`244.02m`、北`974.70m`。Three.jsはkm単位、北は`-Z`。
- 実都市DSMアンカーは`Y=83.880859375m`、地点標高は`41.9404296875`（既存設定の表示高さ2倍）。基壇の接地差は実DSMの各レイで求める。推奨の既定正面方向`[.025,.18,.9997]`、地点`hwangnam-bread-main`、GLB内の注目点`hwangnam-bread-main-focus`。
- `city-detail.glb`で前面のOSM建物`1414185327`、`1414185329`だけから、それぞれ**壁8面＋屋根2面**を再導出する。同じ資料の外形頂点、元の正確な標高、マテリアル種別、面数、既存所有者との重複なしをすべて満たすときのみ置換する。ファイル変更時は再計算し、不明または一部しか確認できなければ既存外皮を残し、新外観を表示しない。登録済みの背面建物`1414185328`は導出結果で独立した隣接建物と確認し、未変更とした。
- 皇理団通りの店舗・地形・木、太宗路レイヤーは触らない。既存の皇理団通り立面GLBのグループ全体の境界箱はこの付近を含むが、個別立面メッシュと新モデルの実範囲は重ならなかった。広い空間切り取り、道路マスク、地面／飛行コライダーの置換はない。既存都市地表と建物セルの連続性を保つ。

## 検証と再現

Three.jsでMeshoptのデコード、二つの前面外皮、実際の文字メッシュ、ハングル・漢字の縦読み順、不透明ガラス、接地を検査した。実パック済み都市モデルへ基壇6点でレイを当て、地面誤差2.5cm未満を確認し、正面下の横線5本で道路メッシュとの重複がないことを検査した。動的マスクは元ファイルと独立に再パックした版で検証し、所有済み面や不正GLBの場合に元状態を維持することも試験した。2画像はBlender原本を実都市DSMの標本上に置いたCyclesレンダー。周囲の無彩色地表はプレビュー用で、実行時には入らない。

![太宗路側の正面Cycles](../../renders/hwangnam-bread-public-front.jpg)

![右から見た正面外皮のCycles](../../renders/hwangnam-bread-public-oblique.jpg)

```sh
python scripts/derive-hwangnam-bread-proxy-source.py data/city-detail.json.gz data/gyeongju-scene.json.gz data/hwangnam-bread-proxy-source.json
blender -b -t 3 --python-exit-code 1 --python scripts/build-hwangnam-bread-main-exterior.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/hwangnam-bread-main-exterior.glb -o assets/hwangnam-bread-main-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/native/hwangnam-bread-main-exterior-metrics.json data/
HWANGNAM_BREAD_PROJECT_CITY=assets/city-detail.glb node --test tests/hwangnam-bread-main-exterior.test.mjs
blender -b out/native/hwangnam-bread-main-exterior.blend -t 5 --python-exit-code 1 --python scripts/render-hwangnam-bread-main-exterior.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/hwangnam-bread-main-exterior-metrics.json --out docs/renders
```

[第18回Blender編集用原本](../../../models/gyeongju-night-facilities-18.blend)。実アプリは太宗路正面と東西の外皮を選択する。チェックアウトした都市データの前面2棟の20面だけが、所有権検証をすべて通過した場合に元の外皮と入れ替わる。

![現在の太宗路正面と既存の周辺道路を示す実Chromium画面](../../renders/hwangnam-bread-browser.jpg)
