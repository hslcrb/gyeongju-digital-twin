# 国立慶州博物館の公開外観：四つの展示館

[原文](GYEONGJU-MUSEUM-EXTERIOR.ko.md) · [English](GYEONGJU-MUSEUM-EXTERIOR.en.md) · 日本語

日精路186の既存マーカーに、**新羅歴史館・特別展示館・新羅美術館・月池館**の公開外観を追加した。[国立慶州博物館の公式施設案内と公開写真](https://gyeongju.museum.go.kr/kor/html/sub01/010401.html)を配置と各棟の比較に用いた。書庫、子ども博物館、収蔵庫、鐘閣、水墨堂などは別施設で、今回の対象には含まない。

| シーン | 公開根拠と作成した部材 |
| --- | --- |
| 新羅歴史館 | [OSM 477216516](https://www.openstreetmap.org/way/477216516)。広く浅い屋根、明るい基壇と柱列、奥に引っ込んだ上階の窓、階段と手すりのメッシュ。 |
| 特別展示館 | [OSM 477216519](https://www.openstreetmap.org/way/477216519)。低い石造の正面、屋根枠と瓦の谷、柱と出入口。 |
| 新羅美術館 | [OSM 477216515](https://www.openstreetmap.org/way/477216515)。石造外壁、等間隔の長方形の窓、瓦屋根と隣接する陸屋根部分。 |
| 月池館 | [OSM 477216518](https://www.openstreetmap.org/way/477216518)。暗色の組積外装、明るく長い軒と低い屋根。 |

OSMポリゴンの版、元データの範囲、SHA-256は[再現用データ](../../../data/gyeongju-museum-footprints.odbl.json)に記録した（© OpenStreetMap contributors、ODbL 1.0）。写真は形状の参考のみとし、フォトグラメトリや色テクスチャには転用していない。地図の輪郭から配置・軸・幅を得たが、屋根勾配、各棟と階段の高さ、壁・窓・裏側は実測に基づかない視覚的な近似である。公開外観以外の展示動線や内部設備は作っていない。

解像度の粗いDSMに平板を置くだけでは、展示館が地面に埋まったり広場の端に隙間ができたりする。そこで、ちょうど258 × 199 mの補正範囲の外周は既存DSMの高さを保ち、内側は四棟の基礎を一つの三角形メッシュで滑らかにつないだ。土と芝の比率は表示上の設定値。詳細モデルの読み込みに成功してから範囲内だけを差し替えるため、ほかの道路や地形は維持される。[編集用Blender](../../../models/gyeongju-museum-exterior.blend)と配信用GLBは分け、地理座標はルートに置いて、小さな柱や手すりがワールドスケールで量子化されるのを防いだ。

![公式施設図と照合して配置した四つの展示館のBlender俯瞰](../../renders/gyeongju-museum-campus.jpg)

![新羅歴史館の柱と階段を写した実際のBlender近接レンダー](../../renders/gyeongju-museum-historic.jpg)

![慶州市全体の地形とともに読み込んだ国立慶州博物館](../../renders/gyeongju-museum-browser.jpg)
