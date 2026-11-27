/** Local dock only. Navigation and camera state remain in main.ts. */
const mobileDock = document.querySelector<HTMLButtonElement>('#mobile-tools-toggle')!;
const toolkit = document.querySelector<HTMLElement>('#panel-tools')!;
const dock = document.querySelector<HTMLElement>('#places')!;
const dockLayout = document.querySelector<HTMLElement>('#layout')!;
const sources = document.querySelector<HTMLElement>('#sources')!;
const dockQuery = matchMedia('(max-width:690px), (orientation:landscape) and (max-width:950px) and (max-height:540px), (pointer:coarse) and (orientation:landscape) and (max-height:600px)');

// Keep source notes after the locations in the desktop DOM/tab order. On
// mobile they are part of the collapsed toolkit, not another vertical row.
function fitSources() {
  if (dockQuery.matches) toolkit.append(sources);
  else {
    dock.after(sources);
    setTools(false);
  }
}
dockQuery.addEventListener('change', fitSources);
fitSources();


function setTools(open: boolean) {
  toolkit.toggleAttribute('data-open', open);
  mobileDock.setAttribute('aria-expanded', String(open));
}
mobileDock.addEventListener('click', () => setTools(!toolkit.hasAttribute('data-open')));
dock.addEventListener('click', e => {
  if ((e.target as Element | null)?.closest('.place-set button, .forest-summit-menu select')) setTools(false);
});
document.addEventListener('pointerdown', e => {
  if (!toolkit.hasAttribute('data-open')) return;
  const target = e.target as Node | null;
  if (!toolkit.contains(target) && !mobileDock.contains(target)) setTools(false);
});
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || !toolkit.hasAttribute('data-open') || mobileDock.getClientRects().length === 0) return;
  e.preventDefault();
  e.stopPropagation();
  setTools(false);
  mobileDock.focus({preventScroll: true});
}, {capture: true});
new MutationObserver(() => {
  if (dockLayout.hasAttribute('data-quiet-view')) setTools(false);
}).observe(dockLayout, {attributeFilter: ['data-quiet-view']});

export {};
