// Home's opening: the magpie, the persimmon, the pop; it burns out to white and Home develops in its place, its own magpie
// turning already. Once a visit (Opening.astro decides; ?opening plays it again). Any click, key, wheel or
// touch cuts it short: the film goes to just before the burst and runs quicker, so a visitor in a
// hurry still sees how the page comes. As it develops the page is theirs already: it scrolls, and
// its links work; the header is in its place, only the work coming into focus.
import { onPage } from './lifecycle';
import { settleIn, SETTLE_MS, subtitles, whiteOut } from './develop';

const JUMP = 0.2; // s before the burst a cut lands, in the dark just before it
const QUICK = 1.4; // the end's speed when cut short
const WAIT = 3500; // ms at most for the film to start
const HOLD = 900; // ms at most it waits to have enough to run without a stop (a phone may fetch little before it is played)
const STALL = 2500; // ms at most for it to load more once started
const READY = 4.7; // s into the film, the dark before the burst, where nothing moves: the page is drawn under it, so that nothing is left to draw as it comes
const FILM_OUT = 300; // ms, the film fading
const OVER = 0.16; // s before the pop has burnt away the page starts to come: no white with nothing in it
const PACE = 0.7; // of develop.ts's times

onPage(() => {
  const root = document.documentElement;
  const cover = document.querySelector<HTMLElement>('.opening');
  const video = cover?.querySelector('video');
  if (!cover || !video || !root.classList.contains('opening-on')) return;
  cover.dataset.taken = '1';

  const stop = new AbortController();
  const { signal } = stop;
  const burst = Number(cover.dataset.burst);
  const burnt = Number(cover.dataset.burn?.split(',')[1]) || Infinity;
  const say = subtitles(cover);
  let state: 'waiting' | 'playing' | 'cut' | 'developing' = 'waiting';
  let timer = 0;
  let raf = 0;
  const later = (ms: number, fn: () => void): void => {
    clearTimeout(timer);
    timer = window.setTimeout(fn, ms);
  };
  let loaded = false;
  let moves: Animation[] | undefined;
  const page = [...document.querySelectorAll<HTMLElement>('main')];
  /** The page as it is when it starts to come, standing still under the film. */
  const ready = (): Animation[] => {
    root.classList.add('opening-ready');
    return page.flatMap((el) => {
      el.style.transformOrigin = `50% ${innerHeight / 2 - el.getBoundingClientRect().top}px`;
      return settleIn(el, PACE);
    });
  };
  const words = (): void => {
    say(video.currentTime);
    const { buffered, duration } = video;
    if (!loaded && buffered.length > 0 && buffered.end(buffered.length - 1) > duration - 0.1) {
      loaded = true;
      root.classList.add('opening-loaded');
    }
    if (!moves && video.currentTime >= READY) {
      moves = ready();
      for (const move of moves) move.pause();
    }
    if (video.currentTime >= burnt - OVER) develop();
    raf = requestAnimationFrame(words);
  };

  const cutting = new AbortController();
  const develop = (): void => {
    if (state === 'developing' || signal.aborted) return;
    const played = state !== 'waiting'; // never shown: its black just fades
    state = 'developing';
    clearTimeout(timer);
    cutting.abort();
    const light = document.createElement('div');
    if (played) {
      light.className = 'opening-light';
      document.body.append(light);
    }
    root.classList.add('opening-developing');
    const coming = moves ?? ready();
    for (const move of coming) move.play();
    const last = [
      cover.animate([{ opacity: 1 }, { opacity: 0 }], {
        duration: played ? FILM_OUT : SETTLE_MS / 2,
        easing: 'ease-out',
        fill: 'both',
      }),
    ];
    if (played) last.push(whiteOut(light, PACE));
    void Promise.allSettled([...coming, ...last].map((a) => a.finished)).then(() => {
      for (const move of coming) move.cancel();
      for (const el of page) el.style.transformOrigin = '';
      light.remove();
      cancelAnimationFrame(raf);
      cover.remove();
      root.classList.remove('opening-loaded', 'opening-ready', 'opening-developing', 'opening-on');
      root.classList.add('opening-done');
      dispatchEvent(new Event('scroll')); // the header reads the page
    });
  };

  const cut = (e: Event): void => {
    if (state !== 'playing') return;
    if (e instanceof KeyboardEvent && (e.metaKey || e.ctrlKey || e.altKey)) return;
    e.preventDefault();
    if (video.currentTime < burst - JUMP) video.currentTime = burst - JUMP;
    video.playbackRate = QUICK;
    state = 'cut';
  };
  for (const type of ['pointerdown', 'keydown', 'wheel', 'touchmove']) {
    addEventListener(type, cut, { capture: true, passive: false, signal: cutting.signal });
  }

  video.addEventListener(
    'playing',
    () => {
      if (state === 'waiting') state = 'playing';
      cover.classList.add('is-moving');
      clearTimeout(timer);
      if (!raf) words();
    },
    { signal },
  );
  video.addEventListener('waiting', () => state !== 'waiting' && later(STALL, develop), { signal });
  video.addEventListener('ended', develop, { signal });
  scrollTo(0, 0);
  video.muted = true;
  // Opening.astro has given it its file already. That failing is the film failing.
  video.addEventListener('error', develop, { signal });
  if (video.error) develop();
  later(WAIT, develop);
  // It starts once it can run to its end, its words have their letters, and the page's own start is over.
  let asked = false;
  const start = (): void => {
    if (asked || signal.aborted || state !== 'waiting') return;
    asked = true;
    video.play().catch(develop); // not allowed to play by itself
  };
  const calm = (): void => void requestAnimationFrame(() => requestAnimationFrame(start));
  const enough = new Promise<void>((resolve) => {
    if (video.readyState === 4) resolve();
    else video.addEventListener('canplaythrough', () => resolve(), { once: true, signal });
  });
  void Promise.all([enough, document.fonts.ready]).then(calm);
  const hold = setTimeout(start, HOLD);

  return () => {
    stop.abort();
    cutting.abort();
    clearTimeout(timer);
    clearTimeout(hold);
    cancelAnimationFrame(raf);
    root.classList.remove('opening-loaded', 'opening-ready');
  };
});
