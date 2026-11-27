# 慶州駅と慶州料金所：屋根の先端と地面につながる前庭

[原文](GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md) · [English](GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.en.md) · 日本語

乾川邑の**現行KTX慶州駅**と京釜高速道路の**慶州料金所**を別々に手直しした。城東洞の慶州文化館1918（旧慶州駅）、西・東・南慶州料金所は変更していない。離れた道路・鉄道の線形、路面・車線、運用設備は対象外。視覚モデルの入口は閉じており、実際の歩行経路や運転案内には使えない。

## 現行慶州駅：見えにくかった玄関の層を作り直す

[KORAIL現行駅案内](https://www.korail.com/ticket/train/stationGuide/station/view?stationSeq=10281790)によると、2023年に新慶州駅から改名したこの駅は韓屋の瓦や仏国寺の回廊の曲線を設計に取り入れた。[KORAIL正面写真](https://korailstory.com/page/vol10/15.html)と[改名時期の斜め写真](https://www.fnnews.com/news/202312270740166808)で広場側を確認した。高く上がる鋼製屋根の端は、低く曲がった入口ひさしと異なる。上には明るい鋼材で縁取った尖った端、駅名板の下には明るい石の長い水平帯、その下に暗いひさし、太さが異なる柱や扉枠が見える。一時的なAPEC文字、案内色の印刷、造園展示は入れていない。

旧GLBでは波状屋根は読めたが、正面の稜線が丸く終わり、明るい石帯とひさしの端が一体に見えた。近接すると、前庭の後ろが地形メッシュに届かず、床下の暗い隙間が出た。写真で判断できる外観のみ修正した。

- 屋根の波とトラスを維持し、**モデル上の**正面端20か所に暗い三角板、明るい縁、補強材を追加した。個数、長さ、部材は実測ではない。[OSM駅全体輪郭175745978](https://www.openstreetmap.org/way/175745978)、既存アンカー、基壇は移動しない。
- ガラス面の間の石帯を切り分け、桟を持つ駅名板の「경주역 / Gyeongju Station」を少し大きくした。玄関床に石の敷居をつなぎ、独立した曲面瓦ひさしと丸めた端、細い支持材、ガラス扉枠と取っ手を作った。内部は不透明なまま。
- 階段端とステンレス手すりを分けた。薄い赤い床は既存範囲内でれんが面と支えを持つ構造にした。階段脇と正面は実際の地域DSMに43境界点でレイを飛ばして固定し、下端を約0.37 m埋めた。外側地形を切ったり道路を敷いたりしていない。粗いDSMと駅のローカル基準にはモデル上9～21 mの差があり、**下に伸びる前庭の基壇は浮いた面を閉じる補正であって、実測擁壁や広場勾配ではない**。実際の広場端と連絡路を精確に合わせるには別の地形・道路資料が必要。

| 旧運用GLB／同視点 | 修正版／同視点 |
| --- | --- |
| ![旧慶州駅正面](../renders/gyeongju-station-public-before.jpg) | ![修正版の慶州駅正面](../renders/gyeongju-station-public-after.jpg) |

## 慶州料金所：2025年開通写真と現行レイヤーを分ける

[韓国道路公社の開通発表](https://www.ex.co.kr/portal/biz/bbs/layout1/selectBoardArticle.do?authFlag=Y&bbsAttrbCode=BBSA06&bbsId=BBSMSTR_000000000183&bbsTyCode=BBST01&nttId=29050&pageIndex=1)と[付録3ページ上部の竣工後空撮](https://itskorea.kr/downloadFile.do?fileId=FILE_000000000106189&fileSn=1)を使用。中央・両側の重なった屋根、反る隅、立体の白い棟、反復する青緑の軒板、左の一般ブースのオレンジ窓枠を確認した。式典テント、仮設広告、写真で隠れた背面設備は複製していない。

- 旧版の白帯は平らに見え、瓦端がほぼ同じ高さで閉じていた。白い大棟・下り棟を厚みのある折り曲げメッシュにした。両端の反りは全瓦でなく、外隅ほど強くした曲面。棟端の黒い飾りと青緑の軒板を分けた。
- 色が確認できた側の既存一般ブース3か所だけに、オレンジの枠と奥の暗いガラスを追加。新規ブースや反対側の未確認色は作っていない。
- 屋根のOSM 244635138と既存中央アンカー63.37×11.48 mを維持。車線区画、複数車線Hi-Pass 2+2の塗装、安全柵、ガントリー、アスファルトの実復号頂点・三角形インデックス9群は旧配信GLBと一致する。現在の運用車線が旧モデルとまったく同じという確認ではない。一組の写真から読む軒・瓦・ブースの一部であり、現地精度や施工寸法を主張しない。

| 旧運用GLB／同視点 | 修正版／同視点 |
| --- | --- |
| ![旧慶州料金所外観](../renders/gyeongju-toll-public-before.jpg) | ![修正版の慶州料金所外観](../renders/gyeongju-toll-public-after.jpg) |

## Blender、ウェブと検証

| 対象 | Blender編集メッシュ／三角形 | Meshopt GLB |
| --- | ---: | ---: |
| 慶州駅 | 47 / 52,460 | 691,236 B（旧535,172 B） |
| 慶州料金所単体 | 37 / 34,162 | 396,040 B（旧246,456 B） |
| 4料金所統合.blend | 85 / 48,390 | 該当なし |

- [慶州駅Blender](../../models/gyeongju-station-exterior.blend) · [慶州料金所単体Blender](../../models/gyeongju-toll-exterior.blend) · [4料金所統合Blender](../../models/gyeongju-toll-gates.blend)。Blender 4.3.2で全て開き直し、メッシュ妥当性と外部フォント、写真、ライブラリに依存しないことを確認した。
- 正面画像は**座標・カメラ・レンズ・光を固定**した1120×780の前後Cyclesレンダー。手前のモデルが隠れる代用品でなく、旧配信GLBを実際に復号した。両方に同じ地域地形を用い、写真は成果物に複製していない。
- 実Three.js Meshopt復号と原本地形によるNode検証は4/4。アスファルト・道路9群の一致に加え、西・東・南慶州GLBを同じビルダーで再生成し、運用GLBとファイル単位で完全一致した。現地図面や運用サイトのアクセス権を検査したわけではない。
- OSM座標資料 © OpenStreetMap contributors、[ODbL](https://openstreetmap.org/copyright)。頂点・部材はBlenderで新規作成した。

再現は[慶州駅の既存生成手順](GYEONGJU-STATION-EXTERIOR.ko.md)と[料金所の既存生成手順](GYEONGJU-TOLLS.ko.md)の最新スクリプトを使う。前後画像は `scripts/render-gyeongju-transport-matched.py` に旧配信をBlender用に展開したGLB、新 `.blend`、該当メトリクス、同一の地域地形を渡す。検証は `node --test tests/gyeongju-station-exterior.test.mts tests/gyeongju-tolls.test.mts tests/gyeongju-transport-public-frontage.test.mjs` および `blender -b FILE.blend --python-exit-code 2 -P scripts/verify-gyeongju-transport-native.py`。
