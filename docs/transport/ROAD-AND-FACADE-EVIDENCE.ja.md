# 道路と正面のみの施設：再検証の基準

コミット `75938120d0971bf2f8abb30f76019b58d6e84f1e` の Git blob ID と、道路カタログのスクリプトおよび19個の GLB を照合した。`node scripts/audit-road-catalogue.mts --require-complete` は対象ファイルの欠落なしで完了した。[生データ](../engineering/measurements/road-catalogue-pre-mesh-20261127.json)は広域・市内の簡易道路、詳細タイル5枚、高速道路・料金所4か所、地下部、街路設備と路面標示を含む。重複する描画層も数えており、実際の道路本数や市全体の完成率ではない。

| 詳細タイル | 上向きの検査対象三角形 |
| --- | ---: |
| 中央 | 104,196 |
| 北西・北東 | 168,040・190,898 |
| 南西・南東 | 130,546・336,515 |

30％のフラグは三角形平面の最大勾配であり、道路の縦断勾配ではない。端部や付帯設備も含まれるため、勾配だけで不具合と判定しない。斜面に貼り付いたように見える箇所では車道、縁、地形との接点を別々に比較する。単に道路を浮かせたり、橋・トンネルと地上道路を一律に処理したりしない。

| 区域 | 一次資料 | 使い方 |
| --- | --- | --- |
| 鮑石路・皇理団キル | [慶州市観光案内図](https://www.gyeongju.go.kr/design/tour2019/file/HroadMap.pdf)、[路地の歩行環境と一方通行](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=239731&step=258) | 本線と路地の歩行空間を区別する。案内図は舗装断面の根拠にしない。 |
| 甘浦中心部 | [慶州市の開通記録・写真](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=310160&step=258)、[旧計画と現場写真](https://www.gyeongju.go.kr/mayor_new/open_content/download/6th/6_01.pdf) | 古い狭い道路を現況に流用しない。公表された3.97 kmの幅員・車線・歩道を区間ごとに確認する。 |
| 閼川北路・普門 | [四車線区間の完成](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=211427&step=258)、[普門〜蓀谷の改良計画](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=337380&step=258) | 完成済み2.4 kmと後続計画を混同しない。 |
| 東川洞 | [アンダーパスの平面化](https://search.gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=336230&step=258) | 撤去前と開通後の資料を区別する。GLB の該当物は特定前なので推測で消さない。 |
| 測量資料 | [国土地理情報院の精密道路地図](https://www.data.go.kr/data/15059912/fileData.do) | 車線・端部・橋・トンネルの参考。市内全路線のファイルを取得・使用したわけではない。 |

[カフェ・ミシル](../places/downtown/MISIL-CAFE-FRONTAGE.ja.md)の特注部は西棟の正面だけで、他の棟・背面には既存の都市メッシュがある。[市の写真](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6)から背面開口までは分からない。[城東市場](../places/downtown/SEONGDONG-MARKET-ENTRANCE.ja.md)は入口と屋根の端部を制作済み。[市議会の記録](https://gyeongju.go.kr/council/viewer/minutes.do?uid=3790)は屋根のある通路を裏づけるが、全体の断面寸法や店舗配置は示さない。[皇城小学校](../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.ja.md)と[慶州市庁](../places/civic/GYEONGJU-CITYHALL-EXTERIOR.ja.md)には外殻があり、室内の有無は別の評価項目となる。

各作業では複数方向の資料を先に対応づけ、Blender で断面・地形接続・重複を確認し、書き出した GLB を検査する。正面だけでなく斜め・上方から同じシーンをレンダリングする。外部画像はリンクで参照し、検証には自作レンダーを載せる。
