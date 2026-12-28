// Archive's 030: the research page's own kiosk (Kiosk.astro), second in line, its words large enough to be read in a
// photograph, and the light over it: node kiosk-screen.mjs folder [day] (the dev server on 4322); day: smaller words, for 030-day.jpg.
import { createRequire } from 'node:module';
const { chromium } = createRequire(new URL('../../site/', import.meta.url))('playwright-core');
const [big, say] = process.argv[3] === 'day' ? [26, 1.24] : [32.5, 1.36];
const b = await chromium.launch({ channel: 'chrome', headless: true });
const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 });
p.setDefaultTimeout(15000);
await p.goto('http://localhost:4322/archive/self-checkout/');
// The button answers once the page's script has come.
for (let i = 0; i < 20 && (await p.getAttribute('[data-kiosk]', 'data-step')) === 'cart'; i++) {
  await p.waitForTimeout(400);
  await p.evaluate(() => document.querySelector('[data-kiosk-go="third"]').click());
}
await p.waitForSelector('[data-kiosk][data-step="second"]');
// Only the kiosk's screen is left on the page: no pointer drawn over it, no visit to rate.
await p.evaluate(() => {
  const kiosk = document.querySelector('[data-kiosk]').cloneNode(true);
  const page = document.createElement('div');
  page.className = 'sco'; // its colors
  page.append(kiosk);
  document.body.replaceChildren(page);
  kiosk.querySelector('.kiosk-lamp').remove();
  kiosk.querySelector('.kiosk-wait').style.transition = 'none';
  kiosk.querySelector('.kiosk-line i').style.transition = 'none';
});
await p.addStyleTag({ content: `.kiosk-screen{position:fixed!important;inset:0 auto auto 0;z-index:99999;width:970px!important;height:694px!important;max-width:none!important;aspect-ratio:auto!important;border:0!important;border-radius:0!important}
.kiosk-rate{display:none!important}.kiosk-big{font-size:calc(${big}*var(--u))!important}.kiosk [data-kiosk-say]{margin-top:calc(4.4*var(--u))!important;font-size:${say}em!important}
.kiosk-line{margin-top:auto!important;padding-bottom:calc(5*var(--u))}.kiosk-line i{height:calc(1.1*var(--u))!important}` });
await p.waitForTimeout(900);
await p.screenshot({ path: `${process.argv[2]}/ui.png`, clip: { x: 0, y: 0, width: 970, height: 694 } });
await p.evaluate(() => {
  const light = document.createElement('div');
  light.textContent = '2';
  light.style.cssText = 'position:fixed;inset:0 auto auto 0;z-index:100000;display:grid;place-items:center;width:310px;height:400px;background:#ffd95e;color:#141312;font:500 250px/1 "Libre Franklin";letter-spacing:-.05em';
  document.body.append(light);
});
await p.waitForTimeout(200);
await p.screenshot({ path: `${process.argv[2]}/light.png`, clip: { x: 0, y: 0, width: 310, height: 400 } });
await b.close();
