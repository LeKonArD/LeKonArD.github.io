{
const DATA = JSON.parse(document.getElementById("slider-data").textContent);
const { text: TEXT, bpe: BPE, idf: IDF, idf_corpus: IDF_CORPUS } = DATA;

const VIEWS = [
  { name: "text", note: "The text as a reader sees it." },
  { name: "tokens", note: "Split into word and punctuation tokens." },
  { name: "frequency", note: "Each token marked by how often it occurs in this text. Function words dominate." },
  { name: "tf-idf", note: `Weighted by tf-idf, with idf from ${IDF_CORPUS}. Content words rise, function words fade.` },
  { name: "byte-level BPE", note: "GPT-2's byte-level BPE: subword units and their vocabulary ids. Ġ marks a leading space." },
];

const words = t => t.match(/[\p{L}\p{N}'’-]+/gu) || [];
const tokens = t => t.match(/[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*|[^\s\p{L}\p{N}]/gu) || [];
const sentences = t => t.split(/(?<=[.!?…])\s+/).filter(s => s.trim());
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const isWord = t => /[\p{L}\p{N}]/u.test(t);

function stats(t) {
  const w = words(t), types = new Set(w.map(x => x.toLowerCase()));
  return { tokens: w.length, types: types.size, ttr: types.size / w.length,
           asl: w.length / sentences(t).length, awl: w.reduce((a, x) => a + x.length, 0) / w.length };
}

function counts(list) {
  const c = new Map();
  list.forEach(x => c.set(x, (c.get(x) || 0) + 1));
  return c;
}

const TOKS = tokens(TEXT);
const LOW = TOKS.map(t => t.toLowerCase());
const FREQ = counts(LOW.filter(isWord));
const MAXF = Math.max(...FREQ.values());
const TFIDF = new Map([...FREQ].map(([k, tf]) => [k, tf * (IDF[k] ?? 1)]));
const MAXW = Math.max(...TFIDF.values());

const tokenHtml = (t, cls, a, sub) =>
  `<span class="tk ${cls}${a >= 0.6 ? " hi" : ""}"${a === undefined ? "" : ` style="--a:${a.toFixed(2)}"`}>${esc(t)}${sub === undefined ? "" : `<sub>${sub}</sub>`}</span>`;

const weighted = (cls, weight, label) => TOKS.map((t, i) =>
  isWord(t) ? tokenHtml(t, cls, weight(LOW[i]), label(LOW[i])) : tokenHtml(t, "punct")).join("");

const RENDER = [
  () => esc(TEXT),
  () => TOKS.map(t => tokenHtml(t, "box")).join(""),
  () => weighted("freq", w => FREQ.get(w) / MAXF, w => FREQ.get(w)),
  () => weighted("tfidf", w => TFIDF.get(w) / MAXW, w => TFIDF.get(w).toFixed(1)),
  () => BPE.map(([t, id], i) => `<span class="tk bpe b${i % 2}">${esc(t)}<sub>${id}</sub></span>`).join(""),
];

function bpeStats() {
  const ids = new Set(BPE.map(b => b[1]));
  return { tokens: BPE.length, types: ids.size, ttr: ids.size / BPE.length,
           asl: BPE.length / sentences(TEXT).length,
           awl: BPE.reduce((a, b) => a + b[0].replace(/^Ġ/, "").length, 0) / BPE.length };
}

const METRICS = [
  ["tokens", s => s.tokens, 120, v => v.toFixed(0)],
  ["types", s => s.types, 120, v => v.toFixed(0)],
  ["type-token ratio", s => s.ttr, 1, v => v.toFixed(2)],
  ["tokens per sentence", s => s.asl, 40, v => v.toFixed(1)],
  ["mean token length", s => s.awl, 10, v => v.toFixed(2) + " chars"],
];

const metricHtml = (s, [name, f, max, fmt]) => {
  const v = f(s), pct = Math.max(2, Math.min(100, v / max * 100));
  return `<div class="m"><div><span>${name}</span><b>${fmt(v)}</b></div><div class="bar"><i style="width:${pct}%"></i></div></div>`;
};

const slider = document.getElementById("lvl");
const stmt = document.getElementById("stmt");
const band = document.querySelector(".band");

function showView() {
  const i = +slider.value, s = i === 4 ? bpeStats() : stats(TEXT);
  stmt.innerHTML = RENDER[i]();
  stmt.classList.toggle("tokens", i > 0);
  band.dataset.step = i;
  slider.setAttribute("aria-valuetext", VIEWS[i].name);
  document.getElementById("vnote").textContent = VIEWS[i].note;
  document.querySelectorAll("#ticks span").forEach((e, j) => e.classList.toggle("on", j === i));
  document.getElementById("metrics").innerHTML = METRICS.map(m => metricHtml(s, m)).join("") +
    `<div class="note">${i === 4 ? "counted in BPE units" : "counted in words"}</div>`;
}

function initAnnotation() {
  const bio = document.getElementById("bio");
  document.querySelectorAll("#about .ctrl button").forEach(b => b.addEventListener("click", () => {
    const on = b.getAttribute("aria-pressed") !== "true";
    b.setAttribute("aria-pressed", on);
    bio.classList.toggle(b.dataset.c, on);
  }));
}

async function copyBib(button, pre) {
  try {
    await navigator.clipboard.writeText(pre.textContent);
    button.textContent = "copied";
  } catch {
    getSelection().selectAllChildren(pre);
    button.textContent = "selected · press ctrl+c";
  }
  setTimeout(() => button.textContent = "copy", 2200);
}

function initBibtex() {
  document.getElementById("pubs").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    const box = b.closest(".pub").querySelector(".bib");
    if (b.classList.contains("cp")) return copyBib(b, box.querySelector("pre"));
    box.hidden = !box.hidden;
    b.setAttribute("aria-expanded", !box.hidden);
  });
}

function colophon() {
  const t = [...document.querySelectorAll(".txt")].map(e => e.textContent).concat(TEXT).join(" ");
  const s = stats(t), speech = words([...document.querySelectorAll(".q")].map(e => e.textContent).join(" ")).length;
  document.getElementById("colo").innerHTML =
    `this page as a corpus: <b>${s.tokens}</b> tokens · TTR <b>${s.ttr.toFixed(2)}</b> · ` +
    `<b>${s.asl.toFixed(1)}</b> words per sentence · direct speech <b>${(speech / s.tokens * 100).toFixed(1)}%</b>`;
}

document.getElementById("ticks").innerHTML = VIEWS.map(v => `<span>${v.name}</span>`).join("");
slider.addEventListener("input", showView);
document.querySelectorAll("#ticks span").forEach((e, j) => e.addEventListener("click", () => {
  slider.value = j;
  showView();
}));
showView();
initAnnotation();
initBibtex();
colophon();
}
