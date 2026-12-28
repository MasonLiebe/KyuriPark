// The model's screens and lights (model.py): node tools/self-checkout/model-faces.mjs DIR, from site/, its dev server on.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/x.js')('playwright-core');
const out = process.argv[2], b = await chromium.launch({ channel: 'chrome' });
const p = await b.newPage({ viewport: { width: 640, height: 640 }, deviceScaleFactor: 2 });
await p.goto('http://localhost:4322/404');
const face = async (name, w, h, bg, ink, html, size) => {
  await p.setContent(`<style>@font-face{font-family:L;src:url(/fonts/libre-franklin-500.woff2)}*{margin:0}body{width:${w}px;height:${h}px;background:${bg};color:${ink};font:500 ${size}px/1.02 L;letter-spacing:-.05em;display:grid;place-content:center;text-align:center}</style>${html}`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(120);
  await p.screenshot({ path: `${out}/${name}.png`, clip: { x: 0, y: 0, width: w, height: h } });
};
for (const n of ['', '1', '2', '3']) await face(`lamp-${n || 'call'}`, 320, 400, '#ffd95e', '#141312', n, 300);
await face('lamp-open', 320, 400, '#58a96c', '#fff', '', 300);
await face('lamp-off', 320, 400, '#dcdad5', '#fff', '', 300);
await face('s-start', 600, 400, '#fff', '#141312', 'Start', 120);
await face('s-cart', 600, 400, '#fff', '#c9c7c2', '<div style="display:grid;gap:34px;width:440px">' + '<i style="height:22px;background:currentColor"></i>'.repeat(4) + '</div>', 60);
await face('s-help', 600, 400, '#ffd95e', '#141312', 'Help is on<br>the way', 96);
await face('s-coming', 600, 400, '#ffd95e', '#141312', 'Staff is<br>coming', 116);
await face('s-second', 600, 400, '#ffd95e', '#141312', 'You are<br>No. 2', 116);
await b.close();
