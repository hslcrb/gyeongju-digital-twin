# 優先施設6か所を一つのBlenderファイルで編集

[原文](PRIORITY-LANDMARKS-BLENDER.ko.md) · [English](PRIORITY-LANDMARKS-BLENDER.en.md) · 日本語

[慶州の優先施設のBlender原本](../../models/gyeongju-priority-landmarks.blend)。6施設それぞれの編集用シーンを一つのファイルにまとめた。都市広域の全体やギャラリーの127モデルをすべて含むわけではない。

| 編集用シーン | メッシュオブジェクト数 | 個別開発記録 |
|---|---:|---|
| 慶州市庁舎 | 88 | [本館の保全と新館・別館・増築棟](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) |
| 大陵苑南西の石垣沿いの道 | 4 | [石・瓦と既存道路の接合](../places/downtown/DAEREUNGWON-STONEWALL.ko.md) |
| 慶州タワー・陰刻 | 49 | [貫通切り欠きとガラス](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) |
| 皇龍院中道タワー・陽刻 | 50 | [各層の軒と手すり](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) |
| 花郎展示館・地形との整合 | 26 | [四角いくぼみの補正](../transport/HWARANG-ROAD-GRADE.ko.md) |
| プレミアムダンス学院・東側外観 | 78 | [2024年の道路画像に基づく看板と3階](../places/civic/PREMIUM-DANCE-BUILDING.ko.md) |

Blender 4.3.2で保存し、新しいプロセスで開き直した。**6シーン、メッシュオブジェクト295個**で、外部リンクのシーン・コレクション・オブジェクト・メッシュ・マテリアル・画像はいずれも0。元のデータブロックをコピーし、シーン内のカメラと照明は維持した。現地寸法と推定の区別は各開発記録を参照。

```sh
blender -b --python scripts/combine-priority-landmarks.blender.py -- /path/to/new-landmarks.blend
```

[広域編集用原本](../../models/gyeongju-world.blend)は従来のまま。最新の個別造園・学校の接地・照明が広域ワールドへ自動で入ったとはみなさない。
