# 田村港入口の外側 · 低い露岩の開発記録

[原文](JEONCHON-OUTER-ROCK.ko.md) · [English](JEONCHON-OUTER-ROCK.en.md) · 日本語

既存田村港の北防波堤の外にある本土の岬で、港と地形の間に露出した自然岩の低い三つの塊と、同じ基盤の明るい表層だけをBlenderメッシュにした。「田村港の外側 · 露岩」は説明用の名称で、正式に命名された地点や通行できる道ではない。既存の田村龍窟、田村松林、港湾施設、航路、防波堤、波と水位は変更していない。

## 資料と位置

- 慶州市の[甘浦カクチキル・田村港](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742)、[龍窟から田村港方向の写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse22.jpg)、[展望台からの港の写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse23.jpg)は向かいの港と外側の低い岩・地形を示す。[市の別の田村港案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4731)は地理資料に限った。「田村港空撮」のキャプションで掲載された実際には洞窟の写真は、この狭い露岩の形状資料に使っていない。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。[本土海岸線 576373406](https://www.openstreetmap.org/way/576373406)、[田村港 5796008690](https://www.openstreetmap.org/node/5796008690)、[既存歩道 1504026473](https://www.openstreetmap.org/way/1504026473)、[北防波堤 1504026474](https://www.openstreetmap.org/way/1504026474)、[反対側の防波堤 1504026476](https://www.openstreetmap.org/way/1504026476)を区別した。
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225367–225369 / y103126–103128で海岸輪郭と明るい三つの領域を照合した。写真自体や周辺観光施設の複製ではない。局所形状は岩の基部が約68.11 m²、101.52 m²、71.77 m²、間と周囲の鉱物表層が約453.73 m²。既存の龍窟詳細モデル南端にも松林詳細地形北端にも重ならない。
- 2020年代の公開資料を参考にした外部の岩質表現。個別の割れ目や高さの実測、岩種分類、水上から見える岩礁、船舶運航、安全や立ち入りの案内ではない。

## 実装と保全

- 既存の地域Copernicus DSMに実際にレイキャストし、上面、くぼみ、地面に沿った側面、閉じた底を持つ三つの岩を作った。空撮で明るく見える基盤だけを2 cm台の薄い縁メッシュにして間をつなぎ、外周は既存の頂点色に接続した。既存地形や海を削る切り抜きはない。
- Blenderの周辺地形と元の東海平面は比較コレクションだけにあり、ウェブGLBには入らない。体積、隙間、わずかに不規則な石色は、地表シェーダーを上書きせず、インデックス付き物理メッシュと頂点色で表現した。写真はリポジトリ資産に含まない。
- 既存の `gampo-yonggul-exterior-city.glb`、`jeonchon-pine-grove-city.glb`、甘浦自然海岸地形、東海の波コードをそのまま使う。ビューアで追加した場所は「田村港の外側 · 露岩」と「田村港の外側 · 岩肌の近接」。海上移動、進入路、港の規則は変更していない。

## 再現と検証

`extract-jeonchon-rock.py` → `extract-jeonchon-rock-terrain.ts` → `build-jeonchon-rock.py` → `pack-jeonchon-rock.mts`。最小形状データは `data/jeonchon-outer-rock.odbl.json`、地点は `src/jeonchon-outer-rock-places.json`。

`JEONCHON_REGIONAL_ASSETS=assets node --test tests/jeonchon-outer-rock.test.mjs`：既存の実地域GLB、岩のレイ1,142本、縁667本。標本では岩の地上高が最大1.105 m（現地測量ではない）、既存表示の海との垂直距離が最小7.696 m、海岸線との水平距離が最小2.165 m、既存甘浦岩壁の切り抜きから最小3.645 m。縁は最大+0.02312 m、施設除外境界外まで最小0.747 m。新しい海面・防波堤・道路・アクセス線ノードがないこと、三つの三角形で閉じた体積、周辺既存資産と重ならないことも検証する。

実際のChromium本番ビルドでデスクトップ、390px、近接表示、広域復帰を確認した。龍窟と松林は各自のGLBを引き続き読み、追加GLBだけ意図的に欠落させても既存地域と東海はそのまま。元地形の青緑色頂点や甘浦詳細境界が残るため、実際の海面に岩を新たに浮かせたシーンではない。レイで地面が既存水面より高いことを確認した。証拠は実際のBlender Cycles 2枚とWebGL画像。

[第17回Blender編集原本](../../../models/gyeongju-night-facilities-17.blend) · [二つの幅の実Chromium画面](../../renders/jeonchon-rock-web-overview.jpg)。既存地形の標高色が青緑に見えても、三つの岩の接地は既存水面より最低7.696 m高い。
