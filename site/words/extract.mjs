// Every piece of text in the site's sources, each with the exact place it is written, so the editor
// (words/server.mjs, served at /words/ in dev) can show it and write it back.
//
// A unit is one run of words: a JSON string, a string in code, an attribute, or an element's text with
// its inline tags. What is code inside a run ({price}, ${name}) is shown as a token, ⟨price⟩, that has
// to stay; tags are shown bare, and get their own attributes back when the run is written.
import fs from 'node:fs';
import path from 'node:path';
import ts from 'typescript';

const INLINE = new Set(['b', 'i', 'em', 'strong', 'span', 'small', 'a', 'br', 'sup', 'sub', 'q', 'cite', 'code', 'mark', 'abbr', 'time', 'u', 'wbr']);
const VOID = new Set(['br', 'wbr', 'img', 'input', 'meta', 'link', 'hr', 'source', 'area', 'col', 'track', 'embed', 'base']);
/** Attributes that never hold words. */
const DEAF = /^(class|className|id|href|src|srcset|sizes|d|viewBox|style|type|rel|as|for|name|role|loading|fetchpriority|points|transform|fill|stroke.*|width|height|lang|charset|http-equiv|property|autocomplete|autocapitalize|decoding|slot|aria-(hidden|labelledby|describedby|controls|live|pressed|expanded|current)|data-on|data-step|.*:.*|on[a-z]+|x\d?|y\d?|r|cx|cy|rx|ry|offset|preload|crossorigin|media|inputmode|enterkeyhint|tabindex|method|action|target|poster|film|mark|mode|ratio|xmlns)$/i;
/** JSON keys that hold names of files, layouts and addresses, not words. */
const TECH = new Set(['id', 'src', 'slug', 'page', 'url', 'href', 'poster', 'start', 'motion', 'cell', 'cellMotion', 'ground', 'grade', 'fit', 'ratio', 'position', 'focus', 'scale', 'cycle', 'category', 'thing', 'figure', 'portrait', 'image', 'project', 'siteUrl', 'linkedin', 'github', 'resume', 'lamp', 'large', 'medium', 'small', 'first', 'still', 'av1']);

const letters = (s) => (s.match(/\p{L}/gu) ?? []).length;
const bare = (s) => s.replace(/⟨[^⟩]*⟩/g, '').replace(/<[^>]*>/g, '');
export function looksWritten(raw) {
  const s = bare(raw).trim();
  if (letters(s) < 2) return false;
  if (/^(https?:|mailto:|\/|\.{1,2}\/|#|\.|\[|--|@|\()/.test(s) || /[{}=<>|\\]|;(?! \p{L})|[\w-]+:[^;]*;|::|=>|\bvar\(|\d(px|vw|vh|rem|em|ms|deg)\b/u.test(s)) return false;
  if (/\.(jpe?g|png|mp4|webp|webm|svg|woff2|js|css|json|pdf|bin|html)$/i.test(s)) return false;
  if ((s.match(/[\d.,-]/g) ?? []).length > letters(s)) return false;
  if (/^(Enter|Escape|Tab|Home|End|Space|Apple|Backspace|Delete|Shift|Meta|Alt|Control|GET|HEAD|POST|Arrow\w+|Page(Up|Down))$/.test(s)) return false;
  if (/\s/.test(s)) return /^[\p{Lu}\d“"'‘(₩$*]/u.test(s) || /[.?!…,:]$/.test(s) || /[’“”]/.test(s);
  return /^\p{Lu}[\p{Ll}’-]+[.?!…]?$/u.test(s) || /[\u3130-\u318f\uac00-\ud7af]/.test(s);
}

const NAMED = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0', rsquo: '’', lsquo: '‘', ldquo: '“', rdquo: '”', mdash: '—', ndash: '–', hellip: '…', middot: '·', times: '×', rarr: '→', larr: '←', copy: '©', shy: '\u00ad' };
const decode = (s) =>
  s.replace(/&(#x[\da-f]+|#\d+|\w+);/gi, (all, e) =>
    e[0] === '#' ? String.fromCodePoint(/^#x/i.test(e) ? parseInt(e.slice(2), 16) : Number(e.slice(1))) : (NAMED[e] ?? all),
  );
const squash = (s) => s.replace(/[ \t\r\n]+/g, ' ');
const short = (code) => {
  const s = squash(code).trim().replace(/[⟨⟩]/g, '');
  return s.length > 32 ? `${s.slice(0, 31)}…` : s;
};

/** Collects a run: words, tags and code in their order. */
class Run {
  text = '';
  tokens = []; // [shown, source]
  opens = {}; // tag name → its opening tags as written, in order
  words(s, html = true) {
    this.text += html ? decode(squash(s)) : s;
  }
  code(source, shown = short(source)) {
    let token = `⟨${shown}⟩`;
    for (let n = 2; this.tokens.some(([t]) => t === token); n += 1) token = `⟨${shown} ${n}⟩`;
    this.tokens.push([token, source]);
    this.text += token;
  }
  tag(source) {
    const [, close, name] = /^<(\/?)([\w.:-]+)/.exec(source);
    if (!close) (this.opens[name] ??= []).push(source);
    this.text += close ? `</${name}>` : `<${name}>`;
  }
}

const problem = (message) => Object.assign(new Error(message), { user: true });

/** The run as source again. Escapes the words, gives tags and tokens back what they stood for. */
function writeRun(text, unit, escape) {
  const { tokens = [], opens = {} } = unit;
  for (const [token] of tokens) {
    if (text.split(token).length !== 2) throw problem(`Keep ${token} in the text, once: the page fills it in.`);
  }
  const left = Object.fromEntries(Object.entries(opens).map(([k, v]) => [k, [...v]]));
  const stack = [];
  const out = text
    .split(/(⟨[^⟩]*⟩|<\/?[a-z][\w-]*>)/gi)
    .map((part) => {
      const token = tokens.find(([t]) => t === part);
      if (token) return token[1];
      const tag = unit.tags && /^<(\/?)([\w-]+)>$/.exec(part);
      if (!tag) return escape(part);
      const [, close, name] = tag;
      if (!INLINE.has(name.toLowerCase())) throw problem(`<${name}> can’t be used inside this text.`);
      if (close) {
        if (stack.pop() !== name) throw problem(`</${name}> closes something that isn’t open.`);
        return part;
      }
      if (!VOID.has(name)) stack.push(name);
      return left[name]?.shift() ?? (VOID.has(name) ? `<${name} />` : part);
    })
    .join('');
  if (stack.length) throw problem(`<${stack.at(-1)}> isn’t closed.`);
  return out;
}

const htmlEscape = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const WRITE = {
  json: (text) => JSON.stringify(text),
  jsx: (text, unit) => writeRun(text, unit, (s) => htmlEscape(s).replace(/\{/g, '&#123;').replace(/\}/g, '&#125;')),
  html: (text, unit) => writeRun(text, unit, htmlEscape),
  attr: (text, unit) => unit.quote + text.replace(/&/g, '&amp;').replaceAll(unit.quote, unit.quote === '"' ? '&quot;' : '&#39;') + unit.quote,
  string: (text, unit) =>
    unit.quote + text.replace(/\\/g, '\\\\').replaceAll(unit.quote, `\\${unit.quote}`).replace(/\n/g, '\\n').replace(/\r/g, '') + unit.quote,
  template: (text, unit) => `\`${writeRun(text, unit, (s) => s.replace(/\\/g, '\\\\').replace(/`/g, '\\`').replace(/\$\{/g, '\\${'))}\``,
};
export const toSource = (unit, text) => WRITE[unit.how](text, unit);

// ── JSON ────────────────────────────────────────────────────────────────────────────────────────
function fromJson(source) {
  const units = [];
  const root = ts.parseJsonText('x.json', source);
  const walk = (node, at) => {
    if (ts.isObjectLiteralExpression(node)) for (const p of node.properties) walk(p.initializer, [...at, p.name.text]);
    else if (ts.isArrayLiteralExpression(node)) node.elements.forEach((el, i) => walk(el, [...at, i]));
    else if (ts.isStringLiteral(node)) {
      const text = node.text;
      const key = at.findLast((k) => typeof k === 'string') ?? '';
      const file = /^(https?:|\/)|\.(jpe?g|png|mp4|webp|svg|pdf)$/i.test(text) || /^\s*<(path|svg|g|circle)\b/.test(text);
      if (!text.trim() || file || !/[\p{L}\p{N}]/u.test(text)) return;
      const plainKey = !TECH.has(key) && !(key === 'type' && /^[a-z]+$/.test(text)) && !(['date', 'year', 'box', 'at', 'to'].includes(key) && !letters(text));
      units.push({ path: at.join('.'), how: 'json', text, start: node.getStart(root), end: node.end, scope: typeof at[0] === 'number' ? `${at[0]}` : '', key, written: plainKey && letters(text) > 0, tech: TECH.has(key) });
    }
  };
  walk(root.statements[0].expression, []);
  return units;
}

// ── code, and Astro's templates read as TSX ─────────────────────────────────────────────────────
function fromCode(source, { tsx, base = 0, whole = source }) {
  const units = [];
  const compared = new Set();
  const root = ts.createSourceFile(tsx ? 'x.tsx' : 'x.ts', source, ts.ScriptTarget.Latest, true, tsx ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
  const add = (unit) => units.push({ ...unit, start: unit.start + base, end: unit.end + base });
  const raw = (a, b) => whole.slice(a + base, b + base);

  const isInline = (child) => {
    if (ts.isJsxText(child) || ts.isJsxExpression(child)) return true;
    const open = ts.isJsxElement(child) ? child.openingElement : ts.isJsxSelfClosingElement(child) ? child : undefined;
    if (!open || !INLINE.has(open.tagName.getText(root))) return false;
    return ts.isJsxSelfClosingElement(child) || child.children.every(isInline);
  };
  const gather = (node, run) => {
    if (ts.isJsxText(node)) run.words(raw(node.pos, node.end));
    else if (ts.isJsxExpression(node)) {
      if (!node.expression) return run.code(raw(node.pos, node.end), 'note');
      const only = ts.isStringLiteral(node.expression) && !node.expression.text.trim() ? 'space' : undefined;
      run.code(raw(node.pos, node.end), only ?? short(node.expression.getText(root)));
    } else if (ts.isJsxSelfClosingElement(node)) run.tag(raw(node.getStart(root), node.end));
    else {
      run.tag(raw(node.openingElement.getStart(root), node.openingElement.end));
      node.children.forEach((c) => gather(c, run));
      run.tag(raw(node.closingElement.getStart(root), node.closingElement.end));
    }
  };
  const hasWords = (n) => ts.isJsxText(n) && /[\p{L}\p{N}]/u.test(n.text);
  /** The element's children: runs of words with inline tags are units; the rest is walked. */
  const children = (list, parent) => {
    let run = [];
    const flush = () => {
      while (run.length && ts.isJsxText(run[0]) && !run[0].text.trim()) run.shift();
      while (run.length && ts.isJsxText(run.at(-1)) && !run.at(-1).text.trim()) run.pop();
      const direct = run.some(hasWords);
      if (direct) {
        const [first, last] = [run[0], run.at(-1)];
        const lead = ts.isJsxText(first) ? first.text.length - first.text.trimStart().length : 0;
        const tail = ts.isJsxText(last) ? last.text.length - last.text.trimEnd().length : 0;
        const made = new Run();
        run.forEach((c) => gather(c, made));
        add({ how: 'jsx', tags: true, text: made.text.trim(), tokens: made.tokens, opens: made.opens, start: first.pos + lead, end: last.end - tail, key: parent, written: true });
        for (const c of run) inCode(c);
      } else run.forEach(walk);
      run = [];
    };
    for (const child of list) {
      if (isInline(child)) run.push(child);
      else {
        flush();
        walk(child);
      }
    }
    flush();
  };
  /** Inside a run its words are taken already; its code and its tags' attributes are not. */
  const inCode = (n) => {
    if (ts.isJsxText(n)) return;
    if (ts.isJsxElement(n)) {
      walk(n.openingElement);
      n.children.forEach(inCode);
    } else walk(n);
  };

  const skip = (node) => {
    const p = node.parent;
    if (ts.isImportDeclaration(p) || ts.isExportDeclaration(p) || ts.isExternalModuleReference(p) || ts.isLiteralTypeNode(p)) return true;
    if ((ts.isPropertyAssignment(p) || ts.isPropertySignature(p) || ts.isPropertyDeclaration(p)) && p.name === node) return true;
    if (ts.isElementAccessExpression(p) && p.argumentExpression === node) return true;
    if (ts.isCaseClause(p)) return true;
    for (let up = p; up && !ts.isBlock(up); up = up.parent) {
      if (ts.isThrowStatement(up)) return true;
      if (ts.isCallExpression(up) && /^(console\.|import$|require$)/.test(up.expression.getText(root))) return true;
    }
    return false;
  };
  const quiet = (node) => {
    const p = node.parent;
    if (ts.isCallExpression(p) || ts.isNewExpression(p)) {
      const f = p.expression.getText(root);
      const at = p.arguments?.indexOf(node) ?? -1;
      if (/setAttribute$/.test(f)) return at === 0 || DEAF.test(p.arguments[0].text ?? '');
      return /(querySelector(All)?|closest|matches|matchMedia|getElementById|addEventListener|removeEventListener|createElement(NS)?|getContext|classList\.\w+|getPropertyValue|setProperty|includes|startsWith|endsWith|split|join|indexOf|replace|getAttribute|hasAttribute|Event|query|part)$/.test(f);
    }
    return false;
  };
  const keyOf = (node) => {
    const p = node.parent;
    if (ts.isPropertyAssignment(p) || ts.isVariableDeclaration(p) || ts.isJsxAttribute(p)) return p.name.getText(root);
    if (ts.isBinaryExpression(p)) return p.left.getText(root).split('.').at(-1);
    return '';
  };
  const literal = (node) => {
    const p = node.parent;
    if (ts.isBinaryExpression(p) && /^[!=]==?$/.test(p.operatorToken.getText(root))) {
      if (ts.isStringLiteral(node)) compared.add(node.text);
      return;
    }
    if (skip(node)) return;
    const [start, end] = [node.getStart(root), node.end];
    const key = keyOf(node);
    if (ts.isTemplateExpression(node)) {
      const run = new Run();
      run.words(node.head.text, false);
      for (const span of node.templateSpans) {
        run.code(`\${${span.expression.getText(root)}}`, short(span.expression.getText(root)));
        run.words(span.literal.text, false);
      }
      if (letters(bare(run.text)) > 1) add({ how: 'template', text: run.text, tokens: run.tokens, start, end, key, written: !quiet(node) && !DEAF.test(key) && looksWritten(run.text) });
      return;
    }
    if (!/[\p{L}\p{N}]/u.test(node.text)) return;
    const attr = ts.isJsxAttribute(p);
    if (attr && DEAF.test(key)) return;
    const quote = source[start];
    add({ how: attr ? 'attr' : quote === '`' ? 'template' : 'string', quote, text: attr ? decode(raw(start + 1, end - 1)) : node.text, start, end, key, attr, written: !quiet(node) && looksWritten(node.text) });
  };
  function walk(node) {
    if (ts.isJsxElement(node)) {
      walk(node.openingElement);
      return children(node.children, node.openingElement.tagName.getText(root));
    }
    if (ts.isJsxFragment(node)) return children(node.children, '');
    if (ts.isTemplateExpression(node)) {
      literal(node);
      for (const span of node.templateSpans) walk(span.expression);
      return;
    }
    if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) return literal(node);
    if (ts.isTypeNode(node)) return;
    ts.forEachChild(node, walk);
  }
  walk(root);
  return { units, compared, errors: root.parseDiagnostics.map((d) => ts.flattenDiagnosticMessageText(d.messageText, ' ')) };
}

const blank = (s) => s.replace(/[^\n]/g, ' ');
/** <script> and <style> taken out (same length), the scripts given back to be read as code. */
function takeScripts(source) {
  const scripts = [];
  const rest = source.replace(/(<(script|style)\b[^>]*>)([\s\S]*?)(<\/\2>)/gi, (all, open, name, body, close, at) => {
    if (name.toLowerCase() === 'script' && !/type="application\/(ld\+)?json"/.test(open)) scripts.push([at + open.length, body]);
    return blank(all);
  });
  return { rest, scripts };
}

function fromAstro(source) {
  const fence = /^---\r?\n([\s\S]*?)\r?\n---/.exec(source);
  const units = [];
  const compared = new Set();
  const errors = [];
  const take = (r) => {
    units.push(...r.units);
    r.compared.forEach((c) => compared.add(c));
    errors.push(...r.errors);
  };
  if (fence) take(fromCode(fence[1], { base: source.indexOf(fence[1], 3), whole: source, tsx: false }));
  const from = fence ? fence[0].length : 0;
  const { rest, scripts } = takeScripts(source.slice(from));
  const body = rest.replace(/<!doctype[^>]*>/gi, blank).replace(/<!--[\s\S]*?-->/g, blank);
  take(fromCode(`<>${body}</>`, { base: from - 2, whole: source, tsx: true }));
  for (const [at, code] of scripts) take(fromCode(code, { base: from + at, whole: source, tsx: false }));
  return { units, compared, errors };
}

// ── plain HTML (the prototypes) ─────────────────────────────────────────────────────────────────
function fromHtml(source) {
  const { rest, scripts } = takeScripts(source);
  const html = rest.replace(/<!--[\s\S]*?-->/g, blank).replace(/<!doctype[^>]*>/gi, blank);
  const units = [];
  const parts = [...html.matchAll(/<\/?([a-z][\w-]*)\b(?:"[^"]*"|'[^']*'|[^>"'])*>|[^<]+/gi)].map((m) => ({ s: m[0], at: m.index, name: m[1]?.toLowerCase() }));
  let run = [];
  let parent = '';
  const flush = () => {
    // A tag left open or closed at either end belongs to what is around the run, not to it.
    const depth = [];
    const keep = new Set();
    run.forEach((p, i) => {
      if (!p.name || VOID.has(p.name)) return keep.add(i);
      if (p.s[1] !== '/') return depth.push(i);
      const open = depth.pop();
      if (open !== undefined && run[open].name === p.name) keep.add(open).add(i);
    });
    let piece = [];
    const pieces = [piece];
    run.forEach((p, i) => (keep.has(i) ? piece.push(p) : pieces.push((piece = []))));
    // Words only inside its tags: each tag's words are a text of their own.
    const split = (list) => {
      let open = 0;
      const top = [];
      list.forEach((p, i) => {
        if (p.name && !VOID.has(p.name)) {
          if (p.s[1] === '/') open -= 1;
          if (!open) top.push(i);
          if (p.s[1] !== '/') open += 1;
        }
      });
      open = 0;
      const direct = list.some((p) => {
        if (p.name && !VOID.has(p.name)) open += p.s[1] === '/' ? -1 : 1;
        return !p.name && !open && /[\p{L}\p{N}]/u.test(decode(p.s));
      });
      if (direct || !top.length) return [list];
      const out = [];
      for (let i = 0; i < top.length; i += 2) out.push(...split(list.slice(top[i] + 1, top[i + 1])));
      return out;
    };
    for (let list of pieces.flatMap(split)) {
      while (list.length && !list[0].name && !list[0].s.trim()) list = list.slice(1);
      while (list.length && !list.at(-1).name && !list.at(-1).s.trim()) list = list.slice(0, -1);
      if (!list.some((p) => !p.name && /[\p{L}\p{N}]/u.test(decode(p.s)))) continue;
      const made = new Run();
      for (const p of list) (p.name ? made.tag(p.s) : made.words(p.s));
      const [a, z] = [list[0], list.at(-1)];
      const start = a.at + (a.name ? 0 : a.s.length - a.s.trimStart().length);
      const end = z.at + (z.name ? z.s.length : z.s.trimEnd().length);
      units.push({ how: 'html', tags: true, text: made.text.trim(), tokens: [], opens: made.opens, start, end, key: parent, written: letters(bare(made.text)) > 0 });
    }
    run = [];
  };
  for (const p of parts) {
    if (p.name) {
      for (const m of p.s.matchAll(/\s([\w:-]+)=("([^"]*)"|'([^']*)')/g)) {
        const value = m[3] ?? m[4];
        if (DEAF.test(m[1]) || !/\p{L}/u.test(value)) continue;
        const start = p.at + m.index + m[0].length - m[2].length;
        units.push({ how: 'attr', attr: true, quote: m[2][0], text: decode(value), start, end: start + m[2].length, key: m[1], written: looksWritten(decode(value)) });
      }
    }
    if (!p.name || INLINE.has(p.name)) run.push(p);
    else {
      flush();
      if (p.s[1] !== '/') parent = p.name;
    }
  }
  flush();
  const compared = new Set();
  for (const [at, code] of scripts) {
    const r = fromCode(code, { base: at, whole: source, tsx: false });
    units.push(...r.units);
    r.compared.forEach((c) => compared.add(c));
  }
  return { units, compared, errors: [] };
}

/** The units of one file. Their ids hold while only words change. */
export function read(file, source) {
  const ext = path.extname(file);
  const { units, compared = new Set(), errors = [] } =
    ext === '.json' ? { units: fromJson(source) } : ext === '.astro' ? fromAstro(source) : ext === '.html' ? fromHtml(source) : fromCode(source, { tsx: false });
  units.sort((a, b) => a.start - b.start || b.end - a.end);
  units.forEach((u, i) => {
    u.id = `${file}#${u.path ?? i}`;
    u.file = file;
    u.line = source.slice(0, u.start).split('\n').length;
  });
  return { units, compared, errors };
}

function walkDir(dir, ok) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const full = path.join(dir, e.name);
    return e.isDirectory() ? walkDir(full, ok) : ok.test(e.name) ? [full] : [];
  });
}
/** Every file that can hold words, relative to the repository. */
export function sources(repo) {
  const src = path.join(repo, 'site', 'src');
  const code = walkDir(src, /\.(astro|ts|js|json)$/).filter((f) => !/content\.config\.ts$|robots\.txt\.ts$|\.d\.ts$/.test(f));
  // JSON the pages take from ../assets (the films' subtitles).
  const taken = new Set();
  for (const file of code) {
    if (file.endsWith('.json')) continue;
    for (const m of fs.readFileSync(file, 'utf8').matchAll(/from '([^']*assets\/[^']*\.json)'/g)) taken.add(path.resolve(path.dirname(file), m[1]));
  }
  return [
    ...walkDir(path.join(repo, 'content'), /\.json$/),
    ...code,
    ...taken,
    ...walkDir(path.join(repo, 'assets', 'prototypes'), /\.(html|js)$/),
    path.join(repo, 'assets', 'js', 'lock.js'),
  ].filter((f) => fs.existsSync(f)).map((f) => path.relative(repo, f));
}
