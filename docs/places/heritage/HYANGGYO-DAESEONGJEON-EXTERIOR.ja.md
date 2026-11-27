# 慶州郷校大成殿：南から見える一棟

[原文](HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md) · [English](HYANGGYO-DAESEONGJEON-EXTERIOR.en.md) · 日本語

校洞・校村アンギル27-20の**慶州郷校大成殿（宝物）**です。全羅南道の羅州郷校や校村の別建物ではありません。写真の正面と切妻屋根の側面を基準に、赤柱、閉じた三間、白壁、低い石基壇と中央両側の階段、短い石舗装と外部石柱二本を制作しました。扉を開いたり内部へ入ったりできません。位牌、室内、外三門・神三門・東廡・西廡・明倫堂、その他の道や塀は別のものとして残します。

## 根拠：屋根と座標を分ける

- [国家遺産デジタルサービス](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1123717270000&ctptUid=13898859672646200579)、[市の大成殿案内](https://www.gyeongju.go.kr/tour/page.do?chaNo=2513&cmd=2&mnu_uid=4797)、[韓国学中央研究院の正面写真](https://encykorea.aks.ac.kr/Article/E0070939)、[公開の正面写真](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE002951203)で南正面、三間、赤褐色と白、両面の切妻・瓦・礎石を確認。塗装、季節ごとの草、木製建具、鉄金物、瓦枚数と寸法は実測とはしません。
- [OSM境内面1157435574](https://www.openstreetmap.org/way/1157435574)、[大成殿建物1157435580](https://www.openstreetmap.org/way/1157435580)、[Esri画像](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)で中央本棟の屋根を照合。OSMの誤記「대상전」は再現用のみ記録し、画面は公式名を使用。公式記録の概ね南向きとOSM長辺に合わせ、推定約17.4°は現地測定や史料の角度とはしません。© OpenStreetMap contributors。
- 写真・航空画像はテクスチャ・バンドル・文書に入れていません。額は左から殿成大、伝統的には右から大成殿と読みます。Noto Serif CJKの少数文字から新しいメッシュを作り、写真の筆跡や元フォントは含めません。

## 技術開発記録

- WGS84中心は緯度35.8312562、経度129.216942375。慶州原点から東535.7042 m、北−82.7068 m、表示標高88.3904 m（高さ2倍モデルの地点値44.1952 m）。既存DSMを用い、地形、森林、車道を置換しません。中央石舗装は道路メッシュと重ならず、周辺25点を確認して外観区画は樹木でないため樹冠も隠しません。
- 実GLBの保守的な境界箱から、校村崔氏邸の庭まで最低約38 m、東部公開庭園まで約341 m、博物館まで約868 m。月精橋の地形・門マスクはここに及びません。周囲の東西廡と神三門は別のOSM IDで、変更しません。
- 同じ建物の市街地代替形状は外周5頂点から壁三角形10、屋根斜面6。AABBで周辺建物を切らず、外壁、輪郭と棟の座標を再計算し、**実際のビルド**で一意に属する面だけを探します。生成は `scripts/derive-hyanggyo-proxy-source.py`、実行は `scripts/derive-hyanggyo-current-proxy.ts`。座標や材質、面数、所有の衝突で重ね表示を中止し、元地形・代替形状を保存。作業用city-detailと別再圧縮版で動的抽出を確認しました。
- ノード `hyanggyo-daeseongjeon-focus`、地点 `hyanggyo-daeseongjeon`、ウェブ `assets/hyanggyo-daeseongjeon-exterior.glb`、Blender [第15回編集原本](../../../models/gyeongju-night-facilities-15.blend)。別DSMは `HYANGGYO_PROJECT_CITY` を設定し `node --test tests/hyanggyo-daeseongjeon-exterior.test.mjs` を実行。配布と同じ広域GLBで石板4点、位置・境界・屋根、16面の所有、SHA相違・重複・欠落での自動無効化を確認。Cyclesは市街地DSM上に対象だけを置き、周辺施設は描画していません。

| 南正面 | 切妻側面 |
|---|---|
| ![大成殿の正面レンダー](../../renders/hyanggyo-daeseongjeon-front.jpg) | ![大成殿切妻屋根のレンダー](../../renders/hyanggyo-daeseongjeon-gable.jpg) |

[第15回Blender原本の大成殿シーン](../../../models/gyeongju-night-facilities-15.blend)。韓国の公式指定名を使い、OSM誤記は名板に反映しません。[正面の実WebGL画面](../../renders/hyanggyo-daeseongjeon-browser.jpg)。
