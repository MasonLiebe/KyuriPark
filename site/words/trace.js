// Finds, for each text on a page, where it is written. Used on the pages' HTML (what is on each page,
// in reading order) and on the page in the preview (what to change as you type, what a click is on).

const DEAF = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'IFRAME', 'CANVAS']);
const INLINE = new Set(['B', 'I', 'EM', 'STRONG', 'SPAN', 'SMALL', 'A', 'BR', 'SUP', 'SUB', 'Q', 'CITE', 'CODE', 'MARK', 'ABBR', 'TIME', 'U', 'WBR']);
const TOKEN = /⟨[^⟩]*⟩/g;
const LINK = /\[([^\]\n]+)\]\(([^)\s]+)\)/g;
const EMPHASIS = /\*(\S(?:[^*\n]*\S)?)\*/g;
const pack = (s) => s.replace(/[\s\u00ad\u200b]+/g, '');
const letters = (s) => /[\p{L}\p{N}]/u.test(s);
const quote = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** A unit's words as a reader sees them (tokens stay). */
export const spoken = (u) => {
  let s = u.text;
  if (u.how === 'json' || u.how === 'string') s = s.replace(LINK, '$1').replace(EMPHASIS, '$1');
  if (u.tags) s = s.replace(/<br>/gi, '\n').replace(/<\/?[a-z][\w-]*>/gi, '');
  return s;
};

export class Tracer {
  constructor(units) {
    this.exact = new Map();
    this.shapes = []; // with tokens: matched as patterns
    this.pieces = []; // may be a part of a longer text
    for (const u of units) {
      if (u.tech && !u.written) continue;
      const s = spoken(u);
      if (u.tokens?.length && TOKEN.test(s)) {
        TOKEN.lastIndex = 0;
        const parts = s.split(TOKEN).map(pack);
        if (parts.some((p) => /\p{L}{2}/u.test(p))) this.shapes.push([new RegExp(`^${parts.map(quote).join('(.*?)')}$`, 'su'), u, parts.join('').length]);
        for (const part of s.split(TOKEN)) if (u.written && /\p{L}{3}/u.test(part)) this.pieces.push([part.replace(/\s+/g, ' ').trim(), u]);
        continue;
      }
      TOKEN.lastIndex = 0;
      const key = pack(s);
      if (!key) continue;
      (this.exact.get(key) ?? this.exact.set(key, []).get(key)).push(u);
      if (u.written && key.length > 2) this.pieces.push([s.replace(/\s+/g, ' ').trim(), u]);
    }
    this.shapes.sort((a, b) => b[2] - a[2]);
    this.pieces.sort((a, b) => b[0].length - a[0].length);
  }

  /** page: { files, scope, proto }. Gives the places in reading order, and the words that were not found. */
  run(doc, page) {
    const files = new Set(page.files);
    const near = (list) => {
      const here = list.filter((u) => files.has(u.file) || (!page.proto && !u.file.startsWith('assets/prototypes/')));
      const mine = here.filter((u) => files.has(u.file) || u.file.startsWith('content/'));
      return mine.length ? mine : here;
    };
    const whole = (text, sure = false) => {
      const key = pack(text);
      const exact = near((this.exact.get(key) ?? []).filter((u) => !sure || u.written));
      if (exact.length) return exact;
      if (!/\p{L}/u.test(key)) return [];
      // What the page fills in is short beside the words around it: "of ⟨20⟩" is not "of 20 would first fix…".
      const shaped = this.shapes.filter(([re, u, size]) => (!sure || u.written) && key.length - size <= Math.max(12, size * 2) && re.test(key));
      const best = near(shaped.map(([, u]) => u));
      return best.length ? [best[0]] : [];
    };
    const found = [];
    const lost = [];
    const add = (list, at) => found.push({ list, ...at });

    const parts = (text, at) => {
      let rest = text.replace(/\s+/g, ' ');
      const got = [];
      for (const [piece, u] of this.pieces) {
        if (piece.length > rest.length || !near([u]).length) continue;
        let i = rest.indexOf(piece);
        if (i < 0) i = rest.toLowerCase().indexOf(piece.toLowerCase());
        if (i < 0 || /[\p{L}\p{N}]/u.test(rest[i - 1] ?? '') || /[\p{L}\p{N}]/u.test(rest[i + piece.length] ?? '')) continue;
        const twins = near((this.exact.get(pack(piece)) ?? [u]).filter((v) => v.written));
        got.push([i, twins.length ? twins : [u]]);
        rest = rest.slice(0, i) + '\u0001'.repeat(piece.length) + rest.slice(i + piece.length);
      }
      got.sort((a, b) => a[0] - b[0]).forEach(([, list]) => add(list, { ...at, part: true }));
      const left = rest.replace(/\u0001+/g, ' ').trim();
      if (/\p{L}{2}/u.test(left)) lost.push({ text: got.length ? left : text.trim(), ...at });
    };
    const attrs = (el) => {
      for (const { name, value } of [...el.attributes]) {
        if (!letters(value) || /^(class|id|style|href|src|srcset|d|content)$/.test(name) || name.startsWith('data-astro')) continue;
        const heard = /^(alt|aria-label|title|placeholder)$/.test(name);
        const list = whole(value, !heard);
        const at = { el, attr: name, role: name === 'alt' ? 'picture' : 'unseen' };
        if (list.length) add(list, at);
        else if (heard && value.trim()) parts(value, at);
      }
    };
    const textOf = (n) => (n.nodeType === 3 ? n.data : n.nodeType !== 1 || DEAF.has(n.tagName.toUpperCase()) ? '' : [...n.childNodes].map(textOf).join(''));
    const role = (el) => {
      if (el.closest('.visually-hidden, .skip-link')) return 'unseen';
      const h = el.closest('h1,h2,h3,h4,summary,button,a,p,li,dt,dd,figcaption,label,th,td,text');
      return { H1: 'title', H2: 'heading', H3: 'heading', H4: 'heading', SUMMARY: 'heading', BUTTON: 'button', A: 'link', P: 'paragraph' }[h?.tagName.toUpperCase()] ?? 'label';
    };
    const deepAttrs = (el) => el.querySelectorAll('*').forEach((c) => attrs(c));
    const walk = (el) => {
      if (DEAF.has(el.tagName.toUpperCase())) return;
      attrs(el);
      const kids = [...el.childNodes].filter((n) => n.nodeType === 1 || (n.nodeType === 3 && n.data.trim()));
      if (!kids.length) return;
      const all = textOf(el);
      if (!letters(all)) return kids.forEach((k) => k.nodeType === 1 && walk(k));
      // The whole of it, unless one child alone holds it all: then that child.
      const full = kids.filter((k) => letters(textOf(k)) || textOf(k).trim());
      if (full.length > 1 && all.length < 4000) {
        const list = whole(all);
        if (list.length) {
          add(list, { el, role: role(el) });
          return deepAttrs(el);
        }
      }
      // Several texts run on in one paragraph, across its links: each keeps its share of it.
      if (full.length > 1 && all.length < 4000 && kids.every((k) => k.nodeType === 3 || INLINE.has(k.tagName.toUpperCase()))) {
        const [f, l] = [found.length, lost.length];
        parts(all, { el, within: true, role: role(el) });
        const got = found.slice(f);
        if (lost.length === l && got.length && got.some((g) => !kids.some((k) => pack(textOf(k)).includes(pack(spoken(g.list[0])))))) return deepAttrs(el);
        found.length = f;
        lost.length = l;
      }
      let run = [];
      const flush = () => {
        const holding = run.filter((k) => textOf(k).trim());
        if (holding.length > 1 && holding.length < full.length) {
          const list = whole(run.map(textOf).join(''));
          if (list.length) {
            add(list, { el, nodes: run, role: role(el) });
            run.forEach((k) => k.nodeType === 1 && (attrs(k), deepAttrs(k)));
            run = [];
            return;
          }
        }
        run.forEach(one);
        run = [];
      };
      const one = (k) => {
        if (k.nodeType === 1) return walk(k);
        if (!letters(k.data)) return;
        const at = { el, nodes: [k], role: role(el) };
        const list = whole(k.data);
        if (list.length) add(list, at);
        else if (/\p{L}/u.test(k.data)) parts(k.data, at);
      };
      for (const k of kids) {
        if (k.nodeType === 3 || INLINE.has(k.tagName.toUpperCase())) run.push(k);
        else {
          flush();
          walk(k);
        }
      }
      flush();
    };

    const title = doc.querySelector('head > title');
    const said = (value, at) => {
      const list = whole(value);
      if (list.length) add(list, at);
      else if (value.trim()) parts(value, at);
    };
    if (title) said(title.textContent, { el: title, role: 'tab' });
    const about = doc.querySelector('meta[name=description]');
    if (about) said(about.content, { el: about, attr: 'content', role: 'search' });
    const shared = doc.querySelector('meta[property="og:image:alt"]');
    if (shared) said(shared.content, { el: shared, attr: 'content', role: 'unseen' });
    if (doc.body) walk(doc.body);

    // The same words may be written in several places. The likeliest is where the page's other words come
    // from: first by what is certain on this page, then the one nearest after the last in the same place.
    const home = (u) => `${u.file}#${u.scope ?? ''}`;
    const votes = new Map();
    for (const f of found) if (f.list.length === 1) votes.set(home(f.list[0]), (votes.get(home(f.list[0])) ?? 0) + 1);
    const seat = new Map();
    let last;
    for (const f of found) {
      const score = (u) => {
        const after = seat.get(home(u)) ?? -1;
        const gap = u.n - after;
        return (home(u) === page.scope ? 50 : 0) + (page.keys?.includes(u.key) ? 10 : 0) + Math.min(votes.get(home(u)) ?? 0, 40) + (last && home(last) === home(u) ? 45 : 0) + (gap > 0 ? 8 / gap : -4) + (u.written ? 2 : 0);
      };
      f.unit = f.list.length === 1 ? f.list[0] : f.list.reduce((a, b) => (score(b) > score(a) ? b : a));
      delete f.list;
      if (!f.attr) {
        seat.set(home(f.unit), f.unit.n);
        last = f.unit;
      }
    }
    return { found, lost };
  }
}

const escape = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** Shows a unit's new words at one place of the page, before they are saved. */
export function show(place, u, text) {
  const doc = place.el.ownerDocument;
  if (place.within) {
    // Its share of the paragraph, taken out by its words, then as any other run of nodes.
    const want = pack(spoken({ ...u, text: place.now ?? u.text }));
    const chars = [];
    const texts = doc.createTreeWalker(place.el, 4);
    while (texts.nextNode()) [...texts.currentNode.data].reduce((i, c) => (pack(c) && chars.push([c, texts.currentNode, i, i + c.length]), i + c.length), 0);
    const i = chars.map(([c]) => c).join('').indexOf(want);
    const n = [...want].length;
    if (i < 0 || !n) return;
    const range = doc.createRange();
    range.setStart(chars[i][1], chars[i][2]);
    range.setEnd(chars[i + n - 1][1], chars[i + n - 1][3]);
    const taken = range.extractContents();
    place.nodes = [...taken.childNodes];
    range.insertNode(taken);
    place.within = place.part = false;
  }
  if (place.now === undefined) place.now = u.text;
  const old = place.now;
  if (old === text) return;
  const values = {};
  const current = place.attr ? place.el.getAttribute(place.attr) : place.nodes ? place.nodes.map((n) => n.textContent).join('') : place.el.textContent;
  if (u.tokens?.length && !place.part) {
    const s = spoken({ ...u, text: old });
    const names = s.match(TOKEN) ?? [];
    const m = new RegExp(`^\\s*${s.trim().split(TOKEN).map((p) => quote(p).replace(/\s+/g, '\\s*')).join('([\\s\\S]*?)')}\\s*$`, 'u').exec(current);
    names.forEach((name, i) => (values[name] = m?.[i + 1] ?? ''));
  }
  const fill = (s) => s.replace(TOKEN, (t) => values[t] ?? '');
  const plain = (s) => fill(spoken({ ...u, text: s }));
  if (place.part) {
    // Only its share of a longer text: what is before and after stays.
    const swap = (s) => {
      let i = s.indexOf(old.trim());
      if (i < 0) i = s.toLowerCase().indexOf(old.trim().toLowerCase());
      return i < 0 || !old.trim() ? undefined : s.slice(0, i) + text.trim() + s.slice(i + old.trim().length);
    };
    const next = swap(current);
    if (next === undefined) return;
    if (place.attr) place.el.setAttribute(place.attr, next);
    else if (place.nodes) place.nodes[0].data = next;
    else place.el.textContent = next;
  } else if (place.attr) place.el.setAttribute(place.attr, plain(text));
  else if (place.el.tagName === 'TITLE') place.el.textContent = plain(text);
  else {
    // The tags on the page keep their classes and addresses.
    const nodes = place.nodes ?? [...place.el.childNodes];
    place.tags ??= nodes.flatMap((n) => (n.nodeType === 1 ? [n, ...n.querySelectorAll('*')] : [])).reduce((all, el) => {
      const bare = el.cloneNode(false);
      (all[el.localName] ??= []).push(bare.outerHTML.replace(/<\/[^>]+>$/, ''));
      return all;
    }, {});
    const left = Object.fromEntries(Object.entries(place.tags).map(([k, v]) => [k, [...v]]));
    let html = escape(text).replace(TOKEN, (t) => escape(values[t] ?? ''));
    if (u.tags) html = html.replace(/&lt;(\/?)([a-z][\w-]*)&gt;/gi, (all, close, name) => (!INLINE.has(name.toUpperCase()) ? all : close ? `</${name}>` : (left[name]?.shift() ?? `<${name}>`)));
    else html = html.replace(LINK, (_, label) => `${left.a?.shift() ?? '<a>'}${label}</a>`).replace(EMPHASIS, '<em>$1</em>').replace(/\n/g, '<br>');
    const lead = /^\s*/.exec(nodes[0]?.data ?? '')[0];
    const tail = /\s*$/.exec(nodes.at(-1)?.data ?? '')[0];
    const box = doc.createElement('template');
    box.innerHTML = html;
    const fresh = [doc.createTextNode(lead), ...box.content.childNodes, doc.createTextNode(tail)];
    if (!place.nodes) place.el.replaceChildren(...fresh);
    else {
      place.nodes[0].before(...fresh);
      place.nodes.forEach((n) => n.remove());
      place.nodes = fresh;
    }
  }
  place.now = text;
}
