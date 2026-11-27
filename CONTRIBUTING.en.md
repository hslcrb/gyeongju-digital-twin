# Send feedback or suggest a place

[한국어](CONTRIBUTING.md) · English · [日本語](CONTRIBUTING.ja.md) · [Project home](README.en.md)

**We currently accept reports through public GitHub Issues only. We do not accept external pull requests.** Anyone can read existing issues; you need a GitHub account to post. There is no closing date, and filing an issue does not guarantee a feature or delivery date. You can write in English.

## Open an issue

1. [Search existing issues](https://github.com/hslcrb/gyeongju-digital-twin/issues) for the place or symptom. Add a new observation or public source to a matching issue instead of opening a duplicate.
2. Choose one of the [three forms](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose).
   - **장소·시설 구현 요청 (Place or facility request):** Name one place, give a public map location, and specify the requested scope. Share public sources and dates when available, and distinguish measurements from estimates.
   - **오류·화면·사용 의견 (Bug or feedback):** Describe what happened, what you expected, and the steps to reproduce it. Use this form for documentation feedback too.
   - **성능 측정 · Performance report:** Report loading, first 3D scene, frame rate, or input delay. Include the device, browser, location, first or repeat visit, and what you did during the measurement. Add numbers and units if you have them; steps alone are welcome.
3. Review the text, including any text from a measurement tool, then select **Submit new issue** in GitHub.

Screenshots are optional. Check the image, address bar, tabs, and profile area for share tokens, account or personal details, private URLs, and material you are not allowed to share. Remove or redact anything private and **attach your screenshot manually in GitHub**. Nothing needs to be uploaded or submitted automatically.

See the [issue form guide](docs/community/ISSUE-FORMS.en.md) for examples.

## Maintainer workflow

1. Check for duplicate reports and review the sources. Keep the investigation focused on one area or feature.
2. Link the relevant Blender and GLB files, change history, tests, and matched-camera comparisons in a small maintainer PR. Do not force a placement if terrain or road overlap is unresolved.
3. Record deployment verification or the reason to defer in the issue and the [development log](docs/devlog/DEVLOG.en.md). This workflow does not automatically assign work, close intake, or change access permissions.

Maintainer PRs follow the [PR template](.github/PULL_REQUEST_TEMPLATE.md). This guide grants no new license or access rights; see the [sources and terms](docs/data/SOURCES.en.md). [GitHub issue form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms).
