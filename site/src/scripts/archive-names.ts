// Archive with a mouse: the piece the pointer is on says its name under it, in the year's place where it has
// one (grid.css). While the page scrolls under a still pointer a name goes as soon as its piece has left the
// pointer, and the next waits until the page rests: names do not flicker by.
import { finePointer, onPage } from './lifecycle';
import { arrived } from './transitions';

const REST = 120; // ms without a scroll

onPage(() => {
  const tiers = document.querySelector<HTMLElement>('.archive-tiers');
  if (!tiers || !finePointer()) return;
  const stop = new AbortController();
  const { signal } = stop;
  let named: Element | null = null;
  let at: [number, number] | undefined;
  let timer = 0;
  let frame = 0;

  const name = (tile: Element | null): void => {
    if (tile === named) return;
    named?.classList.remove('is-named');
    tile?.classList.add('is-named');
    named = tile;
  };
  const under = (): Element | null => (at && document.elementFromPoint(...at)?.closest('.archive-tile')) ?? null;
  const read = (): void => {
    timer = 0;
    if (signal.aborted) return;
    name(under());
  };
  const leave = (): void => {
    frame = 0;
    if (named && under() !== named) name(null);
  };

  document.addEventListener(
    'pointermove',
    (event) => {
      at = event.pointerType === 'mouse' ? [event.clientX, event.clientY] : undefined;
      if (!timer) read();
    },
    { passive: true, signal },
  );
  addEventListener(
    'scroll',
    () => {
      clearTimeout(timer);
      timer = window.setTimeout(read, REST);
      if (!frame) frame = requestAnimationFrame(leave);
    },
    { passive: true, signal },
  );
  document.documentElement.addEventListener(
    'pointerleave',
    () => {
      at = undefined;
      if (!timer) read();
    },
    { signal },
  );
  // Come from another page, the pointer may be on a piece without having moved.
  void arrived().then(() => {
    if (signal.aborted || at) return;
    const tile = tiers.querySelector('.archive-tile:hover');
    if (tile) name(tile);
  });
  return () => {
    stop.abort();
    clearTimeout(timer);
    cancelAnimationFrame(frame);
  };
});
