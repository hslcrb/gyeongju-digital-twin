# 慶州・槿花女子中学校：確認できた運動場の土の一部

[原文](GEUNHWA-EARTH-FIELD.ko.md) · [English](GEUNHWA-EARTH-FIELD.en.md) · 日本語

[慶州市の災害安全公開リスト](https://www.gyeongju.go.kr/rainfall/page.do?mnu_uid=2232)で、スンサム2ギル55に槿花女子中学校の運動場があることを確認しました。[Esri の公開航空画像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206111/450344)の隣接タイルを同じ座標系でつなぎ、北側に見える茶色の運動場の内側を読み取りました。露出した土に合う色ですが、実測した材質や工事時期は不明です。ピクセル位置と地図投影はデータに記録しました。元の航空画像や学校運営データは配布しません。

既存の本館は公開正面の共通敷地アンカーに基づき、実際の方位と寸法は概算です。航空画像で運動場に見える範囲をすべて表示すると、現行モデルの建物・前庭に**約1,458 m²**重なります。そこで重ならない北側の土色の内側、**約914 m²**だけを別の Blender メッシュで追加しました。運動場全体、外周線、トラック、ゴール、バスケットボールコート、通行経路は追加していません。

広域・局所地形、学校モデル、北東の道路など、実際の圧縮 GLB 9点を検証しました。既存の建物メッシュまで最短**7.72 m**、道路まで**46.35 m**で、どちらとの重なりも 0 m² です。シミュレーション内の値で、実際の施設境界やアクセス距離ではありません。

既存の連続地形三角形の17 mm上に沿わせ、縁は既存地形色になじませました。地形、学校、道路は変更していません。この区間の表示地形には約8.33 mの標高差があり、実際の運動場の平坦さや測量標高を再現したわけではありません。元データのハッシュが異なる場合や対応する連続地形が表示されない場合、追加面は表示しません。

![従来の槿花女子中学校と地形](../../renders/geunhwa-earth-field-before.jpg)
![同じ視点で確認した北側の土面の一部](../../renders/geunhwa-earth-field-after.jpg)

Cycles の比較は実際の元の三角形を使い、同じ視点で行いました。実際の圧縮 GLB は1メッシュ・297三角形で、テクスチャはありません。GLB の検査では3,200点を超えるレイサンプルで、既存の連続地形との間隔が13–21 mmであることを確認しました。

    python scripts/derive-geunhwa-earth-field.py data/geunhwa-earth-field.json
    node scripts/inspect-geunhwa-earth-field.ts assets out/geunhwa-yard-context.json
    BLENDER_VENDOR=/path/to/shapely blender -b --python-exit-code 1 -P scripts/build-geunhwa-earth-field.py -- data/geunhwa-earth-field.json out/geunhwa-yard-context.json out
    npx --no-install gltfpack -i out/geunhwa-earth-field-raw.glb -o assets/geunhwa-earth-field.glb -cc -kn -km -ke -vpf -vp 16 -vn 12 -vc 12
    node --test tests/geunhwa-earth-field.test.mts
