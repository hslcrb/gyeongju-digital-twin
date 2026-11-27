# 皇城小学校本館の外観：2025～2026年の公開写真を再検討

[原文](HWANGSEONG-2025-2026-EVIDENCE.ko.md) · [English](HWANGSEONG-2025-2026-EVIDENCE.en.md) · 日本語

**結論：モデルを維持。** 学校情報公開サービスと全国初中等学校位置標準データで、同じ慶州・皇城小学校（慶尚北道慶州市ヤンジョン路287番ギル12、学校コードB000006977）を確認しました。検討した最新の公的資料には、現在の本館の窓枠、レンガ、屋根、外装仕上げを変更できるほど近く、撮影年と対象の両方を確認できる写真が不足していました。新築や改修の完了も推定していません。

| 確認資料 | 判定 |
| --- | --- |
| [全国初中等学校位置標準データ](https://www.data.go.kr/data/15021148/standard.do) · [学校情報公開サービス](https://www.schoolinfo.go.kr/ei/ss/Pneiss_b01_s0.do?SHL_IDF_CD=8264b788-fb7d-45d9-819a-f6e5b2b91255) | 学校名と住所は確認できるが、本館外装の状態はわからない。 |
| [学校公式サイト](https://school.gyo6.net/hwangsung/main.do?sysId=hwangsung) | 代表写真は既存モデルの制作時にも照合済み。撮影日や最新外観へ差し替えた時期は確認できなかった。 |
| [慶州教育支援庁、2026-10-21](https://www.gbe.kr/gj/na/ntt/selectNttInfo.do?mi=5382&nttSn=1657253) | 日付つきの屋外写真だが、行事とその背景が中心。本館外装の細部を描き直す根拠にしなかった。 |
| [慶州市、2026-11-05](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=338651&step=258) | 同校付近だが、市の写真の対象は近隣の公共散策路での行事。本館の近接外観資料から除外。 |
| [慶尚北道議会教育委員会審査報告、2026-10-06](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&pcode_sch=&proc_sch=&prop_sch=&sdate=&search_code=C190&uid=B14636D413E0FD91F99EFDFAD75CFE49) | 同じ住所の既存本館と後館を確認。2027年度当初予算申請の改修計画であり、工事完了や現在の外観を示す写真ではない。 |
| [慶州新聞の2013年外観写真](https://www.gjnews.com/news/view.php?idx=35218) | 既存モデルの代表資料の一つだが、現在の外観との比較には用いていない。 |

既存の公開写真を基準とする外観以外に、新しい外装、内部、敷地、動線は制作していません。資料の人物、行事、標識画像も成果物に複製していません。モデルに変更がないため、置き換え用Blender・GLBや差があるように見せる前後レンダーは作っていません。名称、住所、過去の写真に基づく近似モデルという説明はそのまま有効です。

既存の `node --test tests/hwangseong-exterior.test.mts` の3件に合格しました。ワールド位置、Meshoptロードと外観名、新GLBを装着したときだけ既存の概念図を隠す動作を検査しています。
