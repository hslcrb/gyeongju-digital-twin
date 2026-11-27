# 慶州駅外観：乾川邑のKTX駅

[原文](GYEONGJU-STATION-EXTERIOR.ko.md) · [English](GYEONGJU-STATION-EXTERIOR.en.md) · 日本語

慶州全体モデルで使っていた箱形の概念駅舎を置き換えました。対象は乾川邑の高速鉄道駅で、城東洞にある旧市街の慶州駅舎とは別です。[鉄道産業情報センター掲載のKORAIL案内](https://www.kric.go.kr/jsp/board/portal/sub01/railNewsDetail.jsp?p_id1=M01060101&p_id2=544597&p_id3=2023.12.28)によれば、新慶州駅は2023年12月28日に慶州駅へ改称されました。外観にも現在の「경주역 / Gyeongju Station」を使用しました。

![広場側から見た駅舎外観のBlender検証](../renders/gyeongju-station-exterior.jpg)

## 写真と地図で確認したこと

- [KORAILの2025年公開写真](https://korailstory.com/page/vol10/15.html)で駅名板、ガラスの格子面、広い階段、浅い瓦形の入口キャノピーを確認しました。行事用に仮設された造形物を恒久設備とはしていません。
- [POSCO A&Cの設計紹介](https://www.poscoanc.com/common/pdf/POSCO_BROCHURE_COMPLEX.pdf)と[2023年の駅名変更時の外観写真](https://www.fnnews.com/news/202312270740166808)により、上屋の反復する波形と稜線、下に見える三角形の鋼材、銀灰色の鉄骨、青緑のガラスを区別しました。屋根面、トラス、垂直・斜め支え、窓枠は写真テクスチャではなく別々の立体です。
- [OpenStreetMapの駅舎輪郭 way 175745978](https://www.openstreetmap.org/way/175745978)を使用しました。長軸約347 × 83 mの駅全体の外周で、ガラス玄関だけの範囲ではありません。北東の広場側と中央波形屋根・両翼の屋根の位置関係を[公開World Imagery航空画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)で照合しました。OSM座標 © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。元写真と航空画像は成果物に再掲載していません。

写真は形状の根拠であり、設計図や現在の実測ではありません。高さ、パネル間隔、屋根の反復数、側面と背面の材質、翼部の細部は近似です。各階内部、運用区域、ホーム内部は対象外です。

## 統合と検証

駅の中心は既存の「station」地点と一致し、ウェブ詳細アセットには独立した基準ノード `gyeongju-station-exterior-focus` を設けました。詳細モデルのロード成功時だけ従来の駅舎・屋根の概念表示を隠すため、失敗しても駅は消えません。Blender編集ファイル上の配置と、Three.jsローダーで読み込んだGLBの座標・メッシュを比較しました。

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-station-exterior.py -- \
  --repo . --source data/gyeongju-station-exterior.json \
  --terrain out/world-editable/gyeongju.glb --out out \
  --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/gyeongju-station-exterior.glb -o assets/gyeongju-station-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/gyeongju-station-exterior-metrics.json data/
node --test tests/gyeongju-station-exterior.test.mts
blender -b out/gyeongju-station-exterior.blend -P scripts/render-gyeongju-station-exterior.py -- \
  --metrics data/gyeongju-station-exterior-metrics.json --terrain out/world-editable/gyeongju.glb \
  --out docs/renders/gyeongju-station-exterior.jpg
```
