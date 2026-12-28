// Home's film, from the frames film.py draws: node film.mjs DIR (ffmpeg on the PATH, or FFMPEG=its file).
//   site/public/turns/film-<width>.<hash>.mp4   H.264, 1728, 1120 and 720 px; a key frame wherever the page jumps to
//   site/public/turns/<thing>.<hash>.webp                    each thing at rest, all there is with reduced motion; first is the film's first frame, its poster
//   site/src/data/turns.json                                 their names, and when each thing rests, changes and gives way
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

const SITE = fileURLToPath(new URL('../../../site/', import.meta.url));
const sharp = createRequire(SITE + 'package.json')('sharp');
const [DIR] = process.argv.slice(2);
const OUT = SITE + 'public/turns/';
const { seconds, chapters } = JSON.parse(fs.readFileSync(`${DIR}/film.json`, 'utf8'));
const put = (name, ext, bytes) => {
  const file = `${name}.${createHash('sha256').update(bytes).digest('hex').slice(0, 8)}.${ext}`;
  fs.writeFileSync(OUT + file, bytes);
  console.log(file, (bytes.length / 1e6).toFixed(2), 'MB');
  return `/turns/${file}`;
};
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });
const keys = chapters.flatMap(({ rest, change }) => [rest, change]).join(',');
const tmp = `${os.tmpdir()}/home-film-${process.pid}.mp4`;
const encode = (width, codec) => {
  execFileSync(process.env.FFMPEG ?? 'ffmpeg', ['-y', '-v', 'error', '-framerate', '60', '-i', `${DIR}/frames/%05d.png`,
    '-vf', `scale=${width}:${width}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p`, '-force_key_frames', keys, ...codec,
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-an', '-movflags', '+faststart', tmp], { stdio: ['ignore', 'ignore', 'inherit'] });
  return fs.readFileSync(tmp);
};
// H.264 alone: AV1 came out no smaller, and where it has no decoder of its own it is work for the processor.
const films = {};
for (const [size, width, crf] of [['large', 1728, 24], ['medium', 1120, 22], ['small', 720, 24]]) {
  films[size] = put(`film-${width}`, 'mp4', encode(width, ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-crf', `${crf}`]));
}
fs.rmSync(tmp);
const still = async (name, at) => put(name, 'webp', await sharp(`${DIR}/frames/${String(at).padStart(5, '0')}.png`).webp({ quality: 82, effort: 6 }).toBuffer());
const first = await still('first', 0);
for (const chapter of chapters) chapter.still = await still(chapter.thing, Math.round((chapter.rest + (chapter.change - chapter.rest) * 0.7) * 60));
fs.writeFileSync(SITE + 'src/data/turns.json', JSON.stringify({ seconds, ...films, first, chapters }, null, 2) + '\n');
