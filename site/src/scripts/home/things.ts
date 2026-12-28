// Home's things, one at a time: one film, round and round (tools/home/turns), in which each turns slowly, then quicker as
// it melts into the next. Being a film it is light, is drawn by the machine's own film player, and
// each of its frames is a picture of that moment. (It was some 550 pictures crossfaded by this script, 14 MB: the edges
// were double, and on a slow line the magpie stayed for six seconds.)
//
// A press brings the next thing, a mark its own; one who scrolls away while the magpie is there sees it become the
// first work on the way. The film then jumps, and the frame it left fades over it. With reduced motion, or data
// saved, each thing is a still.
import turns from '@/data/turns.json';
import { onPage, reducedMotion, saveData } from '../lifecycle';
import { attach } from '../media';
import { opened } from '../opened';

const FADE = 260; // ms
const { chapters } = turns;
const after = (i: number): number => (i + 1) % chapters.length;

onPage(() => {
  const hero = document.querySelector<HTMLElement>('.hero');
  const button = hero?.querySelector<HTMLElement>('.hero-thing');
  const film = hero?.querySelector('video');
  const veil = hero?.querySelector('canvas');
  const marks = [...(hero?.querySelectorAll<HTMLElement>('.hero-marks button') ?? [])];
  if (!hero || !button || !film || !veil || marks.length !== chapters.length) return;

  const root = document.documentElement;
  const stop = new AbortController();
  const { signal } = stop;
  let told = 0;
  const tell = (i: number): void => {
    if (i === told) return;
    told = i;
    marks.forEach((mark, k) => (k === i ? mark.setAttribute('aria-current', 'true') : mark.removeAttribute('aria-current')));
  };

  if (reducedMotion() || saveData()) {
    const show = (i: number): void => {
      film.poster = chapters[i]?.still ?? '';
      tell(i);
    };
    show(0); // the poster is the film's first frame, the magpie still spinning
    button.addEventListener('click', () => show(after(told)), { signal });
    marks.forEach((mark, i) => mark.addEventListener('click', () => show(i), { signal }));
    return () => stop.abort();
  }

  const wide = film.clientWidth * Math.min(2, devicePixelRatio); // as many pixels as the screen shows, so it is never enlarged
  film.dataset.src = wide > 1180 ? turns.large : wide > 760 ? turns.medium : turns.small;
  film.muted = true;
  film.preload = 'auto';

  /** The part of the film it is in: one thing at rest, then giving way. */
  const part = (): number => Math.max(0, chapters.findLastIndex(({ rest }) => film.currentTime >= rest - 0.01));
  const read = (): void => {
    const i = part();
    tell(film.currentTime >= (chapters[i]?.next ?? Infinity) ? after(i) : i);
  };

  let fading: Animation | undefined;
  const jump = (to: number): void => {
    if (film.readyState < 2) {
      film.currentTime = to;
      return;
    }
    if (veil.width !== film.videoWidth) veil.width = veil.height = film.videoWidth;
    veil.getContext('2d')?.drawImage(film, 0, 0);
    fading?.cancel();
    const now = (fading = veil.animate([{ opacity: 1 }, { opacity: 0 }], { duration: FADE, easing: 'ease-out', fill: 'backwards' }));
    now.pause();
    film.addEventListener('seeked', () => now.play(), { once: true, signal });
    film.currentTime = to;
  };
  const next = (): void => {
    const i = part();
    const { change = 0 } = chapters[i] ?? {};
    if (film.currentTime < change) jump(change);
    else jump(chapters[after(after(i))]?.rest ?? 0); // one is on its way already: the one after it
  };
  button.addEventListener('click', next, { signal });
  marks.forEach((mark, i) => mark.addEventListener('click', () => i !== told && jump(chapters[i]?.rest ?? 0), { signal }));

  let seen = true;
  let flows = false; // enough of it is in to play on without a stop: till then the magpie stands still
  const play = (): void => {
    // Under the opening it waits, and is turning already as the page comes out of it.
    const covered = root.classList.contains('opening-on') && !root.classList.contains('opening-developing');
    if (flows && seen && !covered) film.play().catch(() => {}); // not allowed: the magpie stands still
    else film.pause();
  };
  const sight = new IntersectionObserver(([entry]) => {
    seen = entry?.isIntersecting ?? true;
    play();
  });
  sight.observe(hero);
  const classes = new MutationObserver(play);
  classes.observe(root, { attributeFilter: ['class'] });

  let top = scrollY;
  addEventListener(
    'scroll',
    () => {
      const down = scrollY > top && scrollY > 8;
      top = scrollY;
      if (down && !film.paused && !film.seeking && film.currentTime < (chapters[0]?.change ?? 0) - 0.1) next();
    },
    { passive: true, signal },
  );

  // The marks follow the film's own frames, where the browser tells of them.
  let frame = 0;
  if ('requestVideoFrameCallback' in film) {
    const each = (): void => {
      read();
      frame = film.requestVideoFrameCallback(each);
    };
    frame = film.requestVideoFrameCallback(each);
  } else (film as HTMLVideoElement).addEventListener('timeupdate', read, { signal });

  // After what the page itself needs.
  const fetchIt = (): void => {
    const start = (): void => {
      if (flows || signal.aborted) return;
      flows = true;
      play();
    };
    film.addEventListener('canplaythrough', start, { once: true, signal });
    setTimeout(start, 2500); // a phone may fetch nothing before it is asked to play
    attach(film);
  };
  let drop = (): void => {};
  const wait = (): void => {
    drop = opened('opening-loaded', fetchIt); // the opening's film comes first
  };
  if (document.readyState === 'complete') wait();
  else addEventListener('load', wait, { once: true, signal });

  return () => {
    stop.abort();
    drop();
    sight.disconnect();
    classes.disconnect();
    if (frame) film.cancelVideoFrameCallback(frame);
    film.pause();
  };
});
