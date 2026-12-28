// The self-checkout's kiosk (components/bespoke/Kiosk.astro): Need help? puts you third in line, the line moves
// up by itself, staff comes, and it is solved, or not. Cancel asks first, and the line waits for the answer.
import { onPage } from '../lifecycle';

interface Step {
  /** What the light over the kiosk says. */
  lamp: string;
  title: string;
  big?: string;
  small?: string;
  say?: string;
  /** The step after it, and how many milliseconds away. Left out: it waits for a press. */
  next?: [step: string, after: number];
}
const STEPS: Record<string, Step> = {
  cart: { lamp: '', title: 'Your cart' },
  third: { lamp: '3', title: 'Staff called', big: '3rd', small: 'in line', say: 'Staff will check your yogurt in about 4 min.', next: ['second', 5000] },
  second: { lamp: '2', title: 'Staff called', big: '2nd', small: 'in line', say: 'Staff will check your yogurt in about 2 min.', next: ['coming', 5000] },
  coming: { lamp: '1', title: 'Staff called', big: 'Staff is coming', say: 'It’s your turn. Thanks for waiting.', next: ['solved', 3600] },
  solved: { lamp: '', title: 'Your cart', big: 'Problem solved', say: 'You can go on checking out.' },
  paid: { lamp: '', title: 'Your cart' },
};

onPage(() => {
  const kiosk = document.querySelector<HTMLElement>('[data-kiosk]');
  if (!kiosk) return;
  const part = (name: string) => kiosk.querySelector<HTMLElement>(`[data-kiosk-${name}]`)!;
  const [lamp, title, big, small, say, ask, sure] = ['lamp', 'title', 'big', 'small', 'say', 'ask', 'sure'].map(part) as HTMLElement[];
  const stars = [...kiosk.querySelectorAll<HTMLElement>('[data-kiosk-star]')];
  let at = 'cart';
  let timer = 0;

  /** The line goes on from this step, or stands still. */
  const run = (): void => {
    clearTimeout(timer);
    const next = STEPS[at]!.next;
    if (next) timer = window.setTimeout(() => go(next[0]), next[1]);
  };
  const rate = (n: number): void => {
    stars.forEach((star, i) => star.setAttribute('aria-pressed', String(i < n)));
    ask!.textContent = n ? 'Thank you. Here is 5% off.' : 'How was your experience?';
  };
  const go = (to: string): void => {
    // A key pressed on a button that goes away stays in the kiosk, on the next one.
    const had = kiosk.contains(document.activeElement);
    const step = STEPS[(at = to)]!;
    kiosk.dataset.step = at;
    lamp!.textContent = step.lamp;
    title!.textContent = step.title;
    big!.textContent = step.big ?? '';
    small!.textContent = step.small ?? '';
    say!.textContent = step.say ?? '';
    sure!.hidden = true;
    for (const el of kiosk.querySelectorAll<HTMLElement>('[data-on]')) el.hidden = !el.dataset.on!.split(' ').includes(at);
    if (at === 'cart') rate(0);
    if (had && !document.activeElement?.checkVisibility?.()) shown()?.focus({ preventScroll: true });
    run();
  };
  const shown = () => [...kiosk.querySelectorAll<HTMLElement>('.is-main, .kiosk-bar button')].find((el) => el.checkVisibility());

  const pressed = (event: MouseEvent): void => {
    const button = (event.target as Element).closest<HTMLElement>('button');
    if (!button) return;
    const { kioskGo, kioskStar } = button.dataset;
    if (kioskGo) go(kioskGo);
    else if (kioskStar) rate(Number(kioskStar));
    else if ('kioskCancel' in button.dataset) {
      clearTimeout(timer);
      sure!.hidden = false;
      sure!.querySelector('button')!.focus({ preventScroll: true });
    } else if ('kioskStay' in button.dataset) {
      sure!.hidden = true;
      part('cancel').focus({ preventScroll: true });
      run();
    }
  };
  kiosk.addEventListener('click', pressed);
  return () => {
    clearTimeout(timer);
    kiosk.removeEventListener('click', pressed);
  };
});
