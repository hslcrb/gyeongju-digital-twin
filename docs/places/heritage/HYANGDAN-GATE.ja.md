# 慶州・良洞の香壇：外大門の高い一間

[原文](HYANGDAN-GATE.ko.md) · [English](HYANGDAN-GATE.en.md) · 日本語

良洞村の宝物**香壇**について、**東の外側から見える現外大門棟の一間**のみを制作しました。母屋に付く旧中門や良洞の観稼亭とは別です。屋内、庭、他の建物・付属区画、利用・占有状況、別の塀・階段・進入動線、出入りの装置、内側からの細部は再現していません。木製正面は閉じた不透明メッシュです。

## 公開の根拠、範囲と位置

- [国家遺産庁ポータルの香壇登録情報](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C04120000%2C37&pageNo=1_1_1_1)で正式名称と指定を確認しました。[デジタルサービスの正面写真](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13921658968036306359&type=T)と[1999年精密実測の大門棟東側写真](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13984451452613786500&type=T)で見える木色、高くなった一間の高さ、外側の垂木・基壇を確認しました。[西側面の記録](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13984451453908786854&type=T)は高い瓦面の側の照合だけに使いました。原写真、航空タイル、内部図面は含めていません。
- [韓国民族文化大百科事典](https://encykorea.aks.ac.kr/Article/E0062889)によれば、外大門棟は1995年築で東向き三間。[Korea Journal 57(3)、2017年、表6](https://www.accesson.kr/kj/assets/pdf/8431/journal-57-3-112.pdf)は二施設の現外門と旧大門を区別します。国家遺産庁の記録と航空画像の両方に一致する**南の高い一間**だけを作り、隣の二間は除外しました。
- [OSM 香壇リレーション](https://www.openstreetmap.org/relation/10954658)で地点を区別し、[OSM way 787561507](https://www.openstreetmap.org/way/787561507)の南端と[北を上にした Esri 航空画像 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102940/225191)の南端の屋根跡を合わせました。タイル入力 (40.3, 73.7)、変換結果35.99990971°N、129.25299329°E。桁数は測量精度ではありません。一間のみが範囲で、航空画像の軒先が不鮮明なため幅・高さ・方位（88.2°）は外観写真比率を含む概算です。OSM 全ポリゴンや既存屋根外周は配布ファイルに記録していません。
- 配信と同じ Copernicus DSM（assets/gyeongju.glb、Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd）の三角形をデコードし、柱付近の4隅が表示上54.140–55.334mと確認しました。約2.76×2.54mの基壇内でだけ石の下を合わせて段差をつなぎました。始点4か所は DSM に55mm入り、上面基準は表示55.459m。現地標高や排水・地形改造ではありません。
- 既存の**観稼亭**メッシュから制作範囲と4mの余裕込みで44.62m以上。良洞・玉山書院・読み込み済み地域道路・ローカル都市ファイルとの投影三角形の交差は0、都市ソース候補0。村・道・林へのマスクや削除はなく、配信と同一の地域原本地形以外の都市比較はローカルミラーに限ります。

## 形状と検証

明るい花崗岩の礎石、石基壇の接合部、古びた木柱・横桟・板戸、軒の垂木端、反った瓦面と丸瓦の先、側面の浅い木製破風はいずれも実 Blender メッシュです。GLB で棟瓦の端は上面より約4.257m、写真比率による値です。門の奥が見えたり通り抜けを促したりする透明な隙間は作っていません。写真の仮の紙や不明な模様は省略しました。

- models/hyangdan-gate.blend：編集可能な外部メッシュ13個と別の Cycles スタジオ。プレビュー地形・照明・カメラは GLB に含めません。
- assets/hyangdan-gate.glb：151,932 B、ワールド座標 Meshopt、11,598三角形、16材質、35 → 16ドローコール。写真・カメラ・地形・外部参照なし。
- docs/renders/hyangdan-gate-{front,tiles,browser}.jpg：外側からの実際の Cycles レンダー2枚と、公開正面側のデスクトップ WebGL。
- ?place=yangdong-hyangdan-gate：モデル要求1回、指定レイヤーの読み込み、実際の Chromium ランタイムを確認しました。Node で航空画像の逆投影、元 DSM への四隅の接地、瓦の両側のサンプル、正面3本のレイの不透明な接触を確認しました。

```sh
python scripts/derive-hyangdan-gate.py /path/to/osm-bbox.xml data/hyangdan-gate.json
node scripts/inspect-hyangdan-context.ts assets data/hyangdan-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-hyangdan-gate.py -- out/hyangdan --render
python scripts/prepare-hyangdan-place.py out/hyangdan/grade.json src/hyangdan-gate-place.json
node_modules/.bin/gltfpack -i out/hyangdan/hyangdan-gate.glb -o assets/hyangdan-gate.glb -cc -vp 16 -vn 10 -km
node --test tests/hyangdan-gate.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-hyangdan-gate.ts
```

[第19回 Blender 編集原本の香壇シーン](../../../models/gyeongju-night-facilities-19.blend) · [実際の Chromium](../../renders/hyangdan-gate-browser.jpg)。
