# 甘浦港南防波堤灯台：公開外観

[原文](GAMPO-SOUTH-BREAKWATER.ko.md) · [English](GAMPO-SOUTH-BREAKWATER.en.md) · 日本語

甘浦港南防波堤の先端にある白い灯塔を再現しました。松台末灯台とは別の施設です。感恩寺跡三層石塔の段状の輪郭は暗色で描くだけでなく、2つの外壁で背景が実際に見える立体開口にしました。円形基壇、写真の外階段と手すり、比較的細い角柱、くさび形の塔身、上部の四角いデッキ、円筒状の青緑反射ガラス、白いドームを個別に編集できます。他の2面の浮き彫り風の輪郭、階ごとの比率、パネル断面は観察に基づく概算です。

## 根拠

- [海洋水産部・2021年12月の灯台](https://www.mof.go.kr/doc/ko/selectDoc.do?bbsSeq=17&docSeq=43849&menuSeq=381)は、甘浦港南防波堤の灯台、三層石塔を陰刻した外観、周辺の海上公園を紹介しています。
- [韓国政策ブリーフィング・灯台パスポートで巡る旅](https://www.korea.kr/briefing/policyBriefingView.do?newsId=148901392)は防波堤の先端と白い灯塔の写真を掲載し、高さを16 mとしています。地形の高さとは別に、塔の外観モデルの基準としました。設置年の記載は2つの公式資料で異なるため、建設の経緯を制作根拠にはしていません。
- [慶州文化観光・松台末灯台](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=266&mnu_uid=4715)は両灯台を明確に区別しています。[甘浦海上公園の公開写真](https://www.gampoya.co.kr/tour/%EA%B0%90%ED%8F%AC%ED%95%AD-%EA%B0%90%ED%8F%AC%ED%95%B4%EC%83%81%EA%B3%B5%EC%9B%90/)は円筒形の灯籠と開口全体の補助資料です。光源、明るさ、実際の点滅周期は未実装です。参考写真はマテリアルやテクスチャとして配布しません。
- 座標：© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、[灯台ノード13739109729](https://www.openstreetmap.org/node/13739109729)、[防波堤の面1500640502](https://www.openstreetmap.org/way/1500640502)、[アクセス路1500640503](https://www.openstreetmap.org/way/1500640503)。灯台ノードは北緯35.8040522°、東経129.5092362°です。既存甘浦アセットには別の松台末灯台ノード13729267611の概念モデルだけが入っています。方位はアクセス路と公開写真に基づくもので、測量値ではありません。

## 統合と検証

- 既存 `gampo.glb` の防波堤表面と山・海・海岸線は編集もマスクもしません。固定位置は glTF の `[26.9161873949, 0.0032, 3.1058949096]` です。既存 Blender 防波堤面のワールド高 +3.2 m に基壇を4.5 cm差し込み、小さな隙間をなくしました。1ワールド単位は1 kmです。
- 編集元はローカルのメートル単位の `gampo-south-breakwater-lighthouse.blend` です。位置付き編集用 `gampo-south-breakwater-lighthouse-city.blend` とウェブ用 `gampo-south-breakwater-lighthouse-city.glb` は公開外観だけを含みます。レンダー用防波堤、消波ブロック、海はローカルファイル内の別コレクションで、配布モデルにはありません。
- 甘浦近景の開始点には `cameraWorldExample` / `glTFWorldFocus` を使えます。カットはありません。写真に基づく景観シミュレーションであり、航海資料、施設へのアクセス、灯台操作、内部機器、安全・土木性能のシミュレーションを代替しません。
- 生成：`blender -b --python-exit-code 1 --python build-gampo-south-breakwater.py -- models/gampo.blend out`。圧縮は `gltfpack -i out/gampo-south-breakwater-lighthouse-city-raw.glb -o out/gampo-south-breakwater-lighthouse-city.glb -cc -kn -ke -noq` でワールド座標の精度を保ちます。
- 検証：Blender で元の防波堤への基壇投影7点、塔の上端・下端、開口、壁面を個別に確認します。ビューアーと同じ Three.js GLTFLoader/MeshoptDecoder で再読み込みし、材質と範囲を検証します。
