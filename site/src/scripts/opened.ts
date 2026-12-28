// The opening film has the machine to itself: what the page under it loads, plays and draws waits for one of
// its two marks on the root (scripts/opening.ts sets them; with no opening nothing waits).
//   opening-loaded   the film is all in: the hero's own may be fetched
//   opening-ready    the dark just before its burst, where nothing in it moves: the page is drawn, its films start
const PASSED = ['opening-ready', 'opening-developing', 'opening-done'];

/** Calls fn once the opening has come that far, or at once if none is playing. Returns a way to call it off. */
export function opened(mark: 'opening-loaded' | 'opening-ready', fn: () => void): () => void {
  const { classList } = document.documentElement;
  const passed = (): boolean => !classList.contains('opening-on') || [mark, ...PASSED].some((name) => classList.contains(name));
  if (passed()) {
    fn();
    return () => {};
  }
  const watch = new MutationObserver(() => {
    if (!passed()) return;
    watch.disconnect();
    fn();
  });
  watch.observe(document.documentElement, { attributeFilter: ['class'] });
  return () => watch.disconnect();
}
