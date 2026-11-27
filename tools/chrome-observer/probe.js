// @ts-check
/** @typedef {{fps: number, p95: number|null}} Cadence */
/** @typedef {{status: 'idle'|'running'|'done'|'interrupted', metrics?: {ttfb: number|null, load: number|null, lcp: number|null, firstScene: number|null, width: number, height: number, dpr: number, nav: string|null, browser: Cadence, scene: Cadence|null}}} ProbeResult */

/**
 * Self-contained for chrome.scripting.executeScript; executes in the tab's isolated world.
 * @param {'read'|'start'} action
 * @returns {ProbeResult}
 */
export function viewerProbe(action) {
  const scope = /** @type {typeof globalThis & { __gdtProbe?: ProbeResult }} */ (globalThis);
  if (location.origin !== 'https://twin.gyeongju.rhee.life' || location.pathname !== '/' || !document.getElementById('scene'))
    return {status: 'interrupted'};
  const existing = scope.__gdtProbe ?? {status: 'idle'};
  if (action === 'read' || existing.status === 'running') return existing;
  if (document.hidden) return {status: 'interrupted'};
  scope.__gdtProbe = {status: 'running'};
  const budget = 5_000;
  let cancelled = false;
  let timer = 0, raf = 0;
  /** @type {PerformanceObserver | undefined} */
  let observer;
  /** @type {number | null} */
  let lcp = null;
  /** @type {Cadence | null} */
  let scene = null;
  /** @type {number[]} */
  const stamps = [];
  /** @param {PerformanceEntry[]} entries */
  function observe(entries) {
    const entry = entries.at(-1);
    if (entry) lcp = entry.startTime;
  }
  if (PerformanceObserver.supportedEntryTypes?.includes('largest-contentful-paint')) {
    observer = new PerformanceObserver(list => observe(list.getEntries()));
    observer.observe({type:'largest-contentful-paint', buffered:true});
  }
  /** @param {Event} event */
  function sceneResult(event) {
    const data = /** @type {CustomEvent<unknown>} */ (event).detail;
    if (!data || typeof data !== 'object' || !('fps' in data) || !('p95' in data)) return;
    const {fps, p95} = data;
    if (typeof fps !== 'number' || !Number.isFinite(fps) || fps < 0 || fps > 1_000) return;
    scene = {fps, p95: typeof p95 === 'number' && Number.isFinite(p95) && p95 >= 0 ? p95 : null};
  }
  function cleanup() {
    window.clearTimeout(timer);
    cancelAnimationFrame(raf);
    if (observer) observe(observer.takeRecords());
    observer?.disconnect();
    window.removeEventListener('gdt-perf-scene-result', sceneResult);
    document.removeEventListener('visibilitychange', checkVisibility);
    window.removeEventListener('pagehide', interrupt);
  }
  function interrupt() {
    cancelled = true;
    cleanup();
    scope.__gdtProbe = {status: 'interrupted'};
  }
  function checkVisibility() { if (document.hidden) interrupt(); }
  document.addEventListener('visibilitychange', checkVisibility);
  window.addEventListener('pagehide', interrupt);
  timer = window.setTimeout(() => {
    if (cancelled) return;
    const start = performance.now();
    /** @param {number} time */
    function tick(time) {
      if (time - start > budget) return;
      if (time >= start) stamps.push(time);
      raf = requestAnimationFrame(tick);
    }
    window.addEventListener('gdt-perf-scene-result', sceneResult, {once: true});
    window.dispatchEvent(new Event('gdt-perf-scene-start'));
    raf = requestAnimationFrame(tick);
    timer = window.setTimeout(() => {
      if (cancelled || document.hidden) return interrupt();
      cleanup();
      const intervals = stamps.slice(1).map((time, i) => time - stamps[i]).sort((a,b) => a-b);
      const nav = /** @type {PerformanceNavigationTiming|undefined} */ (performance.getEntriesByType('navigation')[0]);
      const first = performance.getEntriesByName('gdt:regional-drawn', 'mark')[0];
      scope.__gdtProbe = {status: 'done', metrics: {
        lcp, ttfb: nav?.responseStart || null, load: nav?.loadEventEnd || null,
        firstScene: first?.startTime ?? null,
        width: innerWidth, height: innerHeight, dpr: devicePixelRatio, nav: nav?.type ?? null,
        browser: {fps: stamps.length * 1_000 / budget, p95: intervals[Math.ceil(intervals.length * .95) - 1] ?? null}, scene
      }};
    }, budget + 120);
  }, 2_000);
  return scope.__gdtProbe;
}
