// The words editor: every page and every text on the left, the page itself on the right.
import { Tracer, show, spoken } from './trace.js';

const $ = (id) => document.getElementById(id);
const make = (tag, props = {}, ...kids) => {
  const el = Object.assign(document.createElement(tag), props);
  el.append(...kids.filter((k) => k !== undefined && k !== null && k !== false));
  return el;
};
const ROLES = { title: 'Title', heading: 'Heading', paragraph: 'Paragraph', label: 'Label', link: 'Link', button: 'Button', picture: 'Picture description', unseen: 'For screen readers', tab: 'Browser tab', search: 'Search result', moment: 'Appears in use', other: 'Not found on a page' };
const SHOW = [['read', 'On the page'], ['all', 'All'], ['picture', 'Picture descriptions'], ['unseen', 'Behind the page'], ['todo', 'Not ticked']];
const MAX_SHARED = 6; // on this many pages or more: the header, the footer
let data; // what the server knows
let units = new Map(); // id → unit
let tracer;
let done = new Set();
let compared = new Set();
const places = new Map(); // page path → [{ id, role }] in reading order
const lost = new Map(); // page path → words whose source was not found
let on = new Map(); // id → [page paths]
let shared = [];
let moments = [];
let unused = [];
let at = ''; // the page, or 'whole', 'shared', 'moments', 'unused', 'inventory', 'changes'
let filter = 'read'; // the story first: what a visitor reads
let live = new Map(); // id → its places in the preview
let livePage;
let chosen;
const drafts = new Map(); // id → text typed, not saved
const main = () => data.pages.filter((p) => !p.proto);
const pageAt = (path) => data.pages.find((p) => p.path === path);
const isDone = (u) => done.has(`${u.file}\n${u.text}`);
const wordsIn = (s) => (s.match(/[\p{L}\p{N}’'-]+/gu) ?? []).length;

async function api(what, value) {
  const res = await fetch(`/words/api/${what}/`, value && { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(value) });
  const got = await res.json().catch(() => ({ error: `The server answered ${res.status}.` }));
  if (!res.ok) throw Object.assign(new Error(got.error), got);
  return got;
}

// ── what is where ───────────────────────────────────────────────────────────────────────────────
function learn(list) {
  units = new Map(list.map((u, n) => [u.id, Object.assign(u, { n })]));
  tracer = new Tracer(list);
}
async function survey(page) {
  const html = await (await fetch(page.path)).text();
  const doc = new DOMParser().parseFromString(html, 'text/html');
  const { found, lost: missing } = tracer.run(doc, page);
  const seen = new Map();
  for (const { unit, role } of found) {
    const had = seen.get(unit.id);
    if (!had) seen.set(unit.id, { id: unit.id, role });
    else if (['picture', 'unseen', 'tab', 'search'].includes(had.role) && !['picture', 'unseen', 'tab', 'search'].includes(role)) {
      // Seen after all: it stands where it is read.
      seen.delete(unit.id);
      seen.set(unit.id, { id: unit.id, role });
    }
  }
  places.set(page.path, [...seen.values()]);
  lost.set(page.path, missing.map((m) => m.text));
}
function sortOut() {
  on = new Map();
  for (const [path, list] of places) for (const { id } of list) (on.get(id) ?? on.set(id, []).get(id)).push(path);
  const inner = new Set(main().map((p) => p.path));
  const common = new Set([...on].filter(([, paths]) => paths.filter((p) => inner.has(p)).length >= MAX_SHARED).map(([id]) => id));
  const first = places.get('/') ?? [];
  shared = [...common].map((id) => first.find((p) => p.id === id) ?? { id, role: 'label' });
  for (const [path, list] of places) places.set(path, list.filter((p) => !common.has(p.id)));
  const rest = [...units.values()].filter((u) => u.written && !on.has(u.id));
  const code = (u) => /\.(ts|js|html)$/.test(u.file);
  moments = rest.filter(code).map((u) => ({ id: u.id, role: 'moment' }));
  unused = rest.filter((u) => !code(u)).map((u) => ({ id: u.id, role: 'other' }));
}
const listOf = (where) => (where === 'shared' ? shared : where === 'moments' ? moments : where === 'unused' ? unused : (places.get(where) ?? []));
const nameOf = (where) => ({ whole: 'The whole site', shared: 'Every page', moments: 'Appears in use', unused: 'Not on a page', inventory: 'Inventory', changes: 'Changes' })[where] ?? pageAt(where)?.name ?? where;
const NOTES = {
  shared: 'The header, the footer and whatever else stands on nearly every page.',
  moments: 'Words the site’s scripts put on the page while someone uses it, such as button states and messages. Use the page in the preview, then switch back to “Click to edit” to find one.',
  unused: 'Written in the site’s files, but found on none of its pages. Some may be left over from an earlier version.',
  '/contact/': 'This address sends visitors on to About. These words show only if that fails.',
};
const every = () => [...main().map((p) => p.path), 'shared', ...data.pages.filter((p) => p.proto).map((p) => p.path), 'moments', 'unused'];

// ── the rail ────────────────────────────────────────────────────────────────────────────────────
function rail() {
  const box = $('pages');
  const top = box.parentElement.scrollTop;
  const row = (where, count) => {
    const b = make('button', { onclick: () => go(where) }, make('span', { textContent: nameOf(where) }), make('span', { textContent: count ?? '' }));
    b.setAttribute('aria-current', String(at === where));
    return b;
  };
  const left = (where) => {
    const list = listOf(where).filter((p) => units.has(p.id));
    const ok = list.filter((p) => isDone(units.get(p.id))).length;
    return list.length && ok === list.length ? '✓' : ok ? `${ok}/${list.length}` : `${list.length}`;
  };
  const group = (name) => data.pages.filter((p) => p.group === name).map((p) => row(p.path, left(p.path)));
  box.replaceChildren(
    row('whole'), row('inventory', [...new Set(every().flatMap((w) => listOf(w).map((p) => p.id)))].length), row('changes', data.changes.length || ''),
    make('h3', { textContent: 'Site' }), ...group('Site'), row('shared', left('shared')),
    make('h3', { textContent: 'Work' }), ...group('Work'),
    make('h3', { textContent: 'Research' }), ...group('Research'),
    make('h3', { textContent: 'Working models' }), ...group('Working models'),
    make('h3', { textContent: 'Elsewhere' }), row('moments', left('moments')), row('unused', left('unused')),
  );
  box.parentElement.scrollTop = top;
}

// ── the texts ───────────────────────────────────────────────────────────────────────────────────
const passes = (place) => {
  const u = units.get(place.id);
  if (!u) return false;
  if (filter === 'read') return !['picture', 'unseen', 'tab', 'search'].includes(place.role);
  if (filter === 'picture') return place.role === 'picture';
  if (filter === 'unseen') return ['unseen', 'tab', 'search'].includes(place.role);
  if (filter === 'todo') return !isDone(u);
  return true;
};
/** The same words elsewhere in the same entry of a content file: one thing said in several fields. */
const twins = (u) => (u.how === 'json' && u.file.startsWith('content/') && u.scope ? [...units.values()].filter((v) => v !== u && v.file === u.file && v.scope === u.scope && v.text === u.text && !v.tech) : []);

function fit(area) {
  if (CSS.supports('field-sizing', 'content')) return;
  area.style.height = 'auto';
  area.style.height = `${area.scrollHeight}px`;
}
function unitRow({ id, role }, where) {
  const u = units.get(id);
  const area = make('textarea', { value: drafts.get(id) ?? u.text, rows: 1, spellcheck: true });
  area.setAttribute('aria-label', ROLES[role]);
  const tick = make('button', { className: 'tick', textContent: '✓', title: 'Tick when it reads right' });
  tick.setAttribute('aria-label', 'Reads right');
  tick.setAttribute('aria-pressed', String(isDone(u)));
  const row = make('div', { className: `unit is-${role}${['picture', 'unseen', 'tab', 'search', 'moment', 'other', 'label'].includes(role) ? ' is-aside' : ''}` }, area, tick);
  if (['picture', 'unseen', 'tab', 'search'].includes(role)) row.append(make('span', { className: 'kind', textContent: ROLES[role] }));
  row.dataset.id = id;
  row.dataset.where = where;
  row.dataset.role = role;
  return row;
}
function details(row, message) {
  row.querySelector('.more')?.remove();
  const u = units.get(row.dataset.id);
  const text = row.querySelector('textarea').value;
  const same = twins(u);
  const others = [...new Set(on.get(u.id) ?? [])].filter((p) => p !== row.dataset.where);
  const more = make('div', { className: 'more' }, make('b', { textContent: ROLES[row.dataset.role] }), make('span', { className: 'size' }), make('span', { textContent: `${u.file.replace(/^site\/src\//, '')}, line ${u.line}` }));
  if (others.length) more.append(make('span', { textContent: others.length > 3 ? `Also on ${others.length} other pages` : `Also on ${others.map((p) => nameOf(p)).join(', ')}` }));
  if (same.length) {
    const box = make('input', { type: 'checkbox', checked: row.dataset.twins !== 'no', onchange: () => (row.dataset.twins = box.checked ? 'yes' : 'no') });
    more.append(make('label', {}, box, ` Change the same words in ${same.length === 1 ? 'one other field' : `${same.length} other fields`} of this entry (${same.map((t) => t.key).join(', ')})`));
  }
  const echoes = [...units.values()].filter((v) => v !== u && !same.includes(v) && wordsIn(v.text) > 2 && spoken(v) === spoken(u) && on.has(v.id));
  if (echoes.length) {
    more.append(make('span', { className: 'say' }, 'The same words are also written in ', ...echoes.slice(0, 4).flatMap((v, i) => [i ? ', ' : '', make('button', { textContent: `${v.file.split('/').at(-1)}, line ${v.line}`, onclick: () => find(v.id) })]), '. Changing them here doesn’t change them there.'));
  }
  if (u.tokens?.length) more.append(make('span', { className: 'say', textContent: `The page fills in ${u.tokens.join(' and ')}: keep ${u.tokens.length > 1 ? 'them' : 'it'} in the text.` }));
  if (compared.has(u.text)) more.append(make('span', { className: 'say', textContent: 'The site’s code looks for these exact words. If you change them, check that the page still works.' }));
  if (message) more.append(make('span', { className: 'bad', textContent: message }));
  row.append(more);
  sized(row);
}
function sized(row) {
  const el = row.querySelector('.size');
  const text = row.querySelector('textarea').value;
  const u = units.get(row.dataset.id);
  if (el) el.textContent = `${wordsIn(spoken({ ...u, text }))} ${wordsIn(spoken({ ...u, text })) === 1 ? 'word' : 'words'}, ${text.length} characters${text === u.text ? '' : ', not saved yet'}`;
}

function sheets(wheres) {
  return wheres.map((where) => {
    const rows = listOf(where).filter(passes).map((p) => unitRow(p, where));
    if (wheres.length > 1 && !rows.length) return undefined;
    const kids = [];
    if (wheres.length > 1) kids.push(make('h3', { textContent: nameOf(where) }));
    if (NOTES[where]) kids.push(make('p', { className: 'note', textContent: NOTES[where] }));
    if (pageAt(where)?.sealed) kids.push(make('p', { className: 'note', textContent: 'The part behind the password isn’t here. It is encrypted, and its text is kept outside this repository.' }));
    if (!rows.length) kids.push(make('p', { className: 'note', textContent: 'Nothing here with this filter.' }));
    const missing = filter === 'all' ? [...new Set(lost.get(where) ?? [])] : [];
    const tail = missing.length ? [make('p', { className: 'note', textContent: `On the page, but made by code, so not editable here: ${missing.join(' · ')}` })] : [];
    return make('section', { className: 'sheet' }, ...kids, ...rows, ...tail);
  }).filter(Boolean);
}
function heading() {
  $('name').textContent = nameOf(at);
  const list = at === 'whole' ? every().flatMap(listOf) : listOf(at);
  const all = [...new Set(list.map((p) => p.id))].map((id) => units.get(id)).filter(Boolean);
  $('count').textContent = at === 'changes' ? 'Every edit made here, newest first' : `${all.length} texts, ${all.reduce((n, u) => n + wordsIn(spoken(u)), 0).toLocaleString('en')} words, ${all.filter(isDone).length} ticked`;
}
function filters(list, now, pick) {
  $('filters').replaceChildren(...list.map(([key, label]) => {
    const b = make('button', { textContent: label, onclick: () => pick(key) });
    b.setAttribute('aria-pressed', String(key === now));
    return b;
  }));
}
function draw() {
  const query = $('search').value.trim();
  if (query) return search(query);
  if (at === 'inventory') return inventory();
  heading();
  if (at === 'changes') return changes();
  filters(SHOW, filter, (key) => ((filter = key), draw()));
  $('list').replaceChildren(...sheets(at === 'whole' ? every() : [at]));
  $('list').querySelectorAll('textarea').forEach(fit);
}
function search(query) {
  const q = query.toLowerCase();
  const seen = new Set();
  const rows = every().flatMap((where) => listOf(where).filter((p) => !seen.has(p.id) && units.get(p.id)?.text.toLowerCase().includes(q) && seen.add(p.id)).map((p) => [where, p]));
  $('name').textContent = `“${query}”`;
  $('count').textContent = rows.length === 1 ? 'In 1 text' : `In ${rows.length} texts`;
  $('filters').replaceChildren();
  const kids = [];
  let last;
  for (const [where, p] of rows.slice(0, 300)) {
    if (where !== last) kids.push(make('section', { className: 'sheet' }, make('h3', { textContent: nameOf((last = where)) })));
    kids.at(-1).append(unitRow(p, where));
  }
  if (rows.length > 300) kids.push(make('p', { className: 'note', textContent: 'The first 300 are shown.' }));
  $('list').replaceChildren(...kids);
  $('list').querySelectorAll('textarea').forEach(fit);
}

// ── the inventory ───────────────────────────────────────────────────────────────────────────────
let kind = 'all';
let sort = 'order';
function records() {
  const all = new Map();
  for (const where of every()) for (const p of listOf(where)) if (units.has(p.id) && !all.has(p.id)) all.set(p.id, { ...p, where, u: units.get(p.id) });
  const times = new Map();
  for (const { u } of all.values()) times.set(u.text, (times.get(u.text) ?? 0) + 1);
  const edited = new Set(data.changes.flatMap((c) => c.ids));
  return [...all.values()].map((r) => ({ ...r, size: wordsIn(spoken(r.u)), repeated: times.get(r.u.text) > 1, blank: /^\s*\[PLACEHOLDER/.test(r.u.text), edited: edited.has(r.id), done: isDone(r.u) }));
}
function inventory() {
  const kinds = [['all', 'All'], ['todo', 'Not ticked'], ['done', 'Ticked'], ['edited', 'Changed here'], ['repeated', 'Said more than once'], ['long', 'Over 30 words'], ['picture', 'Picture descriptions'], ['blank', 'Placeholders'], ['other', 'Not on a page']];
  const test = { todo: (r) => !r.done, long: (r) => r.size > 30, picture: (r) => r.role === 'picture', other: (r) => r.role === 'other', all: () => true };
  const all = records();
  const rows = all.filter(test[kind] ?? ((r) => r[kind]));
  if (sort === 'words') rows.sort((a, b) => b.size - a.size);
  if (sort === 'text') rows.sort((a, b) => a.u.text.localeCompare(b.u.text));
  $('name').textContent = 'Inventory';
  $('count').textContent = `${rows.length} texts, ${rows.reduce((n, r) => n + r.size, 0).toLocaleString('en')} words`;
  filters(kinds, kind, (key) => ((kind = key), inventory()));
  $('filters').append(make('button', { textContent: 'Save as a spreadsheet', onclick: () => sheet(rows) }));
  const by = (key, label) => make('th', {}, make('button', { textContent: sort === key ? `${label} ↓` : label, onclick: () => ((sort = key), inventory()) }));
  const status = (r) => [r.done && 'Ticked', r.edited && 'Changed', r.repeated && 'Repeated', r.blank && 'Placeholder'].filter(Boolean).join(', ');
  $('list').replaceChildren(make('table', {},
    make('thead', {}, make('tr', {}, by('text', 'Text'), by('order', 'Where'), make('th', { textContent: 'What' }), by('words', 'Words'), make('th', { textContent: 'Status' }))),
    make('tbody', {}, ...rows.map((r) => make('tr', {},
      make('td', {}, make('button', { textContent: r.u.text, onclick: () => find(r.id, r.where) })),
      make('td', { textContent: nameOf(r.where) }), make('td', { textContent: ROLES[r.role] }), make('td', { textContent: r.size }), make('td', { textContent: status(r) }),
    ))),
  ));
}
function sheet(rows) {
  // A cell that starts like a formula is kept as text.
  const cell = (v) => `"${String(v).replace(/^[=+\-@]/, "'$&").replace(/"/g, '""')}"`;
  const csv = [['Text', 'Where', 'What', 'Words', 'Ticked', 'File', 'Line'], ...rows.map((r) => [r.u.text, nameOf(r.where), ROLES[r.role], r.size, r.done ? 'yes' : '', r.u.file, r.u.line])].map((r) => r.map(cell).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob([`\ufeff${csv}`], { type: 'text/csv' }));
  make('a', { href: url, download: 'words.csv' }).click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}

// ── changes ─────────────────────────────────────────────────────────────────────────────────────
function changes() {
  filters([], '', () => {});
  const list = [...data.changes].reverse();
  $('list').replaceChildren(...(list.length ? list : [undefined]).map((c) => {
    if (!c) return make('p', { className: 'note', textContent: 'No edits yet. Each one you make is kept here, so you can put the old words back.' });
    const where = [...on.get(c.ids[0]) ?? []][0];
    const now = c.ids.every((id) => units.get(id)?.text === c.after);
    const p = make('p', {}, make('span', { textContent: `${new Date(c.at).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}${where ? `, ${nameOf(where)}` : ''}` }));
    if (now) p.append(make('button', { textContent: 'Put the old words back', onclick: (e) => undo(c, e.target) }));
    else p.append(make('span', { textContent: 'Changed again since' }));
    return make('div', { className: 'change' }, make('del', { textContent: c.before }), make('ins', { textContent: c.after }), p);
  }));
}
async function undo(c, button) {
  try {
    await write(c.ids, c.after, c.before, c.n);
    draw();
  } catch (error) {
    button.replaceWith(make('span', { textContent: error.message }));
  }
}

// ── saving ──────────────────────────────────────────────────────────────────────────────────────
function fresh(got) {
  for (const u of got.units) {
    const had = units.get(u.id);
    units.set(u.id, had ? Object.assign(had, u) : Object.assign(u, { n: units.size }));
  }
  tracer = new Tracer([...units.values()]);
}
let writing = Promise.resolve();
/** One at a time, in the order asked. */
function write(ids, before, after, undoes) {
  const next = writing.then(async () => {
    const got = await api('save', { ids, before, after, undoes });
    const ticked = ids.map((id) => units.get(id)).filter((u) => u && isDone(u)).map((u) => ({ file: u.file, text: u.text }));
    fresh(got);
    data.changes.push(got.change);
    if (ticked.length) await mark(ids.map((id) => units.get(id)), true); // still ticked in its new words
    for (const id of ids) for (const place of live.get(id) ?? []) show(place, units.get(id), got.text);
    if (got.copied) setTimeout(load, 200); // a prototype: nothing else reloads it
    rail();
    return got;
  });
  writing = next.catch(() => {});
  return next;
}
async function commit(row) {
  const area = row.querySelector('textarea');
  const u = units.get(row.dataset.id);
  const text = area.value;
  if (!u || text === u.text) return drafts.delete(row.dataset.id);
  const before = u.text;
  const ids = [u.id, ...(row.dataset.twins === 'no' ? [] : twins(u).map((t) => t.id))];
  try {
    const got = await write(ids, before, text);
    if (area.value === text) {
      area.value = got.text;
      drafts.delete(u.id);
    }
    fit(area);
    document.querySelectorAll('.unit').forEach((other) => {
      if (other !== row && ids.includes(other.dataset.id) && !drafts.has(other.dataset.id)) other.querySelector('textarea').value = got.text;
    });
    hint('Saved.');
    if (row.querySelector('.more')) details(row);
  } catch (error) {
    if (error.units) fresh(error); // it changed in the file: this is what is there now
    details(row, error.units ? `${error.message} It now says: “${units.get(u.id)?.text ?? 'nothing here'}”. Press Escape for that, or save again to use yours.` : error.message);
  }
}
async function mark(list, yes) {
  const got = await api('done', { units: list.map(({ file, text }) => ({ file, text })), done: yes });
  done = new Set(got.done);
}

// ── the preview ─────────────────────────────────────────────────────────────────────────────────
const frame = $('frame');
let phone = false;
let picking = true;
const hint = (text) => ($('hint').textContent = text);
function size() {
  const { clientWidth: w, clientHeight: h } = $('stage');
  const width = phone ? 390 : Math.max(1280, w);
  const scale = phone ? Math.min(1, w / width, h / 700) : w / width;
  Object.assign(frame.style, { width: `${width}px`, height: `${h / scale}px`, transform: `scale(${scale})`, left: phone ? `${Math.max(0, (w - width * scale) / 2)}px` : 0 });
}
let coming; // what to do once the page is here
let y = 0;
async function visit(path, then) {
  coming = then;
  y = 0;
  $('open').href = path;
  $('film').hidden = path !== '/';
  if (path === '/contact/') {
    // It would leave at once for About.
    const html = await (await fetch(path)).text();
    livePage = pageAt(path);
    frame.srcdoc = html.replace(/<meta http-equiv="refresh"[^>]*>/, '');
    return;
  }
  frame.removeAttribute('srcdoc');
  if (frame.contentWindow.location.pathname === path) load();
  else frame.contentWindow.location.replace(path);
}
function load() {
  if (frame.hasAttribute('srcdoc')) return visit('/contact/', coming);
  if (frame.contentWindow.location.search) return frame.contentWindow.location.replace(frame.contentWindow.location.pathname);
  frame.contentWindow.location.reload();
}
function scan() {
  const doc = frame.contentDocument;
  if (!doc?.body || !livePage || !tracer) return;
  live = new Map();
  for (const place of tracer.run(doc, livePage).found) (live.get(place.unit.id) ?? live.set(place.unit.id, []).get(place.unit.id)).push(place);
  for (const [id, text] of drafts) for (const place of live.get(id) ?? []) show(place, units.get(id), text);
}
function arrive() {
  const win = frame.contentWindow;
  const doc = frame.contentDocument;
  if (!doc || win.location.href === 'about:blank') return;
  if (!frame.hasAttribute('srcdoc')) livePage = pageAt(win.location.pathname) ?? livePage;
  if (!doc.getElementById('words-style')) {
    const style = make('style', { id: 'words-style', textContent: '[data-words-on]{outline:3px solid #ff7c32!important;outline-offset:5px}html.words-pick,html.words-pick *{cursor:text!important}html.words-pick [data-words-over]{outline:2px dashed #ff7c32!important;outline-offset:3px}' });
    doc.head.append(style);
  }
  doc.documentElement.classList.toggle('words-pick', picking);
  if (y) win.scrollTo({ top: y, behavior: 'instant' });
  scan();
  const then = coming;
  coming = undefined;
  if (then) then();
  else if (chosen) light(chosen, false);
  // Followed a link in the preview: the texts follow.
  if (livePage && pageAt(at) && at !== livePage.path && !$('search').value && !document.activeElement?.matches('textarea')) {
    at = livePage.path;
    $('open').href = at;
    $('film').hidden = at !== '/';
    rail();
    draw();
  }
}
let wired;
function wire() {
  const doc = frame.contentDocument;
  if (!doc || wired === doc) return;
  wired = doc;
  const win = frame.contentWindow;
  win.addEventListener('scroll', () => (y = win.scrollY), { passive: true });
  doc.addEventListener('astro:page-load', () => ((y = 0), setTimeout(arrive, 50)));
  const over = (e) => {
    doc.querySelectorAll('[data-words-over]').forEach((el) => delete el.dataset.wordsOver);
    if (picking) (seat(under(e)) ?? {}).el?.setAttribute('data-words-over', '');
  };
  doc.addEventListener('pointerover', over);
  const stop = (e) => {
    if (!picking) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (e.type !== 'click') return;
    scan(); // what is there now, a script's words too
    const hit = seat(under(e));
    if (hit) find(hit.id, undefined, true);
    else hint('No editable text there. It may be part of a picture or a film.');
  };
  for (const type of ['click', 'pointerdown', 'mousedown', 'pointerup', 'mouseup']) win.addEventListener(type, stop, true);
}
const under = (e) => e.view.document.elementsFromPoint(e.clientX, e.clientY);
/** The text under the pointer: the innermost one, words before a picture's description. */
function seat(els) {
  let best;
  for (const [id, list] of live) {
    for (const place of list) {
      if (place.role === 'tab' || place.role === 'search') continue;
      for (const [depth, el] of els.entries()) {
        if (el === place.el || (depth === 0 && place.el.contains(el) && !place.attr)) {
          const score = depth + (el === place.el ? 0 : 0.5) + (place.attr ? 20 : 0);
          if (!best || score < best.score) best = { id, el: place.el, score };
        }
      }
    }
  }
  return best;
}
/** Marks a text on the page and brings it into view. */
function light(id, scroll = true) {
  const doc = frame.contentDocument;
  doc?.querySelectorAll('[data-words-on]').forEach((el) => delete el.dataset.wordsOn);
  let list = live.get(id);
  if (list?.some((p) => !p.el.isConnected)) {
    scan();
    list = live.get(id);
  }
  const u = units.get(id);
  if (!list) {
    return hint(u?.file.endsWith('opening.json') ? 'These words are in Home’s opening film. Press “Play the opening” to see them.' : 'Not on this page right now. It may appear only after a click or at another moment.');
  }
  if (list.every((p) => p.role === 'tab')) return hint('This is the page’s name in the browser’s tab.');
  if (list.every((p) => p.role === 'search')) return hint('This is what a search engine or a shared link says about the page.');
  for (const p of list) for (let up = p.el.parentElement; up; up = up.parentElement) if (up.tagName === 'DETAILS') up.open = true;
  const seen = list.filter((p) => p.el.checkVisibility?.() ?? true);
  const best = seen.find((p) => !p.attr) ?? seen[0];
  if (!best) return hint('On this page, but hidden at the moment.');
  best.el.dataset.wordsOn = '';
  if (scroll) best.el.scrollIntoView({ block: 'center', behavior: 'instant' });
  hint(best.role === 'picture' ? 'The marked picture’s description: read aloud, and shown if the picture doesn’t load.' : best.role === 'unseen' ? 'Heard by people who use a screen reader, not seen.' : '');
}

// ── going about ─────────────────────────────────────────────────────────────────────────────────
function select(row, scroll = true) {
  document.querySelectorAll('.unit.on').forEach((el) => {
    if (el === row) return;
    el.classList.remove('on');
    if (!el.querySelector('.bad')) el.querySelector('.more')?.remove();
  });
  row.classList.add('on');
  if (!row.querySelector('.more')) details(row);
  chosen = row.dataset.id;
  if (!scroll) return light(chosen, false);
  let page = pageAt(row.dataset.where);
  if (!page && row.dataset.where === 'shared') page = livePage;
  if (page && livePage?.path !== page.path) visit(page.path, () => light(row.dataset.id));
  else light(chosen);
}
function go(where) {
  $('search').value = '';
  at = where;
  chosen = undefined;
  rail();
  draw();
  $('desk').scrollTop = 0;
  hint('');
  if (pageAt(where)) visit(where);
  history.replaceState(null, '', `#${where}`);
}
/** To one text, wherever it is. */
function find(id, where, fromPage = false) {
  const here = document.querySelector(`.unit[data-id="${CSS.escape(id)}"]`);
  if (!here || where) {
    const to = where ?? (listOf(at).some((p) => p.id === id) ? at : every().find((w) => listOf(w).some((p) => p.id === id)));
    if (!to) {
      // Said by a script just now, and not known as words before: it joins its page.
      const page = livePage.path;
      places.get(page).push({ id, role: live.get(id)?.[0].role ?? 'label' });
      on.set(id, [page]);
      at = page;
    } else if (at !== to) at = to;
    filter = 'all';
    $('search').value = '';
    rail();
    draw();
  }
  const row = document.querySelector(`.unit[data-id="${CSS.escape(id)}"]`);
  if (!row) return;
  quietly = fromPage;
  row.querySelector('textarea').focus({ preventScroll: true });
  quietly = false;
  row.scrollIntoView({ block: 'center' });
}
let quietly = false;

$('list').addEventListener('focusin', (e) => {
  const row = e.target.closest('.unit');
  if (row && e.target.matches('textarea')) select(row, !quietly);
});
$('list').addEventListener('focusout', (e) => {
  if (e.target.matches('.unit textarea')) commit(e.target.closest('.unit'));
});
$('list').addEventListener('input', (e) => {
  if (!e.target.matches('.unit textarea')) return;
  const row = e.target.closest('.unit');
  const u = units.get(row.dataset.id);
  drafts.set(u.id, e.target.value);
  fit(e.target);
  sized(row);
  row.querySelector('.bad')?.remove();
  for (const place of live.get(u.id) ?? []) show(place, u, e.target.value);
});
$('list').addEventListener('keydown', (e) => {
  if (!e.target.matches('.unit textarea')) return;
  const row = e.target.closest('.unit');
  const u = units.get(row.dataset.id);
  if (e.key === 'Escape') {
    e.target.value = u.text;
    drafts.delete(u.id);
    for (const place of live.get(u.id) ?? []) show(place, u, u.text);
    fit(e.target);
    details(row);
  } else if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
    // Right, and on to the next.
    e.preventDefault();
    const rows = [...document.querySelectorAll('.unit')];
    commit(row).then(() => isDone(units.get(u.id)) || row.querySelector('.bad') || row.querySelector('.tick').click());
    rows[rows.indexOf(row) + 1]?.querySelector('textarea').focus();
  } else if (e.key === 'Enter' && !e.shiftKey && !u.text.includes('\n')) {
    e.preventDefault(); // these words have one line; Enter saves
    commit(row);
  }
});
$('list').addEventListener('click', async (e) => {
  if (!e.target.matches('.tick')) return;
  const row = e.target.closest('.unit');
  const yes = e.target.getAttribute('aria-pressed') !== 'true';
  try {
    await mark([units.get(row.dataset.id)], yes);
    document.querySelectorAll('.unit').forEach((el) => el.querySelector('.tick').setAttribute('aria-pressed', String(isDone(units.get(el.dataset.id)))));
    rail();
    if (!$('search').value) heading();
  } catch (error) {
    hint(error.message);
  }
});
let typing;
$('search').addEventListener('input', () => {
  clearTimeout(typing);
  typing = setTimeout(draw, 120);
});
addEventListener('keydown', (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key === 's') {
    e.preventDefault();
    const row = document.activeElement?.closest('.unit');
    if (row) commit(row);
  }
});
addEventListener('beforeunload', (e) => drafts.size && e.preventDefault());

const pair = (a, b, set) => {
  const turn = (first) => {
    $(a).setAttribute('aria-pressed', String(first));
    $(b).setAttribute('aria-pressed', String(!first));
    set(first);
  };
  $(a).onclick = () => turn(true);
  $(b).onclick = () => turn(false);
};
pair('wide', 'phone', (wide) => ((phone = !wide), size(), setTimeout(() => (scan(), chosen && light(chosen)), 300)));
pair('pick', 'use', (first) => {
  picking = first;
  frame.contentDocument?.documentElement.classList.toggle('words-pick', picking);
  frame.contentDocument?.querySelectorAll('[data-words-over]').forEach((el) => delete el.dataset.wordsOver);
});
$('reload').onclick = load;
$('film').onclick = () => {
  y = 0;
  frame.contentWindow.location.href = '/?opening';
};
frame.addEventListener('load', () => {
  wire();
  arrive();
});
new ResizeObserver(size).observe($('stage'));
const widen = (px) => document.body.style.setProperty('--view', `${Math.min(innerWidth - 560, Math.max(320, px))}px`);
$('drag').addEventListener('pointerdown', (e) => {
  $('drag').setPointerCapture(e.pointerId);
  document.body.classList.add('dragging');
  const move = (m) => widen(innerWidth - m.clientX);
  $('drag').addEventListener('pointermove', move);
  $('drag').addEventListener('lostpointercapture', () => {
    $('drag').removeEventListener('pointermove', move);
    document.body.classList.remove('dragging');
  }, { once: true });
});
$('drag').addEventListener('keydown', (e) => {
  const by = { ArrowLeft: 40, ArrowRight: -40 }[e.key];
  if (by) widen($('view').offsetWidth + by);
});

try {
  sessionStorage.setItem('opening-seen', '1'); // Home comes without its film, unless asked for
  data = await api('texts');
  learn(data.units);
  done = new Set(data.done);
  compared = new Set(data.compared);
  let n = 0;
  const failed = [];
  await Promise.all(data.pages.map(async (page) => {
    try {
      await survey(page);
    } catch {
      places.set(page.path, []);
      failed.push(page.name);
    }
    $('count').textContent = `${(n += 1)} of ${data.pages.length} pages`;
  }));
  sortOut();
  const asked = decodeURIComponent(location.hash.slice(1));
  go(pageAt(asked) || ['whole', 'shared', 'moments', 'unused', 'inventory', 'changes'].includes(asked) ? asked : '/');
  if (!pageAt(at)) visit('/');
  if (failed.length) hint(`Couldn’t read: ${failed.join(', ')}.`);
} catch (error) {
  $('name').textContent = 'The site’s texts couldn’t be read';
  $('count').textContent = `${error.message} Is the dev server running?`;
  console.error(error);
}
window.words = { places, lost, get live() { return live; }, get units() { return units; }, get shared() { return shared; }, get moments() { return moments; }, get unused() { return unused; } };
