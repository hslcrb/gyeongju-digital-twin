// Local, opt-in observer. It never schedules a scene draw or sends a network request.
export function createViewerPerfObserver() {
  let firstRegional = true;
  let sample: { start: number; frames: number[]; timer: number } | undefined;
  function finish() {
    if (!sample) return;
    const {start, frames, timer} = sample;
    sample = undefined;
    window.clearTimeout(timer);
    document.removeEventListener('visibilitychange', onVisibility);
    const duration = Math.min(5_000, performance.now() - start);
    const gaps = frames.slice(1).map((time, i) => time - frames[i]).sort((a,b) => a-b);
    const result = document.hidden || duration < 4_900 ? null : {
      fps: frames.length * 1_000 / duration,
      p95: gaps[Math.ceil(gaps.length * .95) - 1] ?? null,
    };
    window.dispatchEvent(new CustomEvent('gdt-perf-scene-result', {detail: result}));
  }
  function onVisibility() { if (document.hidden) finish(); }
  window.addEventListener('gdt-perf-scene-start', () => {
    if (sample || document.hidden) return;
    sample = {start: performance.now(), frames: [], timer: window.setTimeout(finish, 5_000)};
    document.addEventListener('visibilitychange', onVisibility);
  });
  return (regional: boolean) => {
    if (firstRegional && regional) {
      firstRegional = false;
      performance.mark('gdt:regional-drawn');
    }
    if (sample) {
      const now = performance.now();
      if (now - sample.start <= 5_000) sample.frames.push(now);
    }
  };
}
