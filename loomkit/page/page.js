/* Loom's page: a thin client. The server answers with data (the same data the commands print from); this script draws it.
   It knows engine words only (deliverable, kind, status, gate, judgment card, block, entry): kind names, prefixes, statuses,
   section titles and gate names all arrive as data. No framework, no network: everything comes from the page server. */
"use strict";

const view = document.getElementById("view");
const toastEl = document.getElementById("msg");
let schema = null;            // GET /schema: kinds with prefixes, statuses, terminal statuses
let boardCache = null;        // GET /board: every deliverable (for search, linked deliverables, counts)
let waitCache = null;         // GET /judgments
let idRe = null;              // matches "<known prefix>-<number>"
const ui = { basisTab: {}, open: new Set(), boardKind: "", boardText: "", boardStatus: {}, docTab: {}, collapsed: new Set() };

// ------------------------------------------------------------------ data
async function get(path) {
  const r = await fetch(path, { headers: { Accept: "application/json" } });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.error || `${path}: ${r.status}`);
  return body;
}

async function loadSchema() {
  schema = await get("/schema");
  const prefixes = Object.values(schema.kinds).map(k => k.prefix).filter(Boolean)
    .sort((a, b) => b.length - a.length).map(p => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  idRe = prefixes.length ? new RegExp(`\\b(?:${prefixes.join("|")})-(?:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|\\d+)\\b`, "g") : null;
}

async function refreshShared() {
  [boardCache, waitCache] = await Promise.all([get("/board"), get("/judgments")]);
  const n = waitCache.judgments.length;
  const c = document.getElementById("wait-count");
  c.textContent = n ? String(n) : "";
  c.hidden = !n;
}

function kindOf(name) { return (schema && schema.kinds[name]) || { statuses: [], terminal: [] }; }
function allDeliverables() { return boardCache ? boardCache.kinds.flatMap(k => k.deliverables) : []; }
function findDeliverable(id) { return allDeliverables().find(d => d.id === id); }

// ------------------------------------------------------------------ small helpers
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "html") el.innerHTML = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  return el;
}

const docHref = id => `#/d/${encodeURIComponent(id)}`;

function linkIds(escaped) {
  return idRe ? escaped.replace(idRe, id => `<a class="id" href="${docHref(id)}">${id}</a>`) : escaped;
}

function badge(status, kind) {
  const end = kindOf(kind).terminal.includes(status);
  return h("span", { class: end ? "badge end" : "badge" }, status || "—");
}

let toastTimer = 0;
function toast(text, ok) {
  clearTimeout(toastTimer);
  toastEl.hidden = !text;
  toastEl.textContent = text || "";
  toastEl.className = ok ? "toast ok" : "toast";
  if (text && ok) toastTimer = setTimeout(() => { toastEl.hidden = true; }, 5000);
}

/* Tabs: items = [{key, label, count, render: () => Node}]; the chosen key is kept in store[storeKey] across re-renders. */
function tabs(items, store, storeKey, cls = "") {
  if (!items.length) return null;
  let active = items.some(i => i.key === store[storeKey]) ? store[storeKey] : items[0].key;
  const panel = h("div", { class: "tab-panel", role: "tabpanel" });
  const bar = h("div", { class: "tabs", role: "tablist" });
  const show = () => {
    for (const b of bar.children) {
      const on = b.dataset.key === active;
      b.classList.toggle("on", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    }
    const item = items.find(i => i.key === active);
    panel.replaceChildren(item.render());
  };
  for (const it of items) {
    bar.append(h("button", {
      class: "tab", role: "tab", type: "button", "data-key": it.key,
      onclick: () => { active = store[storeKey] = it.key; show(); }
    }, it.label, it.count != null ? h("span", { class: "count" }, String(it.count)) : null));
  }
  show();
  return h("div", { class: `tabbed ${cls}` }, items.length > 1 ? bar : null, panel);
}

/* A long block of text that folds to a few lines with a "show all" toggle. */
function foldable(node, key) {
  const box = h("div", { class: "fold" }, node);
  const btn = h("button", { class: "link fold-btn", type: "button" });
  const set = open => {
    box.classList.toggle("folded", !open);
    btn.textContent = open ? "Show less" : "Show all";
    open ? ui.open.add(key) : ui.open.delete(key);
  };
  btn.onclick = () => set(box.classList.contains("folded"));
  const wrap = h("div", { class: "fold-wrap" }, box, btn);
  set(ui.open.has(key));
  requestAnimationFrame(() => { if (box.isConnected && box.scrollHeight <= box.clientHeight + 8 && box.classList.contains("folded")) { btn.hidden = true; box.classList.remove("folded"); } });
  return wrap;
}

// ------------------------------------------------------------------ Markdown (the subset the ledger uses)
// Headings, paragraphs, nested lists with checkboxes, emphasis, inline code, fenced code, links, tables, blockquotes.
// HTML comments are hidden, everything is escaped, anything else shows as plain text.
function inline(src) {
  const kept = [];
  const keep = html => `\u0000${kept.push(html) - 1}\u0000`;
  let s = String(src).replace(/\u0000/g, "");
  s = s.replace(/`([^`]+)`/g, (_, c) => keep(`<code>${esc(c)}</code>`));
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, text, url) =>
    keep(/^(https?:|#|mailto:)/i.test(url)
      ? `<a href="${esc(url)}"${/^https?:/i.test(url) ? ' target="_blank" rel="noopener noreferrer"' : ""}>${emphasis(esc(text))}</a>`
      : `<span class="ref" title="${esc(url)}">${emphasis(esc(text))}</span>`));
  s = linkIds(emphasis(esc(s)));
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => kept[+i]);
}

function emphasis(s) {
  return s.replace(/\*\*(?=\S)(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^*\w])\*(?=[^\s*])([^*]*?[^\s*])\*(?![*\w])/g, "$1<em>$2</em>")
    .replace(/~~(?=\S)(.+?)~~/g, "<del>$1</del>");
}

const stripComments = s => String(s ?? "").replace(/<!--[\s\S]*?-->/g, "");
const LIST_RE = /^(\s*)([-*+]|\d+[.)])\s+(.*)$/;
const FENCE_RE = /^\s*(```|~~~)/;
const HEADING_RE = /^(#{1,6})\s+(.*?)\s*#*$/;
const TABLE_SEP_RE = /^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$/;

function markdown(src) {
  const lines = stripComments(src).replace(/\r\n?/g, "\n").split("\n");
  const out = [];
  let para = [];
  const flush = () => { if (para.length) { out.push(`<p>${inline(para.join(" "))}</p>`); para = []; } };
  for (let i = 0; i < lines.length;) {
    const line = lines[i];
    const t = line.trim();
    if (!t) { flush(); i++; continue; }
    let m;
    if ((m = line.match(FENCE_RE))) {                                     // fenced code
      flush();
      const fence = m[1], body = [];
      for (i++; i < lines.length && !lines[i].trim().startsWith(fence); i++) body.push(lines[i]);
      i++;
      out.push(`<pre><code>${esc(body.join("\n"))}</code></pre>`);
      continue;
    }
    if ((m = t.match(HEADING_RE))) {                                      // heading
      flush();
      const level = Math.min(6, m[1].length + 1);
      out.push(`<h${level}>${inline(m[2])}</h${level}>`);
      i++; continue;
    }
    if (/^(-{3,}|\*{3,}|_{3,})$/.test(t)) { flush(); out.push("<hr>"); i++; continue; }
    if (t.startsWith(">")) {                                             // blockquote
      flush();
      const body = [];
      for (; i < lines.length && lines[i].trim().startsWith(">"); i++) body.push(lines[i].trim().replace(/^>\s?/, ""));
      out.push(`<blockquote>${markdown(body.join("\n"))}</blockquote>`);
      continue;
    }
    if (t.startsWith("|") && i + 1 < lines.length && TABLE_SEP_RE.test(lines[i + 1])) {   // table
      flush();
      const rows = [];
      for (; i < lines.length && lines[i].trim().startsWith("|"); i++) rows.push(lines[i]);
      out.push(table(rows));
      continue;
    }
    if (LIST_RE.test(line)) {                                            // list (nested by indentation)
      flush();
      const items = [];
      for (; i < lines.length; i++) {
        const l = lines[i];
        const lm = l.match(LIST_RE);
        if (lm) { items.push({ ind: lm[1].replace(/\t/g, "    ").length, ordered: /\d/.test(lm[2]), text: lm[3], kids: [] }); continue; }
        if (!l.trim()) {
          const next = lines.slice(i + 1).find(x => x.trim());
          if (next && LIST_RE.test(next) && /^\s/.test(next)) continue;  // a blank line inside a nested list
          break;
        }
        if (/^\s+/.test(l) && items.length && !FENCE_RE.test(l)) { items[items.length - 1].text += " " + l.trim(); continue; }
        break;
      }
      out.push(list(items));
      continue;
    }
    para.push(t);
    i++;
  }
  flush();
  return out.join("\n");
}

function list(items) {
  const root = { ind: -1, kids: [] };
  const stack = [root];
  for (const it of items) {
    while (stack.length > 1 && it.ind <= stack[stack.length - 1].ind) stack.pop();
    stack[stack.length - 1].kids.push(it);
    stack.push(it);
  }
  const render = kids => {
    let html = "", open = null;
    for (const k of kids) {
      const tag = k.ordered ? "ol" : "ul";
      if (tag !== open) { if (open) html += `</${open}>`; html += `<${tag}>`; open = tag; }
      const box = k.text.match(/^\[([ xX])\]\s*(.*)$/);
      const body = box ? `<input type="checkbox" disabled${box[1] !== " " ? " checked" : ""}>${inline(box[2])}` : inline(k.text);
      html += `<li${box ? ' class="check"' : ""}>${body}${k.kids.length ? render(k.kids) : ""}</li>`;
    }
    return open ? html + `</${open}>` : html;
  };
  return render(root.kids);
}

function table(rows) {
  const cells = r => r.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(c => c.trim());
  const head = cells(rows[0]);
  const body = rows.slice(2).map(cells).filter(r => r.some(Boolean));
  return `<div class="table"><table><thead><tr>${head.map(c => `<th>${inline(c)}</th>`).join("")}</tr></thead>` +
    `<tbody>${body.map(r => `<tr>${r.map(c => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

const md = (src, cls = "md") => h("div", { class: cls, html: markdown(src) });

/* A basis is one or more sections, each starting with its heading: split it so each section becomes a tab, titled without its anchor. */
function splitSections(src) {
  const lines = stripComments(src).split("\n");
  let fence = false, top = 7;
  const heads = [];
  lines.forEach((l, i) => {
    if (FENCE_RE.test(l)) fence = !fence;
    else if (!fence) { const m = l.trim().match(HEADING_RE); if (m) { heads.push([i, m[1].length, m[2]]); top = Math.min(top, m[1].length); } }
  });
  const cuts = heads.filter(([, lvl]) => lvl === top);
  const out = [];
  if (!cuts.length || cuts[0][0] > 0) {
    const pre = lines.slice(0, cuts.length ? cuts[0][0] : lines.length).join("\n");
    if (pre.trim()) out.push({ title: "Basis", body: pre });
  }
  cuts.forEach(([at, , title], j) => out.push({ title, body: lines.slice(at + 1, j + 1 < cuts.length ? cuts[j + 1][0] : lines.length).join("\n") }));
  return out;
}

// ------------------------------------------------------------------ judgment cards
function judgmentCard(c, compact) {
  const key = `${c.id}/${c.gate}`;
  const cut = c.what.indexOf(": ");                    // "what" reads "<gate>: <question> — <ID> <title>"
  const gate = cut > 0 ? c.what.slice(0, cut) : "";
  const rest = cut > 0 ? c.what.slice(cut + 2) : c.what;
  const dash = rest.lastIndexOf(` — ${c.id}`);
  const question = dash >= 0 ? rest.slice(0, dash) : rest;
  const subject = dash >= 0 ? rest.slice(dash + 3 + c.id.length).trim() : "";
  const head = h("div", { class: "card-head" },
    gate ? h("span", { class: "pill" }, gate) : null,
    compact ? null : h("a", { class: "id", href: docHref(c.id) }, c.id),
    compact ? null : h("span", { class: "subject" }, subject),
    h("div", { class: "q", html: linkIds(esc(question)) }));

  const parts = c.basis ? splitSections(c.basis) : [];
  const basis = parts.length
    ? tabs(parts.map((p, i) => ({ key: String(i), label: p.title, render: () => foldable(md(p.body), `${key}#${i}`) })), ui.basisTab, key, "basis")
    : h("p", { class: "muted" }, "(no basis declared)");

  const options = h("div", { class: "options" });
  const drawOptions = (picked) => {
    options.replaceChildren(...c.options.map(o => {
      if (picked && picked !== o) return null;
      const writes = h("code", { class: "writes" }, o.writes);
      if (picked === o) {
        return h("div", { class: "confirm" },
          h("div", {}, h("b", {}, o.name), " will write ", writes, o.then ? h("div", { class: "then", html: inline(o.then) }) : null),
          h("div", { class: "row" },
            h("button", { type: "button", onclick: e => post(c, o, e.target) }, `Confirm: ${o.name}`),
            h("button", { type: "button", class: "quiet", onclick: () => drawOptions(null) }, "Cancel")));
      }
      return h("div", { class: "opt" },
        h("button", { type: "button", onclick: () => drawOptions(o) }, o.name),
        h("div", { class: "then" }, o.then ? h("div", { html: inline(o.then) }) : null, h("small", { class: "muted" }, "writes ", writes)));
    }));
  };
  drawOptions(null);
  return h("article", { class: "card judgment", id: `card-${key}` }, head, basis, options);
}

async function post(c, o, btn) {
  btn.disabled = true;
  try {
    const r = await fetch("/judge", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: c.id, set: o.set }) });
    const body = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(body.error || `the page server answered ${r.status}`);
    toast(`Posted: ${body.ok}`, true);
    await route();
  } catch (x) {
    toast(x instanceof TypeError ? "The page server didn't respond, so this judgment wasn't posted (reopen with ./loom open)" : x.message);
    btn.disabled = false;
  }
}

// ------------------------------------------------------------------ views
async function home() {
  const w = waitCache;
  const parts = [];
  const active = boardCache.kinds.map(k => ({ k, n: k.deliverables.filter(d => !k.terminal.includes(d.status)).length })).filter(x => x.k.deliverables.length);
  parts.push(h("div", { class: "summary" },
    h("div", { class: "stat main" }, h("b", {}, String(w.judgments.length)), h("span", {}, w.judgments.length === 1 ? "judgment waiting on you" : "judgments waiting on you")),
    h("div", { class: "stat" }, h("b", {}, String(w.others.reduce((n, g) => n + g.items.length, 0))), h("span", {}, "other things waiting on a human")),
    active.map(({ k, n }) => h("a", { class: "stat", href: `#/board/${encodeURIComponent(k.kind)}` }, h("b", {}, String(n)), h("span", {}, `active · ${k.kind}`)))));

  const cardsTab = () => w.judgments.length
    ? h("div", {}, w.judgments.map(c => judgmentCard(c)))
    : h("div", { class: "empty-state" }, "Nothing waiting for you to decide on the spot.");
  const othersTab = () => w.others.length
    ? h("div", {}, w.others.map(g => h("div", { class: "card" },
      h("div", { class: "card-head" }, h("span", { class: "pill" }, g.title), h("span", { class: "count" }, String(g.items.length))),
      h("ul", { class: "waiting md", html: g.items.map(x => `<li>${inline(x)}</li>`).join("") }))))
    : h("div", { class: "empty-state" }, "Nothing else is waiting on a human.");
  parts.push(tabs([
    { key: "cards", label: "Judgments", count: w.judgments.length, render: cardsTab },
    { key: "others", label: "Also waiting on a human", count: w.others.reduce((n, g) => n + g.items.length, 0), render: othersTab },
  ], ui, "homeTab", "page-tabs"));
  return parts;
}

function boardView(kindArg) {
  const kinds = boardCache.kinds.filter(k => k.deliverables.length);
  if (!kinds.length) return [h("div", { class: "empty-state" }, "No deliverables yet.")];
  if (kindArg && kinds.some(k => k.kind === kindArg)) ui.boardTab = kindArg;
  const filter = h("input", {
    type: "search", class: "filter", placeholder: "Filter by ID, title or owner", value: ui.boardText,
    oninput: e => { ui.boardText = e.target.value; for (const f of refreshers) f(); }
  });
  const refreshers = [];
  const panel = k => {
    const st = ui.boardStatus[k.kind] || (ui.boardStatus[k.kind] = new Set(k.statuses.filter(s => !k.terminal.includes(s))));
    const chips = h("div", { class: "chips toggles" }, k.statuses.filter(s => k.counts[s]).map(s => h("button", {
      type: "button", class: st.has(s) ? "chip toggle on" : "chip toggle",
      onclick: e => { st.has(s) ? st.delete(s) : st.add(s); e.currentTarget.classList.toggle("on", st.has(s)); draw(); }
    }, `${s} `, h("b", {}, String(k.counts[s])))));
    const body = h("div", {});
    const draw = () => {
      const q = ui.boardText.trim().toLowerCase();
      const match = d => !q || [d.id, d.title, d.owner].some(x => String(x || "").toLowerCase().includes(q));
      const groups = k.statuses.filter(s => st.has(s)).map(s => [s, k.deliverables.filter(d => d.status === s && match(d))]).filter(([, ds]) => ds.length);
      body.replaceChildren(...(groups.length
        ? groups.map(([s, ds]) => h("div", { class: "status-group" }, h("h3", {}, `${s} · ${ds.length}`), rows(ds)))
        : [h("div", { class: "empty-state" }, q ? "Nothing matches the filter." : "No status chosen: pick one above.")]));
    };
    refreshers.push(draw);
    draw();
    return h("div", {}, h("p", { class: "muted small" }, `${k.prefix} · ${k.loop || ""}`), chips, body);
  };
  return [h("div", { class: "board-tools" }, filter),
    tabs(kinds.map(k => ({ key: k.kind, label: k.kind, count: k.deliverables.filter(d => !k.terminal.includes(d.status)).length, render: () => panel(k) })),
      ui, "boardTab", "page-tabs")];
}

function rows(ds) {
  const order = { high: 0, mid: 1, low: 2 };
  ds = [...ds].sort((a, b) => (order[a.priority] ?? 3) - (order[b.priority] ?? 3) || a.id.localeCompare(b.id, undefined, { numeric: true }));
  const waiting = new Set((waitCache?.judgments || []).map(c => c.id));
  return h("ul", { class: "rows" }, ds.map(d => h("li", { onclick: e => { if (!e.target.closest("a")) location.hash = docHref(d.id); } },
    h("a", { class: "id", href: docHref(d.id) }, d.id),
    h("span", { class: "title" }, d.title, waiting.has(d.id) ? h("span", { class: "pill small" }, "waiting on you") : null),
    h("span", { class: "who" }, d.priority ? h("span", { class: `prio ${d.priority}` }, d.priority) : null, d.owner ? ` ${d.owner}` : ""))));
}

const SHOWN_ELSEWHERE = new Set(["id", "title", "status"]);

async function docView(id) {
  const d = await get(`/doc/${encodeURIComponent(id)}`);
  const k = kindOf(d.kind);
  const head = h("header", { class: "doc-head" },
    h("div", { class: "line1" }, h("span", { class: "id big" }, d.id), badge(d.status, d.kind), h("span", { class: "muted small" }, d.kind),
      h("button", { type: "button", class: "quiet small-btn", title: "Copy the command that shows it", onclick: () => copy(`./loom show ${d.id}`) }, "Copy ./loom show")),
    h("h1", {}, d.title),
    k.statuses.length ? h("div", { class: "steps", "aria-label": "statuses" }, k.statuses.map(s => h("span", { class: s === d.status ? "now" : null }, s))) : null);
  const meta = Object.entries(d.meta).filter(([key, v]) => !SHOWN_ELSEWHERE.has(key) && !(Array.isArray(v) ? !v.length : v === "" || v == null));
  if (meta.length) {
    head.append(h("details", { class: "meta-box" }, h("summary", {}, `Fields (${meta.length})`),
      h("dl", { class: "meta" }, meta.flatMap(([key, v]) => [h("dt", {}, key), h("dd", { html: linkIds(esc(Array.isArray(v) ? v.join(", ") : v)) })]))));
  }
  const parts = [head];

  const mine = (waitCache?.judgments || []).filter(c => c.id === d.id);
  if (mine.length) parts.push(h("div", { class: "waiting-here" }, h("h2", { class: "view" }, "Waiting on you here"), mine.map(c => judgmentCard(c, true))));

  const linked = Object.entries(d.links || {}).filter(([, v]) => v.length);
  if (linked.length) {
    parts.push(h("div", { class: "links" }, linked.map(([rel, ids]) => h("div", { class: "link-row" },
      h("span", { class: "muted small rel" }, rel.replace(/_/g, " ")),
      h("div", { class: "chips" }, ids.map(x => {
        const o = findDeliverable(x);
        return h("a", { class: "chip linkchip", href: docHref(x), title: o ? o.title : "" }, h("span", { class: "id" }, x), o ? [" ", badge(o.status, o.kind)] : null);
      }))))));
  }

  const docTabs = [{ key: "doc", label: "Document", count: d.blocks.filter(filled).length, render: () => sectionsWithToc(d.blocks, "doc") }];
  if (d.work) docTabs.push({ key: "work", label: "Work record", count: d.work.blocks.filter(filled).length, render: () => h("div", {}, h("p", { class: "muted small" }, d.work.path), sectionsWithToc(d.work.blocks, "work")) });
  parts.push(tabs(docTabs, ui.docTab, d.id, "page-tabs"));
  return parts;
}

async function copy(text) {
  try { await navigator.clipboard.writeText(text); toast(`Copied: ${text}`, true); }
  catch { toast(`Copy this: ${text}`); }
}

function filled(node) { return Boolean(node.text && node.text.trim()) || node.blocks.some(filled); }

function sectionsWithToc(blocks, prefix) {
  const shown = blocks.filter(filled), empty = blocks.filter(b => !filled(b)).map(b => b.title);
  const toc = h("nav", { class: "toc" }, h("div", { class: "toc-title" }, "On this page"),
    shown.map(b => h("a", { href: "#", onclick: e => { e.preventDefault(); document.getElementById(`${prefix}-${b.anchor}`)?.scrollIntoView({ behavior: "smooth", block: "start" }); } },
      b.title, b.entries && b.entries.length ? h("span", { class: "count" }, String(b.entries.length)) : null)));
  const one = (b) => {
    const level = Math.min(4, Math.max(2, b.level));
    const key = `${prefix}:${b.anchor || b.title}`;
    const body = h("div", { class: "block-body" }, b.text && b.text.trim() ? md(b.text) : null, b.blocks.filter(filled).map(one));
    const title = h(`h${level}`, { class: "block-title", tabindex: "0", role: "button", "aria-expanded": "true" },
      h("span", { class: "caret" }), b.title, b.entries && b.entries.length ? h("span", { class: "count" }, String(b.entries.length)) : null);
    const sec = h("section", { class: "block", id: b.anchor ? `${prefix}-${b.anchor}` : null }, title, body);
    const toggle = () => {
      const closed = !sec.classList.contains("closed");
      sec.classList.toggle("closed", closed);
      title.setAttribute("aria-expanded", closed ? "false" : "true");
      closed ? ui.collapsed.add(key) : ui.collapsed.delete(key);
    };
    title.onclick = toggle;
    title.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } };
    if (ui.collapsed.has(key)) { sec.classList.add("closed"); title.setAttribute("aria-expanded", "false"); }
    return sec;
  };
  const main = h("div", { class: "sections" }, shown.length ? shown.map(one) : h("div", { class: "empty-state" }, "Nothing written yet."),
    empty.length ? h("p", { class: "empties" }, `Empty: ${empty.join(" · ")}`) : null);
  return h("div", { class: shown.length > 2 ? "with-toc" : "" }, main, shown.length > 2 ? toc : null);
}

// ------------------------------------------------------------------ search: jump to any deliverable by ID or title
const search = document.getElementById("search");
const results = document.getElementById("search-results");
let hits = [], hitAt = 0;
function drawHits() {
  results.replaceChildren(...hits.map((d, i) => h("a", { href: docHref(d.id), class: i === hitAt ? "on" : null, onmousedown: e => e.preventDefault() },
    h("span", { class: "id" }, d.id), h("span", { class: "t" }, d.title), badge(d.status, d.kind))));
  results.hidden = !hits.length;
}
search.addEventListener("input", () => {
  const q = search.value.trim().toLowerCase();
  hits = q ? allDeliverables().filter(d => d.id.toLowerCase().includes(q) || String(d.title).toLowerCase().includes(q)).slice(0, 8) : [];
  hitAt = 0;
  drawHits();
});
search.addEventListener("keydown", e => {
  if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); hitAt = (hitAt + (e.key === "ArrowDown" ? 1 : hits.length - 1)) % Math.max(1, hits.length); drawHits(); }
  else if (e.key === "Enter" && hits[hitAt]) { location.hash = docHref(hits[hitAt].id); search.value = ""; hits = []; drawHits(); search.blur(); }
  else if (e.key === "Escape") { search.value = ""; hits = []; drawHits(); search.blur(); }
});
search.addEventListener("blur", () => setTimeout(() => { results.hidden = true; }, 100));
document.addEventListener("keydown", e => {
  if (e.key === "/" && document.activeElement !== search && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) { e.preventDefault(); search.focus(); }
});

// ------------------------------------------------------------------ routing: #/ home · #/board[/<kind>] · #/d/<ID>
let routing = 0;
async function route() {
  const mine = ++routing;
  const hash = location.hash.replace(/^#/, "") || "/";
  const [, page, arg] = hash.match(/^\/([^/]*)\/?(.*)$/) || [];
  for (const a of document.querySelectorAll("[data-nav]")) a.classList.toggle("on", a.dataset.nav === (page || "home"));
  try {
    if (!schema) await loadSchema();
    await refreshShared();
    let parts;
    if (page === "board") { parts = boardView(decodeURIComponent(arg || "")); document.title = "Board · Loom"; }
    else if (page === "d" && arg) { const id = decodeURIComponent(arg); parts = await docView(id); document.title = `${id} · Loom`; }
    else { parts = await home(); document.title = "Loom"; }
    if (mine !== routing) return;
    view.replaceChildren(...parts.filter(Boolean));
    document.getElementById("stamp").textContent = `read ${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`;
  } catch (x) {
    if (mine !== routing) return;
    view.replaceChildren(h("div", { class: "empty-state" },
      x instanceof TypeError ? "The page server didn't respond (reopen with ./loom open)." : x.message));
  }
}

document.getElementById("reload").addEventListener("click", () => route());
// The ledger may change while the page sits in the background (an Agent posts): read it again when you come back
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && !document.querySelector(".confirm")) route(); });
window.addEventListener("hashchange", () => { toast(""); route().then(() => window.scrollTo(0, 0)); });
route();
