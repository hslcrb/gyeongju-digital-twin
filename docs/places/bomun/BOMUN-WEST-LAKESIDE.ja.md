# 普門湖西岸の遊歩道・開発記録

[原文](BOMUN-WEST-LAKESIDE.ko.md) · [English](BOMUN-WEST-LAKESIDE.en.md) · 日本語


![普門湖西岸と細い林道の実Cyclesレンダー](../../renders/bomun-woodland-cycles-overview.jpg)

[木の近く](../../renders/bomun-woodland-pines.jpg) · [390pxのブラウザー](../../renders/bomun-woodland-browser-mobile.jpg) · [遠景](../../renders/bomun-woodland-browser-far.jpg) · [第13回の編集用原本](../../../models/gyeongju-night-facilities-13.blend)。

慶州・普門湖西岸の公開遊歩道のうち203.227mと、航空画像で識別できる湖畔の樹冠の一部を、編集可能なBlenderシーンにした。ムルノウル橋、普門亭、東宮園、水上公演場、ムルヒャンネ休憩所付近の既存アセットは複製していない。湖面と高さ、堤防、車道、橋、既存の運用はそのまま。

## 根拠と範囲

- [慶州文化観光の普門湖畔道案内](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=205&mnu_uid=4715)と[慶州市の事業位置図](https://www.gyeongju.go.kr/design/mayor2022/file/8th_promise_02-240122.pdf)の「普門湖畔遊歩道の照明補強事業」で、西・南岸の周回路と周囲の緑地を確認した。計画書の照明・休憩所・歩道橋はこの区間に追加していない。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。既存の[普門湖畔道441854115](https://www.openstreetmap.org/way/441854115)、[普門湖水域28419792](https://www.openstreetmap.org/way/28419792)、周辺の車道中心線で範囲を確認した。[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)のz18タイル225202–225204/103078–103080で道の実際の向きと樹冠群を照合。写真と航空タイルはファイルに含めていない。
- プロジェクトのxは5217.062–5417.014m、北向きyは1439.860–1531.677m。直線最短距離では遊歩道中心から既存車道中心線まで約20.38m、OSM水域まで3.83m以上。実測の道幅・路面材・勾配や通行案内ではない。画像で確認できるのは木の形や林の部分的な分布までで、個別の樹種や木の位置は断定しなかった。

## メッシュと互換性

- 既存地図の歩行線は幅2.38mの表示用近似として細くモデル化した。既存DSMの三角形と直接交差させた、上面・底面・側面の閉じた実メッシュである。広域GLBの水面や既存の歩行線に触れない陸地だけに表面を重ね、元地形は消さず水域も作り直さない。高さと勾配は既存シーンのDSMのままで、現地勾配や交通案内には使えない。
- 航空画像の約1,806m²にわたる四つの樹冠群へ代表木22本を配置。16の空間グループには近景用の編集可能な針葉型・広葉型の個別葉を置き、遠景には同じ根元と枝の中心を持つ軽量な樹冠シルエットを使う。実在のマツやサクラの個体台帳ではない。樹冠がなかった地面、車道、水域、歩行線には植えない。
- 広域ESA植生との重複に備え、読み込みに成功した場合のみ四つの樹冠ポリゴンを局地置換範囲に指定する。失敗時は元レイヤーを維持する。既存の湖のGLB・水位・道路・歩道橋は未変更。従来のビューと新しい「普門湖西・湖畔道」「普門湖西・湖畔の森」は別である。

## 再現と検証

`extract-bomun-woodland.py`（地図と限定範囲の景観GeoJSON）→ `extract-bomun-woodland-terrain.ts`（元GLBから実DSMと非配布の水面を抽出）→ `build-bomun-woodland.py`（BlenderとCycles）→ `pack-bomun-woodland.mts`（近遠のGPUインスタンスの別名とMeshoptウェブGLB）。Blender内に見える元DSMと水面は検証用の非配布コレクションにある。

`BOMUN_REGIONAL_GLB=assets/gyeongju.glb node --test tests/bomun-woodland.test.mjs`で元と新GLBにレイを当て、接地、既存歩行線・水域との重複0、狭い幅、近遠での根元・行列の一致、範囲を検査した。実CyclesとChromiumのキャプチャーは別々に残した。

最終試験：実際の陸地のレイ203か所で欠損および既存の水面・歩行メッシュとの重複は0、広域DSMより上の最大値は+0.1052m。側面の標本では幅と外側の範囲が保たれた。エンジンの広域ビューでの基準であり、実測精度ではない。デスクトップと390pxで確認し、近景／遠景は湖畔道1/15、湖畔林の近景6/10、遠景0/16、広域復帰後0/0だった。
