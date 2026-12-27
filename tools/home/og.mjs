// The share picture, assets/images/og.png (1200 x 630): Home's first screen, its magpie over its line. From site/:
//   node ../tools/home/og.mjs [out.png] [seconds into the first screen's film]
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(`${process.cwd()}/x.js`)('playwright-core');
const [out = '../assets/images/og.png', at = '0.5'] = process.argv.slice(2);
const data = (file, type) => `data:${type};base64,${readFileSync(file, 'base64')}`;
const { large } = JSON.parse(readFileSync('src/data/turns.json', 'utf8'));
const { home } = JSON.parse(readFileSync('../content/site.json', 'utf8'));

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
await page.setContent(`<style>
  @font-face { font-family: Say; src: url(${data('public/fonts/dm-serif-display-400.woff2', 'font/woff2')}); }
  body { margin: 0; width: 1200px; height: 630px; overflow: hidden; position: relative; background: #fff; }
  video { position: absolute; left: 50%; top: 190px; width: 900px; height: 900px; transform: translate(-50%, -50%); }
  p { position: absolute; left: 56px; bottom: 48px; margin: 0; font: 400 84px/1.02 Say; letter-spacing: -0.012em; color: #161616; }
</style><video muted preload="auto" src="${data(`public${large}`, 'video/mp4')}"></video><p>${home.line.replace('\n', '<br>')}</p>`);
await page.evaluate(async (t) => {
  const video = document.querySelector('video');
  await document.fonts.load('84px Say');
  if (video.readyState < 2) await new Promise((ok) => (video.onloadeddata = ok));
  await new Promise((ok) => ((video.onseeked = ok), (video.currentTime = t)));
}, Number(at));
await page.waitForTimeout(200);
await page.screenshot({ path: out });
await browser.close();
