# 自由飛行：建物の裏面と地面を貫通しないカメラ

[原文](FLIGHT-CLEARANCE.ko.md) · [English](FLIGHT-CLEARANCE.en.md) · 日本語

従来は大きな建物の裏面が見えていてもカメラが通り抜けられた。地面の高さは確認していたが、接地までの実際の移動経路と建物メッシュの名前を一貫して判定できていなかった。今回変わるのは飛行モードのみ。地形、建物モデル、森林、配置はそのままである。

## 原因と修正

- **槿花女子中学校本館の裏面：** 配布GLBの15.2 mの壁 `02_Enclosure_CreamShadow` は名前にwall・roofがなく、衝突インデックスに入っていなかった。実アセットで裏面へ25 m直進すると、修正前は面を一枚も検査せず全区間を通過した。修正後は同じ実体三角形に接触する手前で止まる。建物全体を直方体で塞がず、確認できた裏壁・煉瓦棟・時計部分、一部の博物館の壁、花郎展示館の石造部分、ノゴク橋の桁と橋脚に限って実メッシュを分類した。森林、装飾、地形を仮想の壁にはしていない。
- **急な地面と低い上部構造：** 以前は移動先の高さだけを上げたため、近い稜線に差しかかる最初の区間で、斜めのカメラ軌道が稜線の下へ入り得た。衝突後に地面の高さへ引き上げる補正でも、構造物との接触判定が省かれていた。今はまず同じ場所で必要な高さまで上がれるかを検査し、地形経路全体より上に達した場合だけ前進する。天井や橋梁に触れたらその場で停止し、それ以上は上昇も前進もしない。
- **ウルトラワイド：** カメラの停止後も近クリップ面の角が衝突球からはみ出す場合があり、解像度が変わる際に補正する。通常画面の近クリップ面0.35 mは維持する。実モデルで開いている扉や通路は塞がず、上空を通過することもできる。

## 検証

- 同一SHAの槿花女子中学校GLBの背面、仮想座標X 1430/Y 101/Z −4417 mから、同じ直進ベクトルを使った。移動を許可した比率は修正前1.0、修正後0.895524。実際のブラウザーでキー操作すると一貫してZ −4394.61 mで止まり、障害物は `02_Enclosure_CreamShadow` だった。
- 仮想幅0.20 mの細い稜線の手前の面、その上の物体、平地での下降・後退、高画角・ウルトラワイドの近クリップ面を数値試験に追加した。既存の実GLB壁面・商店街・仏国寺・可視性・局所補正地形の試験も併せて実行した。
- Chromiumで配布用ビルドを使い、シボンパン店頭での停止、Wを押し続ける動作、Sでの後退、Eでの上昇、高度を上げて同じ壁を越える動作を再現した。配布用バンドルでも吐含山の下降試験を行い、基準地面の上+3.20 mで止まった。槿花女子中学校の比較ツールは配布済み学校・地形を別の検証シーンに置いて同じ飛行制御コードを試すもので、本番の都市全域をレンダリングしたものではない。

[学校裏面への接近](../renders/flight-geunhwa-rear-approach.jpg) · [学校裏面での停止](../renders/flight-geunhwa-rear-block.jpg) · [学校上空の通過](../renders/flight-geunhwa-rear-overflight.jpg) · [実ビルドでのシボンパン店頭停止](../renders/flight-sipwon-stops.png) · [実ビルドでのシボンパン上空通過](../renders/flight-sipwon-over-roof.png) · [実ビルドでの吐含山下降停止](../renders/flight-toham-ground-stop.png)

```sh
node --test tests/flight-sweep-clearance-regression.test.mts tests/flight-controls.test.mjs tests/flight-solids.test.mjs tests/flight-terrain.test.mts
npm run build
MOUNTAIN=1 DEPLOY_DIST=dist PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-flight-solid.ts
```

学校裏面のブラウザー検証は `tests/flight-rear-web-proof` で、実際の広域・槿花女子中学校・学校接合地形のGLBと現行 `src` をViteで公開して行う。`PROOF_URL`、`PLAYWRIGHT_REQUIRE`、`CHROMIUM`、`SHOT_DIR` を指定し、`node tests/flight-rear-web-proof/run.ts` を実行する。カメラ位置を直接変更する外部APIや他の移動モードは検証対象外。
