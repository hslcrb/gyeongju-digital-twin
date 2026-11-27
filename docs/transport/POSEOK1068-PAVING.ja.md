# 皇理団キル・鮑石路1068番ギルの舗装

[한국어](POSEOK1068-PAVING.ko.md) · [English](POSEOK1068-PAVING.en.md) · [ドキュメント案内](../README.md)

鮑石路1068番ギルの一部、**モデル上 18.0 × 3.99 m** に、890個の舗装ブロックを Blender の立体メッシュで制作した。鮑石路本線のアスファルトは変更していない。

![本線と路地の違い、舗装メッシュの断面](../renders/poseok1068-paving-layout.svg)

[慶州市の2022年7月4日付資料と現場写真](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=239731&step=258)を参照した。原画像の EXIF は7月1日、撮影位置は東経129.2101555度、北緯35.8363651度で、[OSM 912631944](https://www.openstreetmap.org/way/912631944)の近くにある。不揃いな濃色の模様、明るい目地と黄色の縁線は確認できるが、施工方法、寸法、区間全体、現在の状態までは判断できない。[市の整備計画](https://gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=173817&step=258)では700 mの本線と周辺路地は別の対象であり、[2026年11月22日の取材写真](https://m.ekn.kr/view.php?key=20261124028043812)に写る本線はアスファルトの車道、縁石、長方形の歩道ブロックに分かれている。参照画像自体は転載していない。

16列のブロックに面取りと頂点色を付けてバッチ化し、目地と線を含めて全体を4描画グループにまとめた。テクスチャなしの GLB は約504 KiB。既存の道路メッシュから4三角形を抽出し、7,421点で接地を確認。さらに配信用 GLB の全描画頂点が対象範囲に入り、道路面よりモデル上約8～34 mm 上にあることを検証する。5つの道路タイルが表示され、対象ファイルの SHA-256 が一致するときだけ舗装を表示する。歩行・飛行の当たり判定には既存路面を使う。

| 変更前 | 変更後 |
| --- | --- |
| ![既存路面](../renders/poseok1068-paving-before.jpg) | ![立体舗装を追加](../renders/poseok1068-paving-after.jpg) |

[低い視点のレンダー](../renders/poseok1068-paving-close.jpg) · [Blender原本](../../models/poseok1068-paving.blend) · [配信用GLB](../../assets/poseok1068-paving.glb) · [開発記録](../devlog/milestones/POSEOK1068-PAVING.ja.md)

[Chromium でのローカル実行画面](../renders/poseok1068-paving-browser.jpg)
