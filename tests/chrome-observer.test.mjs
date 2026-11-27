import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {isViewer, issueURL, formatReport} from '../tools/chrome-observer/report.js';

const fromRoot = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
const report = {
  lcp: 1879.9, ttfb: 281.4, load: null, firstScene: 2600.3,
  browser: {fps: 59.96, p95: 17.3}, scene: {fps: 41.77, p95: 31.2},
  width: 390, height: 844, dpr: 3, nav: 'reload', mode: 'cold-ish'
};

test('matches the production viewer only, not a deceptive hostname or another path', () => {
  assert.equal(isViewer('https://twin.gyeongju.rhee.life/?token=dont-share'), true);
  for (const value of ['https://twin.gyeongju.rhee.life.evil.test/', 'https://evil.test@twin.gyeongju.rhee.life/', 'http://twin.gyeongju.rhee.life', 'https://twin.gyeongju.rhee.life:444/', 'https://twin.gyeongju.rhee.life/admin', 'chrome://extensions', undefined]) {
    assert.equal(isViewer(value), false);
  }
});

test('prefills only the designated field in the repository issue form', () => {
  const url = new URL(issueURL({...report, url: 'https://test/?token=SECRET', dpr: 'injected', nav: '@someone'}));
  assert.equal(url.origin + url.pathname, 'https://github.com/hslcrb/gyeongju-digital-twin/issues/new');
  assert.deepEqual([...url.searchParams.keys()], ['template', 'title', 'measurement']);
  const template = url.searchParams.get('template');
  const body = fromRoot('.github/ISSUE_TEMPLATE/' + template);
  assert.match(body, /id: measurement/);
  assert.match(url.searchParams.get('measurement'), /1880 ms/);
  assert.doesNotMatch(url.href, /SECRET|someone|injected/);
});

test('separates browser and actual submitted scene frames and omits unavailable values', () => {
  const out = formatReport(report);
  assert.match(out, /LCP: 1880 ms/);
  assert.match(out, /3D[^\n]*41\.8 FPS[^\n]*31\.2 ms/);
  assert.match(out, /rAF[^\n]*60\.0 FPS/);
  assert.doesNotMatch(out, /load(?:EventEnd)?: 0 ms|undefined|NaN/);
  assert.match(formatReport({}), /미측정/);
});

test('has only click-scoped site access and the dedicated alarm worker', () => {
  const manifest = JSON.parse(fromRoot('tools/chrome-observer/manifest.json'));
  assert.equal(manifest.manifest_version, 3);
  assert.deepEqual(manifest.permissions, ['activeTab', 'scripting', 'alarms']);
  assert.deepEqual(manifest.background, {service_worker:'release-worker.js', type:'module'});
  for (const key of ['host_permissions', 'optional_host_permissions', 'content_scripts', 'externally_connectable'])
    assert.equal(manifest[key], undefined, key);
});
