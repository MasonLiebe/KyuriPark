// The words editor, served by the dev server only: http://localhost:4322/words/
// (astro.config.mjs hands it the server in astro:server:setup; a build never loads it.)
// It reads the texts out of the sources (extract.mjs) and writes an edit back to the very place it came from.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { read, sources, toSource } from './extract.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const site = path.resolve(here, '..');
const repo = path.resolve(site, '..');
const keep = path.join(site, '.words'); // git-ignored: what was changed, and what is ticked
const STATIC = { '': ['app.html', 'text/html'], 'app.js': ['app.js', 'text/javascript'], 'trace.js': ['trace.js', 'text/javascript'], 'app.css': ['app.css', 'text/css'] };

// ── the sources ─────────────────────────────────────────────────────────────────────────────────
const cache = new Map();
function unitsOf(file) {
  const full = path.join(repo, file);
  const { mtimeMs, size } = fs.statSync(full);
  const had = cache.get(file);
  if (had && had.mtimeMs === mtimeMs && had.size === size) return had;
  const source = fs.readFileSync(full, 'utf8');
  const got = { mtimeMs, size, source, ...read(file, source) };
  cache.set(file, got);
  return got;
}
const shown = ({ start, end, opens, quote, path: _, tokens, ...u }) => ({ ...u, tokens: tokens?.map(([t]) => t) });

/** The files a page is made of, by its imports. */
function closure(file, seen = new Set()) {
  if (seen.has(file) || !fs.existsSync(path.join(repo, file))) return seen;
  seen.add(file);
  if (!/\.(astro|ts|js)$/.test(file)) return seen;
  const source = fs.readFileSync(path.join(repo, file), 'utf8');
  for (const [, , to] of source.matchAll(/(from|import)\s*\(?\s*'((?:@\/|\.{1,2}\/)[^'?]+)'/g)) {
    const base = to.startsWith('@/') ? path.join('site/src', to.slice(2)) : path.join(path.dirname(file), to);
    const found = [base, `${base}.ts`, `${base}.js`].find((f) => /\.(astro|ts|js|json)$/.test(f) && fs.existsSync(path.join(repo, f)));
    if (found) closure(found, seen);
  }
  return seen;
}

/** The names of the fields a page's own markup reads, one component deep: "kind" of {project.kind}. */
function keysOf(file) {
  const keys = new Set();
  const near = [file, ...[...fs.readFileSync(path.join(repo, file), 'utf8').matchAll(/from '@\/(components\/[^']+\.astro)'/g)].map((m) => `site/src/${m[1]}`)];
  for (const f of near) for (const m of fs.readFileSync(path.join(repo, f), 'utf8').matchAll(/\{[^{}]*\.(\w+)\}/g)) keys.add(m[1]);
  return [...keys];
}

function pages() {
  const projects = JSON.parse(fs.readFileSync(path.join(repo, 'content/projects.json'), 'utf8'));
  const found = [];
  const walk = (dir) => {
    for (const e of fs.readdirSync(path.join(repo, dir), { withFileTypes: true })) {
      const file = path.join(dir, e.name);
      if (e.isDirectory()) walk(file);
      else if (e.name === '[slug].astro') {
        const own = projects.map((p, i) => [p, i]).sort(([a], [b]) => a.order - b.order);
        for (const [p, i] of own) found.push({ path: `/work/${p.slug ?? p.page}/`, name: p.title, group: 'Work', file, scope: `content/projects.json#${i}`, sealed: p.locked === true });
      } else if (e.name.endsWith('.astro')) {
        const at = path.relative('site/src/pages', file).replace(/(index)?\.astro$/, '').replace(/\/$/, '');
        const name = at ? at.split('/').at(-1).replace(/-/g, ' ').replace(/^./, (c) => c.toUpperCase()) : 'Home';
        found.push({ path: at ? `/${at}/` : '/', name: at === '404' ? 'Page not found' : name, group: at.startsWith('archive/') ? 'Research' : 'Site', file });
      }
    }
  };
  walk('site/src/pages');
  const protos = sources(repo).filter((f) => /^assets\/prototypes\/.*\.html$/.test(f)).map((file) => {
    const at = file.replace('assets/prototypes/', '');
    return { path: `/prototypes/${at}`, name: at.replace(/\/index\.html$|\.html$/, '').split('/').map((s) => s.replace(/-/g, ' ')).join(', ').replace(/^./, (c) => c.toUpperCase()), group: 'Working models', file, proto: path.dirname(file) };
  });
  const rank = (p) => (p.path === '/' ? 0 : p.group === 'Work' ? 1 : p.path === '/archive/' ? 2 : p.group === 'Research' ? 3 : p.path === '/about/' ? 4 : 5);
  return [...found.map((p, i) => [p, i]).sort(([a, i], [b, j]) => rank(a) - rank(b) || i - j).map(([p]) => p), ...protos].map((p) => ({
    ...p,
    keys: p.proto ? [] : keysOf(p.file),
    files: p.proto ? sources(repo).filter((f) => f.startsWith(`${p.proto}/`)) : [...closure(p.file), 'assets/js/lock.js'],
  }));
}

// ── what is kept ────────────────────────────────────────────────────────────────────────────────
const json = (name, otherwise) => {
  try {
    return JSON.parse(fs.readFileSync(path.join(keep, name), 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return otherwise;
    throw error;
  }
};
function put(file, text) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const part = `${file}.${process.pid}.part`; // whole or not at all
  fs.writeFileSync(part, text);
  fs.renameSync(part, file);
}
const store = (name, value) => put(path.join(keep, name), `${JSON.stringify(value, null, 1)}\n`);
const doneKey = (u) => `${u.file}\n${u.text}`;

const refuse = (status, message, more) => Object.assign(new Error(message), { status, more });

/** One edit, in one or more places of one file: checked against what is there, written, read again. */
function save({ ids, before, after, undoes }) {
  if (!Array.isArray(ids) || !ids.length || typeof before !== 'string' || typeof after !== 'string') throw refuse(400, 'Not an edit.');
  after = after.replace(/\r\n?/g, '\n');
  if (!after.trim()) throw refuse(422, 'This can’t be blank: the page expects words here. To take the text out altogether, the page itself has to change.');
  const file = ids[0].slice(0, ids[0].indexOf('#'));
  if (!sources(repo).includes(file) || ids.some((id) => !id.startsWith(`${file}#`))) throw refuse(400, 'Not one of the site’s texts.');
  const now = unitsOf(file);
  const units = ids.map((id) => now.units.find((u) => u.id === id));
  if (units.some((u) => !u || u.text !== before)) throw refuse(409, 'This text was changed in the file since it was loaded here.', { units: now.units.map(shown), file });
  let next = now.source;
  for (const u of [...units].sort((a, b) => b.start - a.start)) {
    let written;
    try {
      written = toSource(u, after);
    } catch (error) {
      throw error.user ? refuse(422, error.message) : error;
    }
    next = next.slice(0, u.start) + written + next.slice(u.end);
  }
  // Read it as it would be before it is: every other text the same, this one as asked.
  const squash = (s) => s.replace(/\s+/g, ' ').trim();
  const check = read(file, next);
  const same =
    check.units.length === now.units.length &&
    check.errors.length === now.errors.length &&
    check.units.every((u, i) => (ids.includes(u.id) ? squash(u.text) === squash(after) : u.text === now.units[i].text));
  if (!same) throw refuse(422, 'That would change more than this text in the file, so nothing was saved. Try it without symbols such as < > { }.');
  put(path.join(repo, file), next);
  // The prototypes and the lock are served from a copy (scripts/sync-assets.mjs).
  const copy = file.startsWith('assets/prototypes/') ? file.slice('assets/'.length) : file === 'assets/js/lock.js' ? 'legacy/lock.js' : undefined;
  if (copy) {
    const to = path.join(site, 'public', copy);
    const { atime, mtime } = fs.statSync(path.join(repo, file));
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(repo, file), to);
    fs.utimesSync(to, atime, mtime);
  }
  const fresh = unitsOf(file).units;
  const text = fresh.find((u) => u.id === ids[0]).text;
  const changes = json('changes.json', []);
  const at = new Date().toISOString();
  const change = { n: (changes.at(-1)?.n ?? 0) + 1, at, file, ids, before, after: text };
  if (undoes) change.undoes = undoes;
  changes.push(change);
  store('changes.json', changes);
  return { units: fresh.map(shown), file, text, change, copied: Boolean(copy) };
}

function everything() {
  const files = sources(repo).map((file) => ({ file, ...unitsOf(file) }));
  const done = new Set(json('done.json', []));
  return {
    pages: pages(),
    units: files.flatMap(({ units }) => units.map(shown)),
    compared: [...new Set(files.flatMap(({ compared }) => [...compared]))],
    done: [...done],
    changes: json('changes.json', []),
  };
}

function body(req) {
  return new Promise((resolve, reject) => {
    let text = '';
    req.setEncoding('utf8');
    req.on('data', (c) => {
      text += c;
      if (text.length > 1e6) reject(refuse(413, 'Too long.'));
    });
    req.on('end', () => {
      try {
        resolve(JSON.parse(text));
      } catch {
        reject(refuse(400, 'Not JSON.'));
      }
    });
    req.on('error', reject);
  });
}

/** Only this computer, and only the editor's own page, may write. */
function own(req) {
  const host = req.headers.host ?? '';
  return /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/.test(host) && req.headers.origin === `http://${host}` && /^application\/json/.test(req.headers['content-type'] ?? '');
}

/** Everything under /words. */
export async function words(req, res, next) {
  const at = (req.url ?? '/').split('?')[0].replace(/^\/|\/$/g, '');
  const send = (status, value) => {
    res.statusCode = status;
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 'no-store');
    res.end(JSON.stringify(value));
  };
  try {
    if (req.method === 'GET' && at in STATIC) {
      if (!at && !(req.originalUrl ?? '').split('?')[0].endsWith('/')) {
        res.statusCode = 302;
        res.setHeader('Location', '/words/');
        return res.end();
      }
      const [file, type] = STATIC[at];
      res.setHeader('Content-Type', `${type}; charset=utf-8`);
      res.setHeader('Cache-Control', 'no-store');
      return res.end(fs.readFileSync(path.join(here, file)));
    }
    if (req.method === 'GET' && at === 'api/texts') return send(200, everything());
    if (req.method === 'POST' && at.startsWith('api/')) {
      if (!own(req)) return send(403, { error: 'Only the editor’s own page can do this.' });
      const asked = await body(req);
      if (at === 'api/save') return send(200, save(asked));
      if (at === 'api/done') {
        const done = new Set(json('done.json', []));
        for (const u of asked.units) asked.done ? done.add(doneKey(u)) : done.delete(doneKey(u));
        store('done.json', [...done]);
        return send(200, { done: [...done] });
      }
    }
    next();
  } catch (error) {
    if (!error.status) console.error('[words]', error);
    send(error.status ?? 500, { error: error.message, ...error.more });
  }
}
