# 安康邑・北慶州行政福祉センター：比火院路47の本棟の公開外観

[原文](ANGANG-OFFICE.ko.md) · [English](ANGANG-OFFICE.en.md) · 日本語

慶州市安康邑比火院路47の**北慶州行政福祉センター本棟**のみを制作した。安賢路1476の安康青少年文化の家・安康文化会館の表記や、クブランドゥリムギルの北慶州体育文化センターとは別の建物である。行政棟の内部、地下、運用情報、付属棟、私有地、車線・駐車場・アクセス動線、階段・スロープ、保安装置、慶州市のロゴは含めない。中央ガラスと窓は閉じた不透明外皮である。

## 根拠と位置合わせ

- [慶州市安康邑の公式住所・位置](https://www.gyeongju.go.kr/village/angang/page.do?mnu_uid=372)で比火院路47と現在の本棟を確認した。位置ページの地図マーカー（35.9902260, 129.2270880）は敷地の確認にのみ用いる。
- 慶州市の[安康邑本棟の公開写真投稿](https://gyeongju.go.kr/village/angang/page.do?mnu_uid=379&pageNo=26&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=261743&parm_mnu_uid=1341&srchBgpUid=1014&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&step=258)にある[2023年の実際の正面全景](https://www.gyeongju.go.kr/upload/board/board_1341/bod_261743/69A8D7E85BED472887BC4A00066F5834.jpg)を確認した。明確にくぼんだ前面、薄い白枠の不均一な青い縦窓、中央の深く入った多分割ガラス、石に沿う幅広く暗い軒、ひさしの2本の柱を分けた。写真の電光表示の文言、慶州の標語と印刷物は複製せず、黒い外部ひさしには施設名を一般的な文字メッシュでのみ入れた。
- [OSM way 1354179559(v2)](https://www.openstreetmap.org/way/1354179559)には同じ道路名住所と本棟名があり、閉じた本棟の外形頂点10個を得られる。[北側の航空z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102948/225172)と[南側の航空z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102949/225172)で屋根と曲がった広場側の立面を照合した。屋根の外形にはOSMの正確な10座標を使う。外壁の曲がった部分は写真に沿って凹部を滑らかにつなぎ、同じ外形内で近似した。窓幅、写真範囲外の外皮の詳細、高さ約14.2m、ガラスの1.13mの段差はモデル上の比率で、測量値ではない。
- 配信版と一致するassets/gyeongju.glbのGit blob 936fec0a7e2bb40502693912f4f647e30812f7ddからCopernicus DSMを実際のThree/Meshoptで展開し、三角形を補間した。建物中心24.728、外周地面24.268–24.991、構造上面基準25.200はビューアー表示上のmである。外壁下の基壇だけを接点に調整し、別の緑地・広場・大規模な地面置換・切り取りは行っていない。
- 実際の比較メッシュでは、対象範囲は観稼亭から少なくとも2,387.90m、玉山書院から6,203.45m、皇城公園から14,338.22m離れていた。比較三角形の重複と都心側の元データをマスクする候補はともに0。局地の都市レイヤーの確認であり、広域DSMとは異なり本番の都市GLB全体のバイト一致は主張しない。周辺の建物、道路、土地、森林は維持する。

## 編集と検証

- models/angang-office.blend：実際に曲面を持つ外壁、石パネル、不透明窓、くぼんだ中央ガラス、簡素な看板、本棟外形メッシュ18個を編集できる。カメラ、プレビュー用DSM、自然光は別コレクションに置き、GLBから除外する。
- assets/angang-office.glb：ワールド座標のMeshopt、203,060B、28,532三角形、14マテリアル、描画コール35 → 14。写真・カメラ・外部URI・独立した地面はない。実Cyclesの静止画2枚とChromiumキャプチャーはdocs/renders/angang-office-{facade,glazing,browser}.jpg。Nodeで元の屋根頂点10個、基壇の接地、中央窓の1.13mの段差と不透明面、実際の窓高をバッファーから検証する。

```sh
python scripts/derive-angang-office.py /path/osm.xml /path/official-site.html data/angang-office.json
node scripts/inspect-angang-context.ts assets data/angang-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-angang-office.py -- out/angang --render
python scripts/prepare-angang-place.py out/angang/grade.json src/angang-office-place.json
node_modules/.bin/gltfpack -i out/angang/angang-office.glb -o assets/angang-office.glb -cc -vp 16 -vn 10 -km
node --test tests/angang-office.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-angang-office.ts
```
