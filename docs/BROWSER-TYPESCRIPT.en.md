# Migrating Chromium review tools to TypeScript

[Source](BROWSER-TYPESCRIPT.ko.md) · English · [日本語](BROWSER-TYPESCRIPT.ja.md)

We migrated 55 browser runners and measurement programs to TypeScript. The seven WebGL test pages retain their original filenames and query parameters; each inline module has moved to a separate TypeScript file. Viewer models and UI are out of scope. Commands in the documentation now use the updated .ts paths.

- Playwright uses the Browser/Page/CDPSession contracts from playwright-core. Existing environment variables still let reviewers use a different browser package implementation. Point CHROMIUM, or a runner’s existing CHROMIUM_BIN, to Chromium.
- Review tools that drive Chromium DevTools directly now share a WebSocket transport. It validates event and screenshot shapes at the JSON boundary. Call sites specify evaluation-result types; owned WebGL fixtures derive their result type from the return type of the corresponding TypeScript function. Numerical comparisons, browser click conditions, and local model prerequisites were unchanged.
- Execute TypeScript directly on Node.js 24 or later. Serve browser fixtures with Vite so it can transform TypeScript in external files. Run the browser test configuration separately from app type checking.
- DevTools expressions executed in the browser are strings passed through the protocol. This does not hide an executable inline JavaScript module in HTML or disable type checking. GLSL and import maps are not JavaScript source migration targets.
- Prior-release forest code and some proof data are reviewer-provided inputs and are not included in production builds. The migration is not a rerun of every harness on physical devices or production Cloudflare.

## Reproduction and verification

    npx tsc -p tsconfig.browser.json
    CHROMIUM=/path/to/chromium node tests/measure-spatial-aa.ts
    GJ_DOCK_URL=http://127.0.0.1:5202/ CHROMIUM=/path/to/chromium node scripts/smoke-mobile-dock.ts

- TypeScript 5.9 strict/noEmit passed without errors. No type-check suppression directives were used to hide problems.
- The isolated spatial AA TypeScript fixture ran in Chromium SwiftShader at DPR 1 and 2. It passed flat copies, chroma edges, resizing, and WebGL context recovery checks.
- The mobile dock passed real touch swipes and switching among places, flight, and walking in a local production build at 390×844 portrait and 844×390 landscape, along with Chrome safe-area and the desktop sidebar at 1280×800.
