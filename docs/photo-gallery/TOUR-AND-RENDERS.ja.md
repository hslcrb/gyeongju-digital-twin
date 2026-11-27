# シーンの記録とBlenderレンダー

[原文](TOUR-AND-RENDERS.ko.md) · [English](TOUR-AND-RENDERS.en.md) · 日本語

[初めての方はREADME](../../README.md) · [ドキュメント一覧](../README.md)。以前のREADMEにあったテーマ別の説明とレンダーを保存したアーカイブです。

| 慶州市全域 | 皇理団キル・大陵苑 | 慶州料金所 |
| --- | --- | --- |
| ![慶州市全域のBlender俯瞰](../renders/gyeongju-overview.jpg) | ![皇理団キルのBlender俯瞰](../renders/gyeongju-hwangridan.jpg) | ![慶州料金所のBlender俯瞰](../renders/gyeongju-toll.jpg) |

- [夜間作業で追加・改善した101か所・区間](NIGHT-LOCATION-INDEX-20261127.ko.md)
- [詳しい開発記録](../devlog/DEVLOG.ko.md) · [GPUインスタンシングの検証・前後比較レンダー](../engineering/GPU-INSTANCING-PAIRED-FOREST.ko.md) · [作業計画](../devlog/milestones/PLAN.ko.md) · [出典と再生成](../data/SOURCES.ko.md)
- [施設の昼夜ギャラリー：127モデル・区間、254枚](FACILITY-DAY-NIGHT-GALLERY.ko.md) · [建物・集合住宅の照合資料](../data/GYEONGJU-BUILDINGS-COVERAGE.ko.md)
- 最新の最適化チェック：[森林インスタンスと建物の干渉](../engineering/FOREST-GPU-CLEARANCE.ko.md) · [自由飛行と外壁・急斜面](../engineering/FLIGHT-CLEARANCE.ko.md) · [場所の読み込みとRustの検討](../engineering/WORLD-STREAM-AND-RUST.ko.md)
- 高速国道1・20・65号：[立体路面・路面標示・ガードレールの検証](../transport/EXPRESSWAY-FURNITURE.ko.md) · 慶州市庁：[公営駐車場・広場・筆文字](../places/civic/GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md)
- **歩行 G／自由飛行 F**：[PC・モバイルの操作と歩行を除外する条件](../guide/WALK-AND-FLIGHT.ko.md) · [Blenderの草メッシュと足元の反応](../engineering/WALK-GRASS.ko.md)
- [ワールド構成・アルゴリズム・建物候補の検証](../engineering/WORLD-ARCHITECTURE-AND-REVIEW.ko.md) · [地区別の建物照合一覧](../data/building-review-by-district.json)
- 最新の前後比較レンダーとBlender原本：[東宮と月池の瓦](../places/heritage/DONGGUNG-WOLJI.ko.md) · [思い出のタルトンネ](../places/downtown/DALDONGNAE-EXTERIOR.ko.md) · [現慶州駅・慶州料金所](../transport/GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md) · [東海線の老谷橋](../transport/NOGOK-RAIL-BRIDGE.ko.md) · [普門湖の水面・カメラ](../places/bomun/BOMUN-WATER.ko.md)
- 皇理団キル・外東の新しい外観：[スカンクワークス](../places/downtown/SKUNKWORKS-HANOK-CAFE.ko.md) · [カフェ・ヌンと皇南湯](../places/downtown/CAFE-NEUNG-FRONTAGE.ko.md) · [データに基づく外東の建物外形](../places/civic/OEDONG-SEONGU-ENVELOPE.ko.md)
- [実装場所のリクエスト・意見／Issues](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose) · 貢献ガイド：[韓国語](../../CONTRIBUTING.md)／[英語](../../CONTRIBUTING.en.md) · 開発記録：[韓国語](../devlog/DEVLOG.ko.md)／[英語](../devlog/DEVLOG.en.md)

[![慶州バードパーク外観モデルの夜景レンダー](../renders/facility-portraits/gyeongju-birdpark-exterior-city-night.jpg)](FACILITY-DAY-NIGHT-GALLERY.ko.md)

| 慶州市庁の新館・別館 | 普門の2つの塔 | 皇理団キルの街路景観 |
| --- | --- | --- |
| [庁舎群の前後比較レンダー](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) | [陰刻と陽刻の2つの塔](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) | [鮑石路1050番キルのポケットパーク](../places/downtown/HWANGRIDAN-POCKET-STREETSCAPE.ko.md) |

- [勤和女子中学校の地形の前後比較](../places/civic/GEUNHWA-GRADE.ko.md) · [自由飛行の衝突検証](../engineering/FREE-FLIGHT-SOLID-COLLISION.ko.md) · [オプションのAA設計と実測](../engineering/SPATIAL-AA.ko.md)。既定はMSAAで、エッジを補強するにはURLに?aa=edgeを付けます。
- [優先施設6か所をまとめた編集用Blenderファイル](../../models/gyeongju-priority-landmarks.blend) · [再オープンの検証とシーン索引](../engineering/PRIORITY-LANDMARKS-BLENDER.ko.md)
- 広域編集用の基準原本：[慶州市の単一ワールド](../../models/gyeongju-world.blend)。最新の個別パッチは各モデル・開発記録を参照してください。
- `npm ci && npm test && npm run build`の後、`npm run dev`でローカル表示できます。実行時に別の地図サーバーや外部のフォント・地図APIは使いません。
- 運用アドレスは`twin.gyeongju.rhee.life`です。一般公開ではなく、Cloudflare Accessでアクセスを制限しています。

対象範囲：市全域の標高・境界、公開OSMスナップショットの対象道路すべてと主要鉄道、皇理団キル周辺の建物外形、一部の代表施設の概念モデルと位置。実在する建物や内部を網羅的に再現したものでも、測量・交通案内・施設の運営情報・実際の屋根や標識、道路幅の実測でもありません。

- 教育施設の外観：[勤和女子中学校本館のBlender原本、静止画、検証記録](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md)。

- 一つの座標系で探索：[連続シーンの合成・再生成・編集用Blenderコマンド](../engineering/CONTINUOUS-WORLD.ko.md)。

- 追加資料：[慶州市のOSM道路・車線・照明とBlender原本](../transport/ROADS.ko.md) · [皇理団キルの外観とプレミアムダンス学院](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md) · [慶州の予報・マジックアワー・96種のBlenderの空](../engineering/GYEONGJU-SKY-ATLAS.ko.md) · [道路名標識・信号機・舗装メッシュ](../transport/ROAD-STREETSCAPE.ko.md) · [慶州市の衛星データに基づく森林と204の峰](../engineering/GYEONGJU-FORESTS.ko.md) · [慶州ワールド・ドラケンとムグンファ号乗車](../places/bomun/GYEONGJU-WORLD.ko.md)。

- ドラケンの乗り場では**ムグンファ号／KTX-山川**を選べます。[山川の編成とBlenderシーンの追加方法](../devlog/DEVLOG.ko.md#2026-11-26--드라켄에-ktx-산천-편성-추가)。


## Blenderレンダー

| 皇理団キルのオリーブ・昼 | 皇南トゥッコビ食堂・夜 |
| --- | --- |
| [![オリーブの路地門の実際のBlenderレンダー](../renders/street-olivee.jpg)](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md#렌더-갤러리) | [![赤い電球が灯る入口の実際のBlender夜景レンダー](../renders/street-hwangnam-toad-night.jpg)](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md#렌더-갤러리) |

[![晴天・マジックアワー各12種の実際のBlender比較](../renders/sky-atlas-clear-golden.jpg)](../engineering/GYEONGJU-SKY-ATLAS.ko.md#보고용-렌더-모아보기)

[鮑石路・瞻星路の交差点と道路名標識のレンダー](../transport/ROAD-STREETSCAPE.ko.md) · [開発記録全文](../devlog/DEVLOG.ko.md)

[![既存DSMで吐含山西斜面の連続する森林を描いたBlender検証画像](../renders/gyeongju-woodland-v2-cycles.jpg)](../engineering/GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)

[森林の連続性・車線・甘浦の波・自由飛行の第2回レンダーと解説](../engineering/GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)

[![仏国寺前面の石垣、大雄殿・極楽殿と上段の堂宇のBlender俯瞰](../renders/bulguksa-overview.jpg)](../places/heritage/BULGUKSA.ko.md)

[仏国寺の俯瞰を開く](https://twin.gyeongju.rhee.life/?place=bulguksa) · [大雄殿と2基の石塔](https://twin.gyeongju.rhee.life/?place=bulguksa-court) · [仏国寺の資料・検証レンダー](../places/heritage/BULGUKSA.ko.md) · [仏国寺の編集用Blender](../../models/bulguksa.blend)

[![吐含山の成木の樹冠と低い植生を区別したBlender検証レンダー](../renders/gyeongju-forest-tall-toham.jpg)](../engineering/GYEONGJU-FORESTS.ko.md)
[![甘浦の地図記号の除去と実際の道路を比較したChromium検証画面](../renders/gampo-road-mesh-compare.jpg)](../transport/GAMPO-ROAD-MESH.ko.md)


### 甘浦の自然、第2版の仏国寺、葉メッシュの森林

[行政境界を表示](https://twin.gyeongju.rhee.life/?boundary=1&light=day) · [五柳コアラ海水浴場](https://twin.gyeongju.rhee.life/?place=gampo-oryu-beach&light=day) · [全村の松林](https://twin.gyeongju.rhee.life/?place=gampo-jeonchon-beach&light=day) · [羅井の細砂浜](https://twin.gyeongju.rhee.life/?place=gampo-najeong-beach&light=day) · [今回の編集用Blenderファイル](../../models/gyeongju-nature-edition.blend)

[![重なりと材質を再検証した仏国寺](../renders/bulguksa-twin-pagodas-v2.jpg)](../places/heritage/BULGUKSA.ko.md)
[![Blenderで検証した甘浦・全村の松林と海岸](../renders/gampo-nature-jeonchon.jpg)](../places/coast/GAMPO-NATURE.ko.md)
[![実際の葉のシルエット検証](../renders/gyeongju-forest-leaf-sheet.jpg)](../engineering/GYEONGJU-FORESTS.ko.md)

### 慶州市の高速道路と料金所

[京釜高速道路の慶州IC](https://twin.gyeongju.rhee.life/?place=expressway-gyeongju&light=day) · [東海高速道路の東慶州IC](https://twin.gyeongju.rhee.life/?place=expressway-donggyeongju&light=day) · [北部の大邱浦項高速道路](https://twin.gyeongju.rhee.life/?place=expressway-daegupo-north&light=day) · [慶州料金所](https://twin.gyeongju.rhee.life/?place=toll&light=day)

[高速道路の地図根拠とレンダー](../transport/GYEONGJU-EXPRESSWAYS.ko.md) · [4つの料金所の写真・地図・Blender原本](../transport/GYEONGJU-TOLLS.ko.md) · [同一画面での最適化比較](../engineering/STATIC-GLB-OPTIMIZATION.ko.md)

[![4つのICの実際のBlenderメッシュ比較](../renders/gyeongju-express-interchanges.jpg)](../transport/GYEONGJU-EXPRESSWAYS.ko.md)
[![慶州料金所の開通資料に基づく外観のBlenderレンダー](../renders/toll-exterior.jpg)](../transport/GYEONGJU-TOLLS.ko.md)

### 夜間作業での主要施設の改善

[夜間制作のBlenderデータを1ファイルで開く方法](../engineering/NIGHT-BLENDER-MASTER.ko.md)

[皇城小学校本館](../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md) · [仏国幼稚園](../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · [プレミアムダンス学院の建物](../places/civic/PREMIUM-DANCE-BUILDING.ko.md) · [国立慶州博物館](../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md) · [新羅大鐘の鐘閣](../places/heritage/SILLA-GREAT-BELL.ko.md) · [甘浦の砕波の改善](../places/coast/GAMPO-BREAKERS.ko.md)

[夜間作業の進捗と検証](../devlog/milestones/NIGHT-PROGRESS-20261127.ko.md) · [第1回の編集用Blender](../../models/gyeongju-night-facilities-01.blend)

[![新羅大鐘・鐘閣のBlender外観](../renders/silla-great-bell-exterior.jpg)](../places/heritage/SILLA-GREAT-BELL.ko.md)
[![Blenderで見た国立慶州博物館の外観](../renders/gyeongju-museum-campus.jpg)](../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md)

[現慶州駅の外観](../transport/GYEONGJU-STATION-EXTERIOR.ko.md) · [東宮と月池](../places/heritage/DONGGUNG-WOLJI.ko.md) · [芬皇寺の模塼石塔](../places/heritage/BUNHWANGSA.ko.md) · [慶州中央市場北側](../places/downtown/GYEONGJU-CENTRAL-MARKET.ko.md) · [鶏林の林間道](../places/downtown/GYERIM-WOODLAND.ko.md) · [第2回の編集用Blender](../../models/gyeongju-night-facilities-02.blend)

| 東宮と月池・Blender Cycles | 現慶州駅・Blender Cycles |
| --- | --- |
| [![月池の水面から見た復元楼閣](../renders/donggung-wolji-across-pond.jpg)](../places/heritage/DONGGUNG-WOLJI.ko.md) | [![慶州駅のガラス正面と波形屋根](../renders/gyeongju-station-exterior.jpg)](../transport/GYEONGJU-STATION-EXTERIOR.ko.md) |

[大陵苑の墳丘と見学路](../places/downtown/DAEREUNGWON-EXTERIOR.ko.md) · [石窟庵の保護施設](../places/heritage/SEOKGURAM-EXTERIOR.ko.md) · [良洞村の観稼亭](../places/heritage/YANGDONG-GWANGAJEONG.ko.md) · [甘浦港南防波堤灯台](../places/coast/GAMPO-SOUTH-BREAKWATER.ko.md) · [文武大王陵の大王岩](../places/coast/MUNMU-DAEWANGAM.ko.md) · [第3回の編集用Blender](../../models/gyeongju-night-facilities-03.blend)

| 大陵苑・Blender Cycles | 文武大王陵の大王岩・Blender Cycles |
| --- | --- |
| [![大陵苑の散策路と墳丘](../renders/daereungwon-exterior.jpg)](../places/downtown/DAEREUNGWON-EXTERIOR.ko.md) | [![大王岩の周囲の岩礁と波](../renders/munmu-daewangam.jpg)](../places/coast/MUNMU-DAEWANGAM.ko.md) |

[慶州芸術の殿堂](../places/civic/GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) · [慶州市庁本館](../places/civic/GYEONGJU-CITYHALL-EXTERIOR.ko.md) · [花郎村の花郎展示館](../places/civic/HWARANG-VILLAGE-HALL.ko.md) · [感恩寺跡の2基の石塔](../places/coast/GAMEUNSA-PAGODAS.ko.md) · [全村の竜窟](../places/coast/GAMPO-YONGGUL.ko.md) · [第4回の編集用Blender](../../models/gyeongju-night-facilities-04.blend)

| 慶州芸術の殿堂・Blender Cycles | 全村の蛇竜窟・Blender Cycles |
| --- | --- |
| [![曲面屋根と噴水の前庭](../renders/gyeongju-arts-center-exterior.jpg)](../places/civic/GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) | [![海から見える蛇竜窟の公開外部岩盤](../renders/gampo-yonggul-saryong.jpg)](../places/coast/GAMPO-YONGGUL.ko.md) |

[慶州文化館1918・旧市街駅](../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md) · [慶州市民運動場](../places/civic/GYEONGJU-CIVIC-STADIUM-EXTERIOR.ko.md) · [路東里の鳳凰台](../places/downtown/BONGHWANGDAE-EXTERIOR.ko.md) · [陽南の扇形柱状節理](../places/coast/YANGNAM-COLUMNAR-FAN.ko.md) · [第5回Blender原本](../../models/gyeongju-night-facilities-05.blend) · [地形合成のCPU検証](../engineering/WORLD-COMPOSITION-PERF.ko.md)

| 旧市街の慶州駅・Blender Cycles | 陽南の柱状節理・Blender Cycles |
| --- | --- |
| [![一般公開の文化館となった旧駅舎と芝生広場](../renders/old-gyeongju-station-exterior.jpg)](../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md) | [![多角形の露頭が接する陽南の海岸](../renders/yangnam-columnar-fan-cross-sections.jpg)](../places/coast/YANGNAM-COLUMNAR-FAN.ko.md) |

[ムルノウル橋](../places/bomun/BOMUN-MULNEOUL.ko.md) · [慶州東宮園植物園](../places/bomun/BOMUN-DONGGUNGWON-EXTERIOR.ko.md) · [普門湖水上公演場](../places/bomun/BOMUN-STAGE-EXTERIOR.ko.md) · [普門亭](../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md) · [慶州タワー](../places/bomun/GYEONGJU-TOWER.ko.md) · [第6回編集用Blender原本](../../models/gyeongju-night-facilities-06.blend) · [普門亭の秋を含む全編集版](../../models/night06-full/README.md)

| 春の普門亭・Blender Cycles | ムルノウル橋デッキ・Blender Cycles |
| --- | --- |
| [![普門亭の池に届く桜の枝と八角亭](../renders/bomun-pavilion-exterior-spring.jpg)](../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md) | [![曲線の木製デッキ、白いアーチと青緑のガラス手すり](../renders/bomun-mulneoul-deck.jpg)](../places/bomun/BOMUN-MULNEOUL.ko.md) |

[率居美術館](../places/bomun/SOLGEO-MUSEUM-EXTERIOR.ko.md) · [皇龍寺歴史文化館](../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md) · [東部史跡地区の花園](../places/downtown/EAST-HISTORIC-GARDEN.ko.md) · [月城石氷庫](../places/heritage/WOLSEONG-SEOKBINGGO.ko.md) · [第7回Blender原本](../../models/gyeongju-night-facilities-07.blend) · [夜間作業を1ファイルで開く](../engineering/NIGHT-BLENDER-MASTER.ko.md)

| 皇龍寺歴史文化館・Blender Cycles | 東部史跡地区の春の花・Blender Cycles |
| --- | --- |
| [![低い韓屋の軒と青緑のガラス外装](../renders/hwangnyong-history-center-overview.jpg)](../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md) | [![花びらメッシュと曲線の散策路のある春の庭](../renders/east-historic-garden-north.jpg)](../places/downtown/EAST-HISTORIC-GARDEN.ko.md) |

[松臺末の旧・新灯台](../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) · [五柳コアラ海水浴場のクロマツ](../places/coast/ORYU-PINE-STRIPS.ko.md) · [校村の崔氏宗家](../places/downtown/GYOCHON-CHOI-EXTERIOR.ko.md) · [慶州五陵](../places/heritage/OREUNG-EXTERIOR.ko.md) · [第8回Blender原本](../../models/night08-full/README.md) · [テクスチャ付き都市の編集版](../engineering/BLENDER-TEXTURED-WORLD.ko.md)

| 松臺末の2つの灯台・Blender Cycles | 五柳コアラ海水浴場のクロマツ・Blender Cycles |
| --- | --- |
| [![松臺末の白い円筒形灯台と三層石塔形灯台](../renders/songdaemal-lighthouse-towers.jpg)](../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) | [![五柳コアラ海水浴場の背後にずれて並ぶ2つの松林](../renders/oryu-pine-canopy.jpg)](../places/coast/ORYU-PINE-STRIPS.ko.md) |

[皇龍寺跡の現存礎石](../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md) · [羅井の乾いた砂と短い草](../places/coast/NAJEONG-SAND-FRINGE.ko.md) · [皇城公園の松林と分岐路](../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md) · [慶州高速・市外バスターミナル](../transport/GYEONGJU-BUS-TERMINALS-EXTERIOR.ko.md) · [第9回Blender原本](../../models/gyeongju-night-facilities-09.blend)

| 皇龍寺跡・低く残る礎石 | 皇城公園・既存の松林 |
| --- | --- |
| [![現存する木塔跡・中金堂跡外部のCyclesレンダー](../renders/hwangnyong-ruins-layout.jpg)](../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md) | [![皇城公園の林と道のCyclesレンダー](../renders/hwangseong-park-overview.jpg)](../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md) |

[慶州統一殿](../places/heritage/TONGILJEON-EXTERIOR.ko.md) · [慶州和白コンベンションセンター](../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md) · [甘浦公設市場](../places/coast/GAMPO-PUBLIC-MARKET.ko.md) · [西川・興武公園の正面](../places/downtown/SEOCHEON-LEFT-BANK.ko.md) · [第10回Blender原本](../../models/gyeongju-night-facilities-10.blend)

| 統一殿・中央階段と回廊 | HICO・非対称の屋根と正面の金属フィン |
| --- | --- |
| [![統一殿正面の実際のCyclesレンダー](../renders/tongiljeon-facade.jpg)](../places/heritage/TONGILJEON-EXTERIOR.ko.md) | [![慶州和白コンベンションセンターの実際のCyclesレンダー](../renders/gyeongju-hico-exterior-overview.jpg)](../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md) |

[慶州邑城の向日門・東城壁](../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md) · [慶州市立図書館本館](../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) · [全村松林海岸のクロマツ](../places/coast/JEONCHON-PINE-GROVE.ko.md) · [西川南部の実際の接続](../places/downtown/SEOCHEON-SOUTH-CORRIDOR.ko.md) · [第11回Blender原本](../../models/night11-full/README.md)

| 向日門・外部のCycles | 慶州市立図書館・本館のCycles |
| --- | --- |
| [![復元された向日門と石垣](../renders/gyeongju-eupseong-hyangilmun.jpg)](../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md) | [![現存図書館の3つの瓦屋根と石基壇](../renders/gyeongju-city-library-exterior-facade.jpg)](../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) |

[羅原里五層石塔](../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md) · [現慶州郵便局の外観](../places/civic/GYEONGJU-POST-OFFICE-EXTERIOR.ko.md) · [拝洞三陵と松林](../places/heritage/SAMNEUNG-EXTERIOR.ko.md) · [利見亭と大王岩の眺望](../places/coast/IGYEONDAE-PAVILION.ko.md) · [第12回Blender原本](../../models/gyeongju-night-facilities-12.blend)

| 羅原里五層石塔・実際のCycles | 利見亭越しの大王岩・実際のCycles |
| --- | --- |
| [![羅原里五層石塔の二重基壇と5層の屋蓋石](../renders/nawon-five-story-pagoda-face.jpg)](../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md) | [![利見亭の柱の間から見た大王岩](../renders/igyeondae-pavilion-vista.jpg)](../places/coast/IGYEONDAE-PAVILION.ko.md) |

### 夜間第13回・王陵、普門湖西岸、皇龍院と金丈台

[太宗武烈王陵と碑閣](../places/heritage/MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md) · [普門湖西岸の遊歩道と林](../places/bomun/BOMUN-WEST-LAKESIDE.ko.md) · [皇龍院中道タワー](../places/bomun/GYEONGJU-JUNGDO-TOWER-EXTERIOR.ko.md) · [金丈台の外観と眺望](../places/heritage/GEUMJANGDAE-PAVILION.ko.md) · [第13回Blender原本](../../models/gyeongju-night-facilities-13.blend)

| 中道タワー・Blender Cycles | 普門湖西岸・実際のChromium |
| --- | --- |
| ![皇龍院中道タワー](../renders/gyeongju-jungdo-tower-exterior-public-angle.jpg) | ![実際のWebGLで見た普門湖西岸の道](../renders/bomun-woodland-browser-desktop.jpg) |

### 夜間第14回・奉吉大王岩海水浴場、崇徳殿、新羅歴史科学館と徐羅伐文化会館

[奉吉の乾いた砂と砂利](../places/coast/BONGGIL-LANDWARD-SANDSCAPE.ko.md) · [五陵隣の崇徳殿本殿](../places/heritage/GYEONGJU-SUNGDEOKJEON-EXTERIOR.ko.md) · [新羅歴史科学館正面](../places/civic/SILLA-SCIENCE-MUSEUM.ko.md) · [徐羅伐文化会館の外観](../places/civic/SORABOL-CULTURAL-HALL-EXTERIOR.ko.md) · [第14回Blender原本](../../models/gyeongju-night-facilities-14.blend) · [シーンだけを見る](../guide/QUIET-VIEW.ko.md)

| 崇徳殿本殿・Blender Cycles | 新羅歴史科学館の石造立面・Blender Cycles |
| --- | --- |
| ![崇徳殿本殿の全景](../renders/gyeongju-sungdeokjeon-exterior-overview.jpg) | ![新羅歴史科学館の公開正面](../renders/silla-science-museum-facade.jpg) |

### 夜間第15回・慶州郷校、観城松林海岸、玉山書院と皇南洞庁舎

[慶州郷校大成殿](../places/heritage/HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md) · [観城松林海岸の砂とクロマツ](../places/coast/GWANSEONG-PINE-EDGE.ko.md) · [玉山書院の亦楽門・無辺楼](../places/heritage/GYEONGJU-OKSAN-SEOWON-EXTERIOR.ko.md) · [皇南洞行政福祉センター](../places/downtown/HWANGNAM-CIVIC.ko.md) · [第15回Blender原本](../../models/gyeongju-night-facilities-15.blend)

| 観城松林海岸・Blender Cycles | 慶州郷校大成殿・実際のビューアー |
| --- | --- |
| ![観城松林海岸の砂とクロマツ](../renders/gwanseong-cycles-overview.jpg) | ![大成殿と現存する市街地](../renders/hyanggyo-daeseongjeon-browser.jpg) |

### 夜間第16回・下西津里海岸、北城路の学習家族館、獐項里と金庾信墓

[下西津里海岸の乾いた丸石帯](../places/coast/HASEO-JINRI-SHINGLE.ko.md) · [慶州市生涯学習家族館本館](../places/civic/LIFELONG-FAMILY-CENTER.ko.md) · [獐項里寺跡の西五層石塔](../places/coast/JANGHANG-WEST-PAGODA.ko.md) · [金庾信墓の外観と護石](../places/heritage/KIM-YUSIN-TOMB-EXTERIOR.ko.md) · [第16回Blender原本](../../models/gyeongju-night-facilities-16.blend) · [慶州ワールドと編集原本を1ファイルに](../engineering/NIGHT-BLENDER-MASTER.ko.md)

| 乾いた丸石の詳細・Blender Cycles | 北城路の本館・実際のビューアー |
| --- | --- |
| ![下西津里海岸の2つのレンダー](../renders/haseo-jinri-cycles-overview.jpg) | ![慶州市生涯学習家族館本館](../renders/gyeongju-lifelong-family-browser.jpg) |

### 夜間第17回・千軍洞の石塔、城東市場、バードパーク、全村港の外側

[千軍洞の東西三層石塔](../places/bomun/CHEONGUN-PAGODAS.ko.md) · [城東市場西側の北向き入口](../places/downtown/SEONGDONG-MARKET-ENTRANCE.ko.md) · [バードパークの公開外皮](../places/bomun/BIRD-PARK-EXTERIOR.ko.md) · [全村港外側の岩盤](../places/coast/JEONCHON-OUTER-ROCK.ko.md) · [第17回Blender原本](../../models/gyeongju-night-facilities-17.blend)

| 東西三層石塔・Cycles | 城東市場西側の北向きアーチ・Cycles |
| --- | --- |
| ![千軍洞の東西2基の石塔](../renders/cheongun-pagodas-pair.jpg) | ![城東市場の実物表示に合わせたアーチ](../renders/seongdong-market-front.jpg) |

### 夜間第18回・茸長寺谷、皇南パン本店、東国大WISE、普門湖北岸

[南山茸長寺谷三層石塔](../places/heritage/YONGJANG-PAGODA.ko.md) · [太宗路の皇南パン本店](../places/downtown/HWANGNAM-BREAD-MAIN-EXTERIOR.ko.md) · [東国大WISE100周年記念館](../places/civic/WISE-CENTENNIAL.ko.md) · [普門湖北岸の植生](../places/bomun/BOMUN-NORTH-VERGE.ko.md) · [第18回の編集用Blender原本](../../models/gyeongju-night-facilities-18.blend)

| 茸長寺谷の岩盤上に立つ石塔・Cycles | 皇南パン本店の現在の前棟・Cycles |
| --- | --- |
| ![茸長寺谷の外観](../renders/yongjang-pagoda-outcrop.jpg) | ![皇南パンの現存外装と看板](../renders/hwangnam-bread-public-front.jpg) |

### 夜間第19回・香壇の大門、皇南サンド、国民体育センター、普門湖北岸

[良洞・香壇の外大門](../places/heritage/HYANGDAN-GATE.ko.md) · [皇南サンドの公開正面](../places/downtown/HWANGNAM-SAND-STOREFRONT.ko.md) · [慶州国民体育センター](../places/civic/SPORTS-CENTER-EXTERIOR.ko.md) · [普門湖の元の水面の位置合わせ前後](../places/bomun/BOMUN-NORTH-SHORE.ko.md) · [Threeのキャッシュ比較](../engineering/VIEWER-CHUNK-CACHE.ko.md) · [第19回Blender原本](../../models/gyeongju-night-facilities-19.blend)

| 普門湖北岸の元の水面・実際のWebGL前後比較 | 皇南サンドの現在の正面・Blender Cycles |
| --- | --- |
| ![既存水面が地域DEMで隠れる状況と継ぎ目補正](../renders/bomun-north-shore-browser-comparison.jpg) | ![鮑石路1074-2の赤れんがの正面](../renders/hwangnam-sand-public-front.jpg) |

[元聖王陵](../places/heritage/WONSEONG-TOMB.ko.md) · [忠孝・松花図書館](../places/civic/SONGHWA-LIBRARY.ko.md) · [鮑石路のリョミ](../places/downtown/RYOMI-HANOK-FRONT.ko.md) · [尺沙北側の岩盤](../places/coast/CHEOKSA-NORTH-ROCK.ko.md) · [第20回Blender原本](../../models/gyeongju-night-facilities-20.blend)

[山内面行政福祉センター](../places/civic/SANNAE-OFFICE.ko.md) · [外東公設市場](../places/civic/OEDONG-MARKET.ko.md) · [皇理団キルのカフェ・ミシル](../places/downtown/MISIL-CAFE-FRONTAGE.ko.md) · [甘浦港ヨンオルム広場](../places/coast/GAMPO-YONGOREUM-PLAZA.ko.md) · [第21回Blender原本](../../models/gyeongju-night-facilities-21.blend)

[安康の北慶州行政福祉センター](../places/civic/ANGANG-OFFICE.ko.md) · [下西里の陽南面住民会館](../places/coast/YANGNAM-RESIDENTS-HALL.ko.md) · [大陵苑脇の文化文具の路地](../places/downtown/MUNHWA-STATIONERY-FRONTAGE.ko.md) · [花郎の丘の実際の樹冠](../places/civic/DANSEOK-HILL-WOOD.ko.md) · [第22回Blender原本](../../models/gyeongju-night-facilities-22.blend)

[甘浦邑行政福祉センター](../places/coast/GAMPO-OFFICE.ko.md) · [羅井キャンプ場案内所](../places/coast/NAJEONG-CAMP-INFO.ko.md) · [バラダの公開外観](../places/coast/GAMPO-BARADA-FRONTAGE.ko.md) · [北川の初夏の斜面](../places/downtown/BUKCHEON-FLOWER-VERGE.ko.md) · [第23回Blender原本](../../models/gyeongju-night-facilities-23.blend)

[勤和女子中学校で確認した白いV字部材](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md) · [仏国寺の地表継ぎ目比較](../places/heritage/BULGUKSA-TERRAIN-SEAM.ko.md) · [皇南チョンドゥギの立体看板](../places/downtown/HWANGNAM-JJONDEUGI-SIGN.ko.md) · [航空写真で確認した江辺路の路面標示](../transport/TERMINAL-GANGBYEON-CROSSING.ko.md) · [第24回Blender原本](../../models/gyeongju-night-facilities-24.blend)

### 仏国幼稚園南西側の窓、ウヤン美術館、鳥項山の景観林

![普門にあるウヤン美術館の公開外皮](../renders/wooyang-museum-front-cycles.jpg)

[仏国幼稚園南西側の原本](../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · [川北コミュニティセンター前の道路照合](../places/civic/CHEONBUK-COMMUNITY.ko.md) · [ウヤン美術館の石と金属屋根](../places/bomun/WOOYANG-MUSEUM-EXTERIOR.ko.md) · [鳥項山の同じ根元と一枚ずつの葉](../places/heritage/TOHAM-WOODY-SLOPE.ko.md) · [第25回Blender](../../models/gyeongju-night-facilities-25.blend)

[慶州の予報によって異なる同じ夜の空](../engineering/GYEONGJU-SKY-ATLAS.ko.md#같은-밤의-안개비눈을-구분하기) · [実際の比較用Blender](../../models/gyeongju-night-optical-lab.blend)

**学校・学院・甘浦を一度に：** [皇城小学校・仏国幼稚園・プレミアムダンス学院・甘浦のBlender](../../models/gyeongju-schools-gampo.blend) · [都市と全制作原本を1ファイルに統合](../engineering/NIGHT-BLENDER-MASTER.ko.md)
