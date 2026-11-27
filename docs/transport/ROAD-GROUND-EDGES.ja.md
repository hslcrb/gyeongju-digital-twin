# 慶州東南部：道路の端部と地形の接続

既存の舗装面、車線、幅員と縦断勾配は維持した。実際の道路メッシュの端部から地表まで、砂利肩と法面の Blender メッシュを追加した。地方道945・904号と国道14号の168箇所で、合計3,694.919 mは端部の長さであり中心線の延長ではない。橋、トンネル、交差点、未確認の大規模な切土・盛土は対象外。12個の入力ハッシュが一致して登録され、実行時は対象の道路タイルがすべて揃う場合に表示する。限定 Chromium では正常表示と欠落時の既存道路維持を確認した。資料と再現方法は韓国語版を参照。

[Evidence and reproduction](ROAD-GROUND-EDGES.ko.md) · [Blender source](../../models/road-ground-edges.blend) · [GLB](../../assets/road-ground-edges.glb)

| Route | Before | After |
| --- | --- | --- |
| 945 | ![Before 945](../renders/road-ground-edges-945-before.jpg) | ![After 945](../renders/road-ground-edges-945-after.jpg) |
| 14 | ![Before 14](../renders/road-ground-edges-14-before.jpg) | ![After 14](../renders/road-ground-edges-14-after.jpg) |
| 904 | ![Before 904](../renders/road-ground-edges-904-before.jpg) | ![After 904](../renders/road-ground-edges-904-after.jpg) |
