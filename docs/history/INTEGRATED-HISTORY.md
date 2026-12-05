# Gyeongju Digital Twin · integrated history

## E01
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/README.md
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/package.json

### ko
#### 출발점: 풍경을 걸어보는 경험

README는 생일 축하와 경주의 풍경을 나누는 비공식 팬 프로젝트라고 설명한다. 공개 지도와 지형, Blender 원본에서 웹용 GLB를 만들고 보행과 비행을 제공한다. Dots를 코드·자료·장면 확인에 활용했다는 기록은 있으나 개별 기여량은 확인하지 않았다. 측량 또는 공식 안내가 아니라 탐색 경험을 목표로 한다.

### en
#### Starting point: walking through a landscape

The README describes an unofficial fan project celebrating a birthday and sharing Gyeongju's scenery. Public maps, terrain and Blender sources produce web GLBs for walking and flying. It records using Dots for code, research and scene review, but individual contributions have not been quantified. The goal is exploration, not surveying or official guidance.

### ja
#### 出発点：風景を歩く体験

READMEは誕生日を祝うとともに慶州の景観を伝える非公式のファンプロジェクトと説明する。公開地図・地形・Blender原本からウェブ用GLBを作り、歩行と飛行を提供する。コード・資料・場面確認にDotsを利用した記録はあるが、個別の寄与量は未確認である。測量や公式案内ではなく探索体験を目指す。

## E02
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/docs/data/SOURCES.ko.md
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/LICENSE.md

### ko
#### 지형과 권리의 경계

출처 문서에는 Copernicus DEM GLO-30을 약 30m에서 250m 간격으로 재표본화하고 높이를 2배 시각 강조했다고 기록한다. OSM 도로·건물 외곽은 ODbL 출처 표시 대상이다. DSM에는 수관·건물이 포함될 수 있으며 공식 건물 원자료는 미확보라고 라이선스 문서가 밝힌다. 공개 열람은 자체 모델의 포괄 재사용 허락이 아니다.

### en
#### Terrain and rights boundaries

The source document records resampling Copernicus DEM GLO-30 from about 30m to 250m spacing and visually exaggerating elevation by 2 times. OSM roads and footprints require ODbL attribution. The DSM can include vegetation and buildings; the license document reports official building source files unavailable. Public access does not imply blanket reuse permission for original models.

### ja
#### 地形と権利の境界

出典文書にはCopernicus DEM GLO-30を約30mから250m間隔に再標本化し、高さを視覚的に2倍強調したと記録されている。OSMの道路・建物外形にはODbLの表示条件がある。DSMには樹冠や建物が含まれ得る。ライセンス文書では公式建物原資料は未取得とされ、公開閲覧は独自モデルの包括的再利用許可を意味しない。

## E03
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/vite.config.ts
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/src/continuous-world.ts
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/assets/cheomseongdae.glb
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/assets/bulguksa.glb

### ko
#### 장면 구성과 추정의 명시

Vite 구성은 지역 GLB가 없으면 빌드를 중지하고, 상세 레이어는 자산 존재 여부와 해시를 확인해 구성한다. continuous-world는 자산과 revision으로 활성·진행 중 요청을 중복 제거한다. 첨성대·불국사·월정교는 공개 자료 기반이지만 풍화·부재 치수 등은 근사라고 코드가 표시한다. GLB 경로와 blob은 확인했으나 형상과 시각 품질은 실측하지 않았다.

### en
#### Scene composition and explicit uncertainty

The Vite configuration stops the build when the regional GLB is absent and composes detail layers using asset presence and hashes. continuous-world deduplicates active and pending requests by asset and revision. Code labels Cheomseongdae, Bulguksa and Woljeonggyo as public-source-based approximations for details such as weathering and member dimensions. GLB paths and blobs were identified, not geometry or visual quality measured.

### ja
#### 場面構成と推定の明示

Vite設定は広域GLBがない場合にビルドを停止し、詳細レイヤーを資産の有無とハッシュで構成する。continuous-worldは資産名とrevisionで有効・処理中の要求を重複排除する。瞻星台・仏国寺・月精橋は公開資料に基づくが、風化や部材寸法は近似とコードに明記される。GLBのパスとblobは確認したが、形状・視覚品質は実測していない。

## E04
- https://github.com/hslcrb/gyeongju-digital-twin/pull/157
- https://github.com/hslcrb/gyeongju-digital-twin/pull/162
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/docs/engineering/TYPESCRIPT-MIGRATION.ko.md

### ko
#### 정확한 교체와 제한된 성능 근거

PR 157의 증거 JSON은 지역·상세 모델 SHA256과 삭제 대상 원본 인덱스를 고정한다. PR 162는 저사양 모드의 렌더 해상도를 정지 1.25배, 이동 1.0배로 제한하고 기존 모드를 유지한다. 기록된 픽셀 수는 실기기 FPS나 RAM을 뜻하지 않는다. TypeScript 전환 및 테스트 기록은 과거 작업자의 보고이며 이번 실행에서 재현하지 않았다.

### en
#### Exact replacement and bounded performance evidence

PR 157 pins regional and detail model SHA256 values and source indices to remove in its proof JSON. PR 162 limits constrained-mode render ratios to 1.25 at rest and 1.0 in motion while preserving the existing mode. Reported pixel counts are not physical-device FPS or RAM. TypeScript migration and test records are prior work reports, not reproduced in this run.

### ja
#### 正確な置換と限定された性能根拠

PR 157の証拠JSONは広域・詳細モデルのSHA256と削除対象の元インデックスを固定する。PR 162は省メモリモードの描画倍率を停止時1.25倍、操作中1.0倍に制限し従来モードを保持する。記録されたピクセル数は実機FPSやRAMを意味しない。TypeScript移行とテスト記録は過去の報告であり今回は再現していない。

## E05
- https://github.com/hslcrb/gyeongju-digital-twin/commit/95a5c171a2a9dcc2ffb651a61b87aafdf792f62d
- https://github.com/hslcrb/gyeongju-digital-twin/commit/23f623558a166033759910ed5c29ef67783d71f0
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/closure/build.mjs

### ko
#### 운영 중단과 재개에서 얻은 교훈

2026-11-28 재개 커밋은 안내문을 한영일로 개정하고 closure 빌드에 viewer 모드를 추가했다. 코드에서 viewer 모드는 기존 index.html 존재를 검사하고 root.html 안내문을 따로 쓴다. 운영 종료와 재개 기록은 보존해야 하며, 현재 배포 성공은 이 조사에서 확인하지 않았다.

### en
#### Lessons from closure and reopening

The 2026-11-28 reopening commit revises the notice in three languages and adds a viewer mode to the closure build. In code, viewer mode checks for the existing index.html and writes a separate root.html notice. Closure and reopening records should remain intact; current deployment success has not been verified in this review.

### ja
#### 公開終了と再開からの教訓

2026-11-28の再開コミットは案内文を三言語で改訂し、closureビルドにviewerモードを追加した。コードではviewerモードが既存index.htmlの存在を確認し、別のroot.html案内文を出力する。終了と再開の記録を保存すべきであり、現行配信の成功は今回未確認である。

## E06
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/src/style.css
- https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/docs/devlog/README.md

### ko
#### 통합 개발기의 구현과 한계

기존 뷰어의 어두운 녹색·금색 계열을 문서에 적용하고, 단일 Markdown에서 언어별 TSX를 생성하는 독립 빌드를 추가한다. 기존 장문 개발기와 모델은 보존한다. 고정 트리에서 3245개 blob과 276개 3D 계열 파일을 발견했으나 전체 refs·부모별 의미 검토와 실제 3D 렌더 검증은 미완료다. 배포용 npm run build는 타입 검사, Vite 빌드, closure viewer 빌드, npm run build:history를 &&로 연결한다. 개발기 생성이나 TSX 컴파일이 실패하면 전체 빌드가 실패하므로 이 명령의 성공을 배포 조건으로 삼는 환경에서는 배포가 중단된다. 이는 누락되거나 잘못 생성된 개발기가 제품과 함께 배포되지 않도록 하는 의도적인 실패 차단 정책이다.

### en
#### Integrated journal implementation and limits

The documentation adopts the viewer's dark green and gold palette and adds an independent build generating language-specific TSX from one Markdown source. Existing long-form journals and models remain intact. The pinned tree contains 3245 blobs and 276 3D-family files; complete ref and parent-edge semantic review and actual 3D rendering remain incomplete. The deployment build, npm run build, chains type checking, the Vite build, the closure viewer build and npm run build:history with &&. If history generation or TSX compilation fails, the overall build fails, blocking deployment wherever successful completion of this command is required. This intentional fail-closed policy prevents missing or invalid history pages from shipping with the product.

### ja
#### 統合開発記の実装と限界

既存ビューアの暗緑色・金色を文書に採用し、単一Markdownから言語別TSXを生成する独立ビルドを追加する。既存の長文開発記とモデルを保持する。固定treeで3245個のblobと276個の3D系ファイルを確認したが、全ref・親辺ごとの意味検証と実際の3D描画確認は未完了である。 配信用のnpm run buildは型検査、Viteビルド、closure viewerビルド、npm run build:historyを&&で連結する。開発記の生成またはTSXのコンパイルに失敗するとビルド全体が失敗し、このコマンドの成功を配信条件とする環境では配信が中断される。開発記の欠落や不正な生成物を製品とともに配信しないための意図的な失敗時遮断方針である。
