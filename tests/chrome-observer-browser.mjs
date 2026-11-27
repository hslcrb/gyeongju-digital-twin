// CHROMIUM=/path/to/chromium node tests/chrome-observer-browser.mjs
// Simulates a viewer tab and intercepts GitHub. Never submits a real issue.
import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
import {createViewerPerfObserver} from '../src/viewer-perf-observer.ts';
import {viewerProbe} from '../tools/chrome-observer/probe.js';
import {issueURL} from '../tools/chrome-observer/report.js';

const browser = await chromium.launch({executablePath: process.env.CHROMIUM});
try {
  const context = await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:3,hasTouch:true,isMobile:true});
  let report;
  await context.route('https://twin.gyeongju.rhee.life/**', route => route.fulfill({
    contentType:'text/html',body:`<!doctype html><meta name="viewport" content="width=device-width">
    <h1>Gyeongju observability fixture</h1><canvas id="scene"></canvas><script>
    const report = (${createViewerPerfObserver.toString()})();
    setInterval(() => report(true), 32);
    </script>`
  }));
  await context.route('https://github.com/**', route => {
    report = new URL(route.request().url());
    return route.fulfill({body:'Issue draft navigation intercepted.'});
  });
  const page = await context.newPage();
  await page.goto('https://twin.gyeongju.rhee.life/?token=DO_NOT_LEAK');
  assert.equal((await page.evaluate(viewerProbe,'start')).status,'running');
  await page.waitForFunction(`(${viewerProbe.toString()})('read').status==='done'`,{}, {timeout:14000});
  const {metrics} = await page.evaluate(viewerProbe,'read');
  assert.ok(metrics.lcp > 0 && metrics.firstScene > 0 && metrics.dpr === 3);
  assert.ok(metrics.scene.fps > 15 && metrics.scene.fps < 40);
  assert.ok(metrics.browser.fps > metrics.scene.fps);
  const github = await context.newPage();
  await github.goto(issueURL(metrics));
  assert.equal(report.searchParams.get('template'),'03-performance.yml');
  assert.match(report.searchParams.get('measurement'),/DPR 3\.00/);
  assert.match(report.searchParams.get('measurement'),/3D 제출.*FPS/);
  assert.doesNotMatch(report.href,/DO_NOT_LEAK/);
  console.log('Chromium metrics and consent-gated issue navigation:', JSON.stringify(metrics));
} finally { await browser.close(); }
