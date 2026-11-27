# 吐含山樹木景観林：鳥項山の稜線にある低木と若木の樹冠

[原文](TOHAM-WOODY-SLOPE.ko.md) · [English](TOHAM-WOODY-SLOPE.en.md) · 日本語

吐含山の主峰や仏国寺の境内ではない。稜線がつながる鳥項山側、獐項里の実際の**樹木景観林**で、上部の既存道の曲がり内側849.64 m²だけを補強した。中心は35.7524724°N、129.3639976°E。既存の両山頂、仏国寺と石窟庵、展望・発電施設、周囲の道路・歩道・地形は変更していない。

## 確認根拠

| 資料 | 確認した範囲 |
|---|---|
| [慶州市文化観光の樹木景観林案内](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=3755) / [慶州市の造成記録](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=217&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=172148&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) | 獐項里と鳥項山のつながり、景観林全体と低木・若木の植栽背景。当時の本数・予定樹種は対象区画の実地調査値ではない。 |
| [慶州市公式ブログのカン・ヒョン氏による2023年6月写真](https://blog.naver.com/gyeongju_e/223123265999)（[同記録の保存版](https://www.welfarehello.com/community/hometownNews/%EA%B2%BD%EC%A3%BC-%EC%88%98%EB%AA%A9%EA%B2%BD%EA%B4%80%EC%88%B2-%EB%B6%88%EB%A6%AC%EB%8B%A8%EA%B8%B8-SNS-%EC%95%8C%EB%A6%AC%EB%AF%B8-%EA%B0%95-%ED%98%84--e412daaa-b6c9-4011-9654-a7640cc1b872)） | 初夏の草、整然としながら不均一な低木のまとまり、その間の若木の相対的な樹冠の大きさ。施設、人、標識、写真自体は含まない。 |
| [Esri航空画像の日付・精度](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/10/query?f=pjson&geometry=129.3639976,35.7524724&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,SRC_DATE,SRC_RES,SRC_ACC,SRC_DESC,NICE_DESC&returnGeometry=false) | z18、x225271–225273・y103162–103164。メタデータ5008155、2025-05-13、LG01、原解像度0.34 m、位置精度5 m。株ごとのおよその中心と既存道の縁。元画像はウェブや原本に入れない。 |
| [OSM歩道1381067547](https://www.openstreetmap.org/way/1381067547)、[近接境界1381067534](https://www.openstreetmap.org/way/1381067534)、[近接境界1381067535](https://www.openstreetmap.org/way/1381067535) | 実際の線形3本は重複回避の距離検査のみ。現在の通行可否、開放、登山情報は推測していない。© OpenStreetMap contributors。ODbL抜粋は `data/toham-woody-slope.odbl.json`。 |

初夏2023年を参考にしつつ、航空画像で確認できる造成・配置区域だけを使った。樹種、樹齢、幹の正確な位置、現在の葉は実測していない。根拠のない露岩、成木位置、山頂への新道は加えていない。

## メッシュと原本の保全

- 空撮で読めた41の樹冠中心候補から、道に重ならない**40個**を代表として描いた。低い13、中型低木22、若木高の樹冠5で、現地の悉皆調査ではない。下に細い草の束2,326個。枝・幹のリング断面、葉一枚ずつと葉脈の小さな折れを実形状にした。
- 49組の近遠ペアが同じ根元とワールド変換を共有する。遠くでも簡略な枝と葉の実メッシュが同じ位置に残る。減らすのは葉と枝の数だけで、距離切り替えを分散し狭いヒステリシスを設けた。遮蔽板、一面単色の植生ポリゴン、植生写真テクスチャはない。
- 元の `gyeongju.glb` のCopernicus DSM三角形に根元を配置。独立レイ219本で22 mm埋め込みの誤差は最大0.502 mm。既存歩道の2.15 m検査帯に対して樹冠端はさらに最低0.591 m、ESA重複マスクは最低0.526 m離れる。2.15 mは実道幅ではなく余裕を取った検査帯。
- 既存ESAの森はそのまま。新GLBが正常ロードされた時だけ小さな樹冠輪郭40個内で重なる既存の根元を避ける。草地全体のマスクや旧地形置換はない。失敗時は元地域と森を維持する。

## ファイルと検証

- `assets/toham-woody-slope.glb`：905,604バイト、Meshopt＋GPUインスタンス。`models/toham-woody-slope.blend`：樹冠・草の個別編集、遠景変形、原DSM、QAカメラ2台。QA用DSMは色と形だけ参照し、GLBに書き出していない。
- 実Blender Cycles 1120×720は `docs/renders/toham-woody-{slope,leaves}.jpg`、実ローカル本番Chromium WebGLは `docs/renders/toham-woody-web-{desktop,mobile,close}.jpg`。写真原本や合成プレビューではない。
- 生成：`scripts/extract-toham-ridge.py`（OSM除外境界・空撮判読）、`scripts/extract-toham-terrain.ts`（元GLB）、Blender `scripts/build-toham-wood.py`（Shapelyは `BLENDER_VENDOR`）、`scripts/pack-toham-wood.mts`、`scripts/meta-toham-wood.py`、任意の統合パッチ `scripts/prepare-toham-wood.py`。試験は `tests/toham-woody-slope.test.mts` と共通 `tests/browser-smoke.ts`。
- 本番TypeScriptとViteビルド、Node 3/3。Chromium 7/7：770px・390pxの遠景16/33、葉の近景44/5、ホイールで戻ると同じ49組で0/49、広域復帰、既存二山頂と仏国寺を維持、新GLB失敗時に旧地域と森を保持。
