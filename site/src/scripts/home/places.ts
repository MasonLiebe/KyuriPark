// On Home, the header's magpie glides to the top and its Work to the works under the first screen. From another page
// both are plain links ("/" and "/#work").
import { onPage, reducedMotion } from '../lifecycle';

onPage(() => {
  const works = document.querySelector<HTMLElement>('.page-work #work');
  if (!works) return;
  const stop = new AbortController();
  const glide = (link: HTMLAnchorElement | null, go: (behavior: ScrollBehavior) => void): void =>
    link?.addEventListener(
      'click',
      (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return; // a new tab, a new window
        e.preventDefault();
        go(reducedMotion() ? 'instant' : 'smooth');
      },
      { signal: stop.signal },
    );
  glide(document.querySelector('.site-header .identity'), (behavior) => scrollTo({ top: 0, behavior }));
  glide(document.querySelector('.site-header a[href="/#work"]'), (behavior) => {
    works.scrollIntoView({ behavior, block: 'start' });
    works.focus({ preventScroll: true }); // the next Tab is the first work
  });
  return () => stop.abort();
});
