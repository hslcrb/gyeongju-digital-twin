# 鮑石路・瞻星路の交差点進入車線

[原文](POSEOK-LANE-MARKINGS.ko.md) · [English](POSEOK-LANE-MARKINGS.en.md) · 日本語

鮑石路と瞻星路の交差点は、慶州市全域の道路モデルの中から個別に点検した代表地点である。既存の集計では道路が21,152本、車線数タグがある可視区間が781か所、横断標示の根拠がある地点が30か所だった（`data/road-detail-metrics.json`）。今回は全域モデルを置き換えず、交差点の四つの進入路に沿って約60 mまで舗装上の車線標示を補強した。

![Blenderで確認した鮑石路と瞻星路の交差点](../renders/poseok-lane-markings.jpg)

- [OpenStreetMapの信号ノード436597965](https://www.openstreetmap.org/node/436597965)と、公開された舗装・車線タグを持つ四本の道路中心線を使用した。南側の鮑石路は2車線、北側は交差点に向かう一方通行の1車線と記録されている。瞻星路の両進入路にあるのはアスファルトのタグだけなので、対向交通を分ける中央線は現地確認ではなく近似値である。
- 白色の外側線8本、黄色の中央線3本、停止線4本を追加した。塗装の配置・形式はいずれも推定であり、現地測量の結果ではない。測量の裏付けがない横断歩道や方向矢印は追加していない。
- 道路標示は画像や一枚の平面ではなく、厚さ1 cmの編集可能なソリッドメッシュ。最終道路GLBの表面を基準に各頂点の高さを合わせた。アスファルト中央のモデル高さ76.020 mは、実際の標高ではなく**プロジェクト内の可視化座標**である。
- 根拠とモデルの断面：`data/poseok-lane-markings.json`。© OpenStreetMap contributors、[ODbL](https://www.openstreetmap.org/copyright)。

## 再現手順
```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b -P scripts/build-poseok-lanes.py -- \
  --survey data/road-streetscape.osm.odbl.json.gz \
  --base out/world-editable/road-network-central.glb \
  --out assets/poseok-lane-markings.glb --metrics data/poseok-lane-markings.json
node --test tests/poseok-lane-markings.test.mts
blender -b -P scripts/render-poseok-lanes.py -- \
  --editable out/world-editable --paint assets/poseok-lane-markings.glb \
  --metrics data/poseok-lane-markings.json --output docs/renders/poseok-lane-markings.jpg
```
