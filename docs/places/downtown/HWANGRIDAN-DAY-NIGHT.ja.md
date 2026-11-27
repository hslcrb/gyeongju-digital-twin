# 皇理団キルと路東洞：店舗外観の第2弾、昼と夜

## 地図に加わったもの

| モデル | 根拠と再現の範囲 | 昼のレンダー |
| --- | --- | --- |
| Olivee（オリーブ） | [慶州市の住所案内](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7295&mnu_uid=2287)と[外観・中庭の写真](https://kr.trip.com/moments/detail/gyeongju-431-119446416/)。黄緑色の路地門、7-6の住所札、木枠のガラス戸、低いベンチと鉢を別々のメッシュにした。 | [見る](../../renders/street-olivee.jpg) |
| No Words（ノーワーズ） | [慶州市の案内：太宗路744の2階](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=22&mnu_uid=2287)と[入口写真](https://kr.trip.com/moments/detail/gyeongju-431-144822344/)。緑の窓枠、白い四角タイルと目地、小さな赤い看板を建物に直接モデル化。階高は近似。 | [見る](../../renders/street-no-words.jpg) |
| 皇南住宅 | [慶州市の住所案内](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=379&mnu_uid=4812)と[施工会社の写真](https://www.coteacote.co.kr/INNERCIRCLE/?bmode=view&idx=6681657)。白い漆喰壁、木格子、縦看板、砂利の庭、テーブル・椅子を再現。確認できた正面一棟が基準。 | [見る](../../renders/street-hwangnam-jutaek.jpg) |
| ファンナム・トゥコビ食堂 | [慶州市の住所案内](https://www.gyeongju.go.kr/tour_bak/page.do?cmd=2&con_uid=7482&mnu_uid=2287)と[韓国観光公社の入口写真](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=fe89168c-6d2f-44c1-8236-9e7ebbe070e0)。赤い入口の電球一つ一つ、奥行きのある入口、石の踏み段、竹を別々にした。 | [見る](../../renders/street-hwangnam-toad.jpg) |
| プレミアムダンス学院 | [公式チャンネル](https://www.youtube.com/channel/UCBatunD4YgAwzy8Xrd1ucOw)では**中央路29番ギル4の2階**、路東洞104-2。座標と近接するOSM建物輪郭は照合したが、正面写真を確認できないため2階の建具と看板は概念モデル。他店の名称や室内構造は含めていない。 | [見る](../../renders/street-premium-dance-studio.jpg) |
| 皇南チョンドゥギ、慶州黄金十ウォンパン、カベヒャンジュ | 既存の住所とモデルを維持。[第1弾の根拠](HWANGRIDAN-STREETFRONTS.ko.md)に基づき、青灰色の軒と赤い腰部、黄色の看板と木造の妻、レンガとガラスを区別して光沢や表面を細かくした。 | [チョンドゥギ](../../renders/street-hwangnam-jjondeugi.jpg) · [十ウォンパン](../../renders/street-gyeongju-sipwonppang.jpg) |

地図上で地点を選ぶと建物正面へ移動します。建物輪郭は既存のOpenStreetMap市街地スナップショットを使い、[地点の台帳](../../../src/hwangridan-streetfronts-places.json)に住所、標高、写真のURL、OSM way、変更範囲を記録しました。店舗・学院の8地点と従来の3区域、最大**11か所**の重複除去領域を扱いますが、道路と地形は切りません。住所の点が敷居や敷地の中心と同じとは仮定しておらず、通りの全店舗を実測で再現したものではありません。

## 実写の空、星の方向、影

以下の時刻は元の比較レンダーの条件です。運用版は[自動予報と96種類の空のライブラリ](../../engineering/GYEONGJU-SKY-ATLAS.ko.md)へ拡張しました。

- **昼、14:30 KST**：Poly Havenの [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)（Greg Zaal・Jarod Guest、CC0）。HDRパノラマを1,024 × 512のJPEGに変換し、ウェブの背景と編集原本で使用しました。別の地域で撮影された実際の雲で、その日の慶州の気象記録ではありません。太陽の方向は、慶州の日付・時刻を用いた近似式で別に計算します。
- **夜、22:00 KST**：[Moonless Golf](https://polyhaven.com/a/moonless_golf)（Greg Zaal、CC0）の天頂付近をぼかして混ぜ、色と散乱の印象だけを使用します。撮影地の地平線、明かり、星の座標は持ち込みません。[d3-celestialカタログ](https://github.com/ofrohn/d3-celestial/blob/master/data/stars.6.json)の明るい恒星1,838個について、[米国海軍天文台の計算法](https://aa.usno.navy.mil/faq/alt_az)で慶州の緯度経度・2026-11-26 22:00 KSTにおける方向を計算し、地平線より下を除きました。地形に隠れる部分はメッシュが遮ります。固有運動、歳差、大気差、月、リアルタイムの夜の天気は再現していません。リストのライセンスは[プロジェクトのBSD 3-Clause](../../../assets/licenses/d3-celestial-stars.txt)です。
- ウェブでは建物に影が落ちます。昼は選択地点を中心とする平行光、夜は暖色のスポットライトが正面と路面を照らします。瓦、木、漆喰、レンガ、塗装金属の粗さとばらつきを区別するため、メートル単位のシェーダーを使いました。従来のUIから **資料とモデル範囲 → 空のプレビュー → 夜に切り替え → 夜空を見上げる** と進むと確認できます。
- Blender Cyclesの[皇南住宅の夜景](../../renders/street-hwangnam-jutaek-night.jpg)と[トゥコビ食堂の夜景](../../renders/street-hwangnam-toad-night.jpg)にはカタログの星と面光源が含まれます。初回の検査では市街地モデルのキロメートル単位をランプに二重適用し、漆喰が白飛びしました。換算を修正し、瓦、漆喰、灯りの明るさを区別できるようにしました。レンダーの地面は正面確認用で、ウェブでは実座標の道路・地形を使います。

## Noonnuのフォントと再生成

[NoonnuのGowun Batang](https://noonnu.cc/font_page/733)と[NoonnuのGowun Dodum](https://noonnu.cc/font_page/734)を検討しました。制作側の[Gowun Batang原文](https://github.com/yangheeryu/Gowun-Batang/blob/master/OFL.txt)と[Gowun Dodum原文](https://github.com/yangheeryu/Gowun-Dodum/blob/master/OFL.txt)でSIL OFL 1.1を確認。韓屋の店名はBatangの太い字、階数・立て看板・学院の表示にはDodumを使いました。商標ロゴを複製していません。文字はBlenderでメッシュ化するのでブラウザーにフォントの追加ダウンロードはなく、フォント原本もリポジトリに収録していません。

```sh
blender -b --python-exit-code 1 -P scripts/hwangridan-streetfronts.py -- out/street \
  --batang /path/to/GowunBatang-Bold.ttf --dodum /path/to/GowunDodum-Regular.ttf \
  --places src/hwangridan-streetfronts-places.json --render --new-renders --night
npx --no-install gltfpack -i out/street/hwangridan-streetfronts-raw.glb \
  -o assets/hwangridan-streetfronts.glb -cc -vpf -vn 12 -kn -km
```

[店舗・学院をまとめて編集できるBlenderファイル](../../../models/hwangridan-streetfronts.blend)に8地点、個別の建具・看板メッシュ、材質と昼の空を収めました。慶州全体の原本 `models/gyeongju-world.blend` は変更していません。

## レンダーギャラリー

| Olivee・路地門とガラス窓 | No Words・緑の窓枠とタイル |
| --- | --- |
| ![黄緑の路地門と瓦屋根の昼のBlenderレンダー](../../renders/street-olivee.jpg) | ![太宗路のNo Words、緑の窓枠と白いタイルの昼のBlenderレンダー](../../renders/street-no-words.jpg) |

| 皇南住宅・漆喰壁と庭 | トゥコビ食堂・入口と電球 |
| --- | --- |
| ![白い漆喰、縦看板、砂利の庭の昼のBlenderレンダー](../../renders/street-hwangnam-jutaek.jpg) | ![赤い入口と電球メッシュの昼のBlenderレンダー](../../renders/street-hwangnam-toad.jpg) |
| ![皇南住宅の軒と座席、計算した星の見える夜のBlenderレンダー](../../renders/street-hwangnam-jutaek-night.jpg) | ![食堂の入口の奥に影が落ち、周囲に暖色の光が広がる夜のBlenderレンダー](../../renders/street-hwangnam-toad-night.jpg) |

| 皇南チョンドゥギ・赤い腰部と木材 | 慶州黄金十ウォンパン・黄色の看板と妻 |
| --- | --- |
| ![鮑石路の皇南チョンドゥギの写真を参照した近似モデル](../../renders/street-hwangnam-jjondeugi.jpg) | ![慶州黄金十ウォンパンの文字と硬貨の飾りを別々に作った昼のレンダー](../../renders/street-gyeongju-sipwonppang.jpg) |

![プレミアムダンス学院のBlenderレンダー：公式住所とOSMの建物輪郭を基準とし、未確認の2階の建具と看板は概念表示](../../renders/street-premium-dance-studio.jpg)
