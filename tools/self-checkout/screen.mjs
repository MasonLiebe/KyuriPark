// The page's own kiosk (Kiosk.astro) at every step the pictures need, without the visit to rate, and the lights over
// it: node screen.mjs folder (the dev server on 4322). Then README.md's renders.
import { createRequire } from 'node:module';
const { chromium } = createRequire(new URL('../../site/', import.meta.url))('playwright-core');
const out = process.argv[2];
const b = await chromium.launch({ channel: 'chrome', headless: true });
const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 });
await p.goto(process.argv[3] ?? 'http://localhost:4322/archive/self-checkout/');
const css = '.kiosk-screen{position:fixed!important;inset:0 auto auto 0;z-index:99999;width:970px!important;height:694px!important;max-width:none!important;aspect-ratio:auto!important;border:0!important;border-radius:0!important}.kiosk-rate{display:none!important}.kiosk[data-step="cart"] .is-stuck{background:none!important;font-weight:400!important}.is-stuck small{display:none!important}';
const shoot = async (name) => {
  const style = await p.addStyleTag({ content: css });
  await p.waitForTimeout(800);
  await p.screenshot({ path: `${out}/${name}.png`, clip: { x: 0, y: 0, width: 970, height: 694 } });
  await style.evaluate((s) => s.remove());
};
await shoot('cart');
await p.getByRole('button', { name: 'Need help?' }).click();
await p.mouse.move(1190, 890); // the site's pointer mark, off the picture
for (const [step, name] of [['third', 'third'], ['second', 'ui'], ['coming', 'first']]) {
  await p.waitForSelector(`[data-kiosk][data-step="${step}"]`);
  await shoot(name);
}
for (const [name, text, color] of [['light', '2', '#ffd95e'], ['1', '1', '#ffd95e'], ['2', '2', '#ffd95e'], ['3', '3', '#ffd95e'], ['dim', '1', '#5c4e22'], ['free', '', '#58a96c']]) {
  await p.evaluate(([text, color]) => {
    document.querySelector('#light')?.remove();
    const light = document.createElement('div');
    light.id = 'light';
    light.textContent = text;
    light.style.cssText = `position:fixed;inset:0 auto auto 0;z-index:100000;display:grid;place-items:center;width:310px;height:400px;background:${color};color:#141312;font:500 250px/1 "Libre Franklin";letter-spacing:-.05em`;
    document.body.append(light);
  }, [text, color]);
  await p.screenshot({ path: `${out}/${name}.png`, clip: { x: 0, y: 0, width: 310, height: 400 } });
}
await b.close();
