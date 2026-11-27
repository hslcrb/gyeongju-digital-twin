# 慶州千軍洞の東・西三層石塔：公開外観メッシュ

[原文](CHEONGUN-PAGODAS.ko.md) · [English](CHEONGUN-PAGODAS.en.md) · 日本語

対象は宝物指定の**慶州千軍洞東・西三層石塔**（千軍洞550-2・550-3）の現存二基。感恩寺跡東・西三層石塔とは別である。寺跡全域、失われた建物、歩道、周辺施設、地下、塔内部は復元しない。写真に写る柵、案内板、農地はGLBに含まない。

## 根拠と地理参照

- [国家遺産庁ポータル](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1123701680000&pageNo=1_1_1_1)で正式名、地番、二基の公開全景、二重基壇上の三層構造を確認。[国家遺産デジタルサービス](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859668190200209)の[全景](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=1)、[東塔立面](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=2)、[双塔と西塔の残存頂部](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=6)を参照した。[道の文化遺産資料](https://www.gb.go.kr/Main/open_contents/section/chis/page.do?cmd=2&id=000095&mnu_uid=15594)の屋蓋石五段、隅柱にも合わせた。
- 公開現地案内板を引用した[踏査記録](https://dapsa.kr/blog/?p=33929)の西7.7 m・東6.7 mを高さの基準とした。6.15 m・6.18 mの基壇幅、塔身の細部寸法、反りと表面は空撮・写真に基づく近似。公式3Dモデルや写真は再配布していない。
- [OSM node 5450638273](https://www.openstreetmap.org/node/5450638273)は史跡全体を表す一地点の名称としてのみ使用。北向きの[Esri World Imagery z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103091/225211)を拡大し、別々の明るい矩形基壇を読み、屋根の暗い影と周囲の明るい道は除いた。逆投影した西 (151.8,155.5; 35.83161205, 129.28105724)、東 (204.0,164.3; 35.83157377, 129.28133726) の中心は25.628 m離れる。向きは空撮から約−11°。座標・角度の桁数は測量精度を意味しない。
- 配信Gitの広域DSM、assets/gyeongju.glb blob 936fec0a7e2bb40502693912f4f647e30812f7ddと同一のファイルを実際にMeshopt復号した。塔四隅のDSM三角形を補間し、最も高い角＋22 mmで石を始めた。地形差は西0.310 m、東0.311 m。基壇の表示標高は西210.037 m、東210.221 mで現地標高ではない。高さを合わせる石色の垂直端は基壇内だけに置き、底をDSMより60 mm埋める。独立地面・平面・基壇外の追加レイヤーはない。
- 保守的な座標箱間の最小下限は慶州タワー676.48 m、ソルゴ687.77 m、HICO879.04 m、中道タワー947.99 m。比較対象との投影三角形の重複、都市OSM建物候補はない。ミラーに慶州ワールド全体のGLBがなく、そのバイナリを復号したとはしない。代わりに公園のソース境界矩形、実ドラケンのランタイム3D曲線をそのまま照合した（緩衝込みで最低238.51 mと591.08 m）。地域DSMは配信と同一だが都市GLB復号検査はローカルミラーに限る。既存地面・道路・森・公園・機能の変更やマスクはない。

## モデルとビルド

- 各塔の低い下層基壇、大きな上層基壇、面に浅く彫った四柱、三つの塔身石の隅の線、軒先の反りは実メッシュ。屋蓋石は五段の受けを直接造形した。西塔だけに写真に見える小さな相輪残存部があり、東塔は三つ目の屋蓋石で終わる。両塔とも未確認の飾りや完全な相輪は追加していない。
- models/cheongun-pagodas.blend：東西22個の編集可能メッシュ、材質、Cyclesカメラ、自然光。レンダー周辺のDSMは別コレクションで、地面材は空撮テクスチャや現地測量ではない。
- assets/cheongun-pagodas.glb：市スケールのワールド座標Meshopt、112,144 B、10,038三角形、7材質。同じ三角形でドローコール93 → 7。地面・照明・カメラ・写真・外部URIはない。Cyclesの手続き型石材に代えて独自色のみglTFに渡す。
- 実Cyclesの二視点とChromium WebGL画像は docs/renders/cheongun-pagodas-{pair,west-detail,browser}.jpg。両塔を見る ?place=cheongun-pagodas でGLB要求1回、選択とレイヤー登録、ランタイムエラーなしを確認した。

再現と検証：

```sh
python scripts/derive-cheongun-pagodas.py /path/to/osm-bbox.xml data/cheongun-pagodas.json
node scripts/inspect-cheongun-context.ts assets data/cheongun-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-cheongun-pagodas.py -- out/cheongun --render
python scripts/prepare-cheongun-places.py out/cheongun/grade.json src/cheongun-pagodas-place.json
node_modules/.bin/gltfpack -i out/cheongun/cheongun-pagodas.glb -o assets/cheongun-pagodas.glb -cc -vp 16 -vn 10 -km
node --test tests/cheongun-pagodas.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-cheongun-pagodas.ts
```

[第17回Blender編集原本](../../../models/gyeongju-night-facilities-17.blend) · [同じ市街で開いた実Chromium](../../renders/cheongun-pagodas-browser.jpg)。
