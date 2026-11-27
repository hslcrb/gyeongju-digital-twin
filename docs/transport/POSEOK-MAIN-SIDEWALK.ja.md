# 皇理団キル・鮑石路本線の歩道と縁石

[한국어](POSEOK-MAIN-SIDEWALK.ko.md) · [English](POSEOK-MAIN-SIDEWALK.en.md) · [ドキュメント案内](../README.md)

鮑石路1089付近、西側歩道の**モデル上11.0 × 2.84 m**に、長方形ブロック744個、淡い石の縁石18個、低い排水帯を立体メッシュで追加した。既存の車道アスファルトと区画線は変更していない。[1068番ギルの不規則な舗装](POSEOK1068-PAVING.ja.md)とは別のモデルである。

- [2026年11月22日撮影の取材写真](https://m.ekn.kr/view.php?key=20261124028043812)に見える暗いブロック、淡い縁石、アスファルトを区別した。[1089番地の現地動画](https://www.youtube.com/watch?v=IWLwEGdhsm8)と[OSM 1000945164](https://www.openstreetmap.org/way/1000945164)で場所を照合した。元写真は転載していない。幅、細部、排水構造は近似値。
- [市の整備計画](https://gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=173817&step=258)では本線の歩道と路地の舗装が分けられている。写真の一側面を反対側や全区間には延長していない。
- 既存アスファルトの2三角形と4,551検査点で支持面と建物からの離隔を調べた。配信用ファイルは214,824バイト、4描画グループで画像テクスチャはない。

## 11.27★ 開発記録

最初の圧縮 GLB では量子化用の親ノードができ、見た目は正常でも歩行の高さが変わらなかった。そこで明示的に命名した簡略な支持面だけを歩行判定に登録した。歩道の上昇はモデル上0.105 m、車道は変化なしで、非表示にすると元の高さに戻ることを確認した。個々のブロックは衝突判定に含めず、元の道路と舗装の SHA-256 が一致するときだけ表示する。

| 変更前 | 変更後 |
| --- | --- |
| ![既存の鮑石路](../renders/poseok-main-sidewalk-before.jpg) | ![長方形のブロックと縁石](../renders/poseok-main-sidewalk-after.jpg) |

[低い視点から](../renders/poseok-main-sidewalk-close.jpg) · [ローカル Chromium](../renders/poseok-main-sidewalk-browser.jpg) · [Blender 原本](../../models/poseok-main-sidewalk.blend) · [配信用 GLB](../../assets/poseok-main-sidewalk.glb)

```mermaid
flowchart LR
 A["既存のアスファルト"] --- D["低い排水帯"] --- C["石の縁石"] --- P["歩道ブロック"]
 P -. "歩行判定は支持面のみ" .-> W["簡略化した支持面"]
```
