// @ts-check
const viewerOrigin = 'https://twin.gyeongju.rhee.life';
const issue = 'https://github.com/hslcrb/gyeongju-digital-twin/issues/new';

/** @param {string | undefined} address */
export function isViewer(address) {
  try {
    const url = new URL(address ?? '');
    return url.origin === viewerOrigin && url.pathname === '/' && !url.username && !url.password;
  } catch { return false; }
}

/** @param {unknown} value @param {number} digits */
function number(value, digits = 0) {
  return typeof value === 'number' && Number.isFinite(value) && value >= 0 && value <= 1e7
    ? value.toFixed(digits) : null;
}

/** @typedef {{fps?: unknown, p95?: unknown}} Cadence */
/** @typedef {{lcp?: unknown, ttfb?: unknown, load?: unknown, firstScene?: unknown, width?: unknown, height?: unknown, dpr?: unknown, nav?: unknown, browser?: Cadence|null, scene?: Cadence|null}} Metrics */
/** @param {Metrics} metrics */
export function formatReport(metrics) {
  /** @type {string[]} */
  const rows = [];
  for (const [label, value] of [
    ['LCP', metrics.lcp], ['TTFB', metrics.ttfb], ['loadEventEnd', metrics.load],
    ['첫 지역 씬 제출', metrics.firstScene]
  ]) {
    const time = number(value);
    if (time !== null) rows.push(`${label}: ${time} ms`);
  }
  /** @param {string} label @param {Cadence|null|undefined} cadence */
  function frameLine(label, cadence) {
    const fps = number(cadence?.fps, 1), p95 = number(cadence?.p95, 1);
    if (fps !== null) rows.push(`${label}: ${fps} FPS${p95 === null ? '' : ` · p95 ${p95} ms`}`);
  }
  frameLine('3D 제출 (5초)', metrics.scene);
  frameLine('브라우저 rAF (5초)', metrics.browser);
  if (!rows.length) return '미측정';
  const width = number(metrics.width), height = number(metrics.height), dpr = number(metrics.dpr, 2);
  if (width && height && dpr) rows.push(`뷰포트: ${width} × ${height} CSS px · DPR ${dpr}`);
  const nav = metrics.nav;
  if (nav === 'navigate' || nav === 'reload' || nav === 'back_forward') rows.push(`탐색: ${nav}`);
  return rows.join('\n');
}

/** @param {Metrics} metrics @param {''|'open'|'rotate'|'walk'|'fly'} [context] */
export function issueURL(metrics, context = '') {
  const url = new URL(issue);
  url.searchParams.set('template', '03-performance.yml');
  url.searchParams.set('title', '[성능] 관측기로 측정한 시작·프레임 시간');
  url.searchParams.set('measurement', formatReport(metrics));
  const steps = {
    '': '',
    open: '경주 트윈의 기본 화면을 열었습니다.',
    rotate: '경주 트윈에서 카메라를 회전하며 측정했습니다.',
    walk: '경주 트윈에서 보행하며 측정했습니다.',
    fly: '경주 트윈에서 비행하며 측정했습니다.'
  };
  const reproduction = steps[context];
  if (reproduction) url.searchParams.set('reproduce',reproduction);
  return url.href;
}
