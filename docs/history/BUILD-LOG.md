# 통합 개발기 생성 작업 기록 · Build log · ビルド記録

## 2026-12-05 KST (tool clock 2026-12-04 UTC)

원본 cutoff `23f623558a166033759910ed5c29ef67783d71f0`. 기존 README, Vite 설정, continuous-world, 스타일, 자료·라이선스 문서, TypeScript 전환 기록, 재개 커밋 및 PR 157/162 패치를 검토했다. 전체 3D 파일의 내용·역사 검증은 미완료다. 제품 기존 원본을 삭제하지 않았다.

The viewer uses Vite and Three.js, not React. To avoid introducing a new client runtime, the documentation generator compiles an escaped static JSX factory with the project's pinned TypeScript dependency. The restricted Markdown format is E-ID, shared evidence links, ordered ko/en/ja title and paragraph. A change to that source generates three pages at `dist/history/index.html`, `en.html`, and `ja.html`; the output carries the source SHA-256. The normal build retains typecheck, Vite and the viewer notice before the history step. `npm run build:history` and `npm run test:history` are also available separately. No new dependencies, no deployment, no change to closure-only build.

既存のビューアと開発記は保持する。文書は暗緑色と金色の既存スタイルを参照し、三言語のページを生成する。現段階では全履歴・実モデル・配信環境の確認が済んでいない。

## Actual tests and limits

- Local `node --version` v22.16.0, npm 10.9.2, tsc 5.8.3. Product requires Node >=22.18.0 and pins TypeScript 5.9.3; local environment differs.
- `timeout 20 git ls-remote https://github.com/hslcrb/gyeongju-digital-twin.git HEAD` exit 128: `fatal: unable to access 'https://github.com/hslcrb/gyeongju-digital-twin.git/': Could not resolve host: github.com`. Full checkout, npm ci and full viewer build/test not run.
- `P21_TSC=$(command -v tsc) node --test docs/history/test.mjs` executed on isolated local copies of the authored files. Exit 0, 3 tests passed, 0 failed, 0 skipped. First generated source digest `3d02425f79be496f311fe628b77a1c3046d64436f47133afa8eb6a14e235a9e1`; modified fixture digest `11b46c8e66fb4f6005bedafd2e8992b765f19da65d12d503005a19f140cb6feb`. Missing/duplicate locales, numeric mismatch, unsafe URLs, raw HTML rejected; escaped text, locale attributes, MD edit→compiled TSX→HTML change, other language preservation and prior output unchanged after invalid input checked.
- Git blob readback equals local `git hash-object`: build.mjs `c1beab01657af964a412c31047479011927e6e8d`; test.mjs `5e6f3e340a732efdd001b1e903d7934fc9297e43`; history.css `6ee5cef8e192376777775b661ed5f55c99514e39`. Actual source MD readback `ef4af0156a27aff3106b7e74d9cdadc8861da2ba`: all six evidence sections contain ko/en/ja and numeric token parity by separate mechanical check. Semantic review is a draft, not independent translation certification.
- Fixture tests do not prove the full product build, actual scene, deployed URL, or keyboard/screen reader behavior. Full checkout and compatible locked compiler, full product regression and actual browser verification remain required. No gate claims based solely on past tests.

## Next steps

Complete all ref/tag/PR-only ancestry and parent-edge diff coverage, independent semantic review and asset provenance/visual checks. Reproduce locked product build and test suite on authorized environment; test history routes and accessibility; retain existing visibility and closure behavior. This is a draft submission, not an approval to merge or deploy.

## Follow-up: actual single-source document build

Reconstructed the committed Markdown locally and verified `git hash-object docs/history/INTEGRATED-HISTORY.md` = `ef4af0156a27aff3106b7e74d9cdadc8861da2ba`, matching the remote blob. Generator, CSS and tests also match the remote Git blobs recorded above. `P21_TSC=$(command -v tsc) node docs/history/build.mjs` exited 0 with source SHA-256 `43368a8e7e7b0c132ec9cd03fa8a6d1a012d8a856048d1becb595af1f91c250d`. All three actual journal pages emitted:

| File | Bytes | SHA-256 |
|---|---:|---|
| index.html | 6203 | eefeccb43d86b920b9fc364135b86345e4aadffe155a1fa761c9dbc271909e3e |
| en.html | 6064 | 16b6b5579aad5a36b42602b214b2108d073b7a796fedd22bf836aab9fbb1d385 |
| ja.html | 6147 | a55da4f4fc519aea28e1889351fbecda5239e067c7c44f7b09bcaac1653ec262 |

BeautifulSoup structural assertions passed for each actual page: correct lang, six sections, three language links, one aria-current, sixteen evidence links and no script elements. Chromium 144.0.7559.96 with Python Playwright was launched, but `page.goto(file:///tmp/p21-history/dist/history/index.html)` returned `net::ERR_BLOCKED_BY_ADMINISTRATOR` (exit 1); no real browser layout, keyboard or navigation pass is claimed. Do not bypass this policy. Local actual document generation is verified, not a locked clean-checkout product build or live deployment.
