# 皇理団キル・鮑石路の店舗外観3か所：第1回記録

[原文](HWANGRIDAN-STREETFRONTS.ko.md) · [English](HWANGRIDAN-STREETFRONTS.en.md) · 日本語

> 現在の立面、昼夜の再現、新しい制作コマンドは[第2回記録](HWANGRIDAN-DAY-NIGHT.ko.md)を参照してください。

## 範囲と地図上の配置

皇理団キルの都市モデルにある名称未設定の建物外形に3店の立面を置きます。展示用の別原点に浮かぶ装飾ではありません。既存 OSM 建物外形を選び、同じ原点・投影・高さ関数で Blender メッシュと GLB を作ります。鮑石路の元の中心線 OSM [1000945164](https://www.openstreetmap.org/way/1000945164)に照らし、ファンナムチョンドゥギを道路東側の西向き、1083の慶州黄金10ウォンパンとカベヒャンジュを道路西側の東向きとしました。住所点とポリゴンは代替できません。ピンが歩道や建物裏にあるときは地番と近い外形を照合し、道路側の長辺に立面を置きますが推定として扱います。

| モデル | 住所と資料 | 形状 |
| --- | --- | --- |
| ファンナムチョンドゥギ | 鮑石路1078、皇南洞283-2。[韓国観光公社の店写真](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a8264a27-3b43-4d3a-9f9b-d1312b293148)、[道路名住所・建物番号の写し](https://findby.co.kr/details/38166-471303305063-st-652b3d998c641f9e389cc302)、[2026年6月の現地写真](https://gosary.tistory.com/449)、[OSM 1480931697](https://www.openstreetmap.org/way/1480931697) | 左側の板張り、木の受け渡し窓、赤い下部、青灰色の瓦溝と丸い垂木端、注文窓上の別文字と横長看板。他支店の写真は混ぜていません。 |
| 慶州黄金10ウォンパン | 鮑石路1083、皇南洞278-1。[住所が一致する2024年写真](https://www.diningcode.com/profile.php?rid=6gSqby0EyG05)、[住所と1階の公開要約](https://www.zimssa.com/real-estate/4713011000102780001009702)、[OSM 1480372693](https://www.openstreetmap.org/way/1480372693) | 黄色い正面、二つの提供区画と中柱、板張り破風と青灰色の屋根線。「本店」で出る別の鮑石路店は使いません。丸い10の札は単純なモチーフで、硬貨の図柄ではありません。 |
| カベヒャンジュ | 鮑石路1063、皇南洞303-9。[市の観光案内・公開写真](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=6866&mnu_uid=2287)、[公式正面写真](https://gyeongju.go.kr/upload/content/thumb/20211230/C584E454C7244DC7BE5291A400B16032.jpg)、[OSM 1483599815](https://www.openstreetmap.org/way/1483599815) | 写真で確認した灰ベージュのれんが、金属枠、左の入口、右の大窓、中央の住所札。 |

## 建築物台帳と推定値の区別

- [国土交通部の建築物台帳表題部](https://www.data.go.kr/data/15044720/fileData.do)、[建築HUB API](https://www.data.go.kr/data/15134735/openapi.do)、[建物空間情報](https://www.data.go.kr/data/15029175/standard.do)を対象資料としました。API はサービスキーが必要で、3筆の表題部原本や図面は直接照合できませんでした。台帳上の実測高・面積・壁長が反映されたという意味ではありません。
- 鮑石路1083は再公開要約の地上1階を参照。店舗ピンと建物中心住所は約16m離れ、住所から最も近い外形は約1.38mで道路西側の面を選びました。地番台帳・現地測量で確定した配置ではありません。1078・1083の番号は公開住所用の**建物管理番号**で、台帳表題部の識別キーとは別です。カベヒャンジュの第三者要約には1階・約21㎡が出ますが、同住所内の別棟・店舗との対応が未確定で面積を計算に使っていません。
- 平面外形はリポジトリの OSM 抽出、地表高は既存の全域 DSM に基づきます。道路幅、歩道段差、背面、構造、高さ、屋内は写真で分からない部分があり近似です。写真をテクスチャーにせず、文字・ガラス・瓦・れんが・看板パネルを別メッシュにしました。撮影日が異なるため、現在の広告、メニュー、営業状態は表しません。
- アンカーは慶州ワールドの X/Z、Blender 原本は km 座標。標高2倍は建物の足元だけです。cut は [minX,minZ,maxX,maxZ] に0.30mの余裕を足した置換範囲です。ルートノードで店舗ごとのカメラを構図設定できます。
- 写真で確認したのは**3か所**のみで、皇理団キルの全カフェ・店舗を再現したわけではありません。他の都市外形は保持します。

## 制作スチル

自作モデルの静止画です。検算用の舗装カードはレンダーのみで、Blender 原本・GLB にはありません。参考写真は再掲載しません。

| ファンナムチョンドゥギ | 慶州黄金10ウォンパン | カベヒャンジュ |
| --- | --- | --- |
| ![木の窓と赤い下部](../../renders/hwangnam-jjondeugi-streetfront.jpg) | ![破風と黄色い看板](../../renders/gyeongju-sipwonppang-streetfront.jpg) | ![左の扉と右の大窓](../../renders/gabae-hyangju-streetfront.jpg) |

## 再生成と検算

```sh
blender -b --python scripts/hwangridan-streetfronts.py -- /tmp/hwang-shops --batang /path/to/GowunBatang-Bold.ttf --dodum /path/to/GowunDodum-Regular.ttf --places src/hwangridan-streetfronts-places.json --render
npx --no-install gltfpack -i /tmp/hwang-shops/hwangridan-streetfronts-raw.glb -o assets/hwangridan-streetfronts.glb -cc -vpf -vn 12 -kn -km
cp /tmp/hwang-shops/hwangridan-streetfronts.blend models/
node --test tests/hwangridan-streetfronts.test.mts
```

Noto Sans CJK Bold が既定パスにない場合は Blender に --font を指定します。文字はメッシュ化するためウェブから別フォントを要求しません。Three.js GLTFLoader と Meshopt で最終ファイルを読み、3モデル、重複のない元 way、地形上での有効な位置・高さ、看板・ガラス、全域での位置とサイズ上限を検査します。
