import "./base.css";
import "./style.css";
import { loadData, type CaseRow, type StudyData, type VariantKey } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const PREFS_KEY = "crown-split-prefs";
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const caseSelect = document.querySelector<HTMLSelectElement>("#case-select")!;
const compareSelect = document.querySelector<HTMLSelectElement>("#compare-select")!;
const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
const resetBtn = document.querySelector<HTMLButtonElement>("#reset")!;
const exportBtn = document.querySelector<HTMLButtonElement>("#export")!;
const playState = document.querySelector<HTMLElement>("#playstate")!;

// The four variants in walkthrough order: hidden-layer rule, then final-pass rule.
const VARIANTS: { key: VariantKey; name: string; cells: [boolean, boolean] }[] = [
  { key: "ff", name: "Fast-Lin, both passes", cells: [false, false] },
  { key: "fa", name: "CROWN-Ada in the final pass only", cells: [false, true] },
  { key: "af", name: "CROWN-Ada in the hidden layers only", cells: [true, false] },
  { key: "aa", name: "CROWN-Ada, both passes", cells: [true, true] },
];

interface Fact { group: string; name: string; step?: number; cells?: [boolean, boolean]; value: (c: CaseRow) => string }

const eps = (x: number) => x.toFixed(6);
const share = (x: number) => x.toFixed(3);

const FACTS: Fact[] = [
  ...VARIANTS.map((v, i): Fact => ({ group: "Certified ε", name: v.name, step: i, cells: v.cells, value: (c) => eps(c.eps[v.key]) })),
  { group: "Share of the gain kept", name: "Final pass only", value: (c) => share(c.final_pass_share) },
  { group: "Share of the gain kept", name: "Hidden layers only", value: (c) => share(c.intermediate_share) },
  { group: "Unstable neurons in hidden layer 2", name: "Fast-Lin intermediate bounds", value: (c) => String(c.unstable_layer2.fastlin) },
  { group: "Unstable neurons in hidden layer 2", name: "CROWN-Ada intermediate bounds", value: (c) => String(c.unstable_layer2.ada) },
];

let data: StudyData;
let byIndex = new Map<number, CaseRow>();
let selected = 0;
let compared = 0;
let step = VARIANTS.length - 1;
let walkthroughUsed = false;
let playback: Playback | undefined;
let playMode: "playing" | "paused" | "done" = "done";
let wired = false;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

function chip(cells: [boolean, boolean]): HTMLElement {
  const c = el("span", "chip");
  c.setAttribute("aria-hidden", "true");
  for (const solid of cells) c.append(el("span", `cell ${solid ? "solid" : "hatch"}`));
  return c;
}

function factName(f: Fact): HTMLElement {
  const span = el("span", "fact-name");
  if (f.cells) span.append(chip(f.cells));
  span.append(document.createTextNode(f.name));
  return span;
}

function caseName(c: CaseRow): string {
  return `Test image ${c.test_index} (label ${c.label}, target ${c.target})`;
}

function fillSelects(): void {
  const sorted = [...data.cases].sort((a, b) => a.test_index - b.test_index);
  for (const select of [caseSelect, compareSelect]) {
    select.replaceChildren(...sorted.map((c) => {
      const o = el("option", undefined, caseName(c));
      o.value = String(c.test_index);
      return o;
    }));
  }
}

function line(svg: SVGSVGElement, x: number, cls: string, y1 = 6, y2 = 34): void {
  const l = document.createElementNS(SVG, "line");
  for (const [k, v] of [["x1", x * 1000], ["x2", x * 1000], ["y1", y1], ["y2", y2]] as const) l.setAttribute(k, String(v));
  l.setAttribute("class", cls);
  l.setAttribute("vector-effect", "non-scaling-stroke");
  svg.append(l);
}

function drawStrip(svg: SVGSVGElement, field: "final_pass_share" | "intermediate_share", cohortValue: number, ci?: [number, number]): void {
  svg.replaceChildren();
  const base = document.createElementNS(SVG, "line");
  for (const [k, v] of [["x1", "0"], ["x2", "1000"], ["y1", "20"], ["y2", "20"], ["class", "base"], ["vector-effect", "non-scaling-stroke"]]) base.setAttribute(k, v);
  svg.append(base);
  for (const g of [0, 0.25, 0.5, 1]) line(svg, g, "grid", 14, 26);
  line(svg, 0.75, "threshold", 2, 38);
  for (const c of data.cases) line(svg, c[field], "tick");
  if (ci) {
    const band = document.createElementNS(SVG, "rect");
    for (const [k, v] of [["x", String(ci[0] * 1000)], ["width", String((ci[1] - ci[0]) * 1000)], ["y", "30"], ["height", "6"], ["class", "ci"]]) band.setAttribute(k, v);
    svg.append(band);
  }
  line(svg, cohortValue, "cohort", 0, 40);
  line(svg, byIndex.get(compared)![field], "tick-b", 2, 38);
  line(svg, byIndex.get(selected)![field], "tick-a", 0, 40);
}

function renderRuler(): void {
  const a = byIndex.get(selected)!;
  const b = byIndex.get(compared)!;
  const co = data.cohort;
  drawStrip(document.querySelector<SVGSVGElement>("#strip-final")!, "final_pass_share", co.final_pass_share, co.final_pass_share_ci95);
  drawStrip(document.querySelector<SVGSVGElement>("#strip-inter")!, "intermediate_share", co.intermediate_share);
  document.querySelector("#label-final")!.textContent =
    `Final pass only. Cohort share ${co.final_pass_share.toFixed(4)} (95% interval ${co.final_pass_share_ci95[0].toFixed(4)} to ${co.final_pass_share_ci95[1].toFixed(4)}); ` +
    `selected image ${share(a.final_pass_share)}, comparison ${share(b.final_pass_share)}.`;
  document.querySelector("#label-inter")!.textContent =
    `Hidden layers only. Cohort share ${co.intermediate_share.toFixed(4)}; selected image ${share(a.intermediate_share)}, comparison ${share(b.intermediate_share)}.`;
}

// Wide case panels get a table; narrow ones (small screens, large text) get a stacked list. CSS shows one of the two.
function renderEvidence(): void {
  const a = byIndex.get(selected)!;
  const b = byIndex.get(compared)!;
  document.querySelector("#col-a")!.textContent = `Selected, image ${a.test_index}`;
  document.querySelector("#col-b")!.textContent = `Comparison, image ${b.test_index}`;
  const rows: HTMLTableRowElement[] = [];
  let group = "";
  for (const f of FACTS) {
    if (f.group !== group) {
      group = f.group;
      const tr = el("tr", "group");
      const th = el("th", undefined, group);
      th.scope = "colgroup";
      th.colSpan = 3;
      tr.append(th);
      rows.push(tr);
    }
    const tr = el("tr", "value");
    if (f.step !== undefined) tr.dataset.step = String(f.step);
    const th = el("th");
    th.scope = "row";
    th.append(factName(f));
    tr.append(th, el("td", "num", f.value(a)), el("td", "num", f.value(b)));
    rows.push(tr);
  }
  document.querySelector("#evidence-body")!.replaceChildren(...rows);

  const narrow: HTMLElement[] = [el("p", "ev-who-line", `Selected: image ${a.test_index} (label ${a.label}, target ${a.target}). Comparison: image ${b.test_index} (label ${b.label}, target ${b.target}).`)];
  let list: HTMLDListElement | undefined;
  let g = "";
  for (const f of FACTS) {
    if (f.group !== g || !list) {
      g = f.group;
      list = el("dl", "ev-list");
      narrow.push(el("p", "ev-group", g), list);
    }
    const pair = el("div", "ev-pair");
    if (f.step !== undefined) pair.dataset.step = String(f.step);
    const dt = el("dt");
    dt.append(factName(f));
    pair.append(dt);
    for (const [who, row] of [["Selected", a], ["Comparison", b]] as const) {
      const dd = el("dd");
      dd.append(el("span", "who", `${who} `), el("span", "num", f.value(row)));
      pair.append(dd);
    }
    list.append(pair);
  }
  document.querySelector("#evidence-cards")!.replaceChildren(...narrow);
  showStep(step);
}

function renderClaims(): void {
  document.querySelector("#claims-list")!.replaceChildren(...data.claims.map((c) => {
    const li = el("li");
    li.append(el("code", undefined, c.id), el("span", "claim-label", ` ${c.label}. `), document.createTextNode(c.text));
    return li;
  }));
}

// Highlights appear only once the walkthrough has been used, so the resting page has no unexplained selection.
function showStep(i: number): void {
  step = i;
  const on = (k: VariantKey) => walkthroughUsed && VARIANTS[i].key === k;
  document.querySelectorAll<HTMLElement>("[data-step]").forEach((node) => node.classList.toggle("is-step", walkthroughUsed && Number(node.dataset.step) === i));
  document.querySelector("#row-final")!.classList.toggle("is-step", on("fa"));
  document.querySelector("#row-inter")!.classList.toggle("is-step", on("af"));
  document.querySelector("#axis-start")!.classList.toggle("is-step", on("ff"));
  document.querySelector("#axis-end")!.classList.toggle("is-step", on("aa"));
}

function stateText(s: "playing" | "paused" | "done"): void {
  playMode = s;
  const where = `step ${step + 1} of ${VARIANTS.length}, ${VARIANTS[step].name}`;
  playState.textContent = s === "playing" ? `Walkthrough playing: ${where}` : s === "paused" ? `Walkthrough paused at ${where}` : `Walkthrough done: ${where}`;
  playBtn.disabled = s === "playing";
  pauseBtn.disabled = s !== "playing";
}

function applyMotionPreference(): void {
  const reduce = reducedMotion.matches;
  for (const b of [playBtn, pauseBtn, resetBtn]) b.hidden = reduce;
  if (reduce) {
    playback?.pause();
    walkthroughUsed = false;
    showStep(VARIANTS.length - 1);
    playState.textContent = "Reduced motion is on, so the walkthrough does not play; all four variants are listed below.";
  }
}

function choose(a: number, b: number): void {
  selected = byIndex.has(a) ? a : data.default_case;
  compared = byIndex.has(b) ? b : data.compare_case;
  caseSelect.value = String(selected);
  compareSelect.value = String(compared);
  renderRuler();
  renderEvidence();
  writePrefs(PREFS_KEY, { selected, compared });
}

function wire(): void {
  if (wired) return;
  wired = true;
  document.querySelector<HTMLAnchorElement>("#go-case")!.addEventListener("click", (event) => {
    event.preventDefault();
    history.replaceState(null, "", "#case");
    document.querySelector("#case")!.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    caseSelect.focus({ preventScroll: true });
  });
  caseSelect.addEventListener("change", () => choose(Number(caseSelect.value), compared));
  compareSelect.addEventListener("change", () => choose(selected, Number(compareSelect.value)));
  playback = new Playback(VARIANTS.length, 1200, (i) => { showStep(i); if (!reducedMotion.matches) stateText(playMode); }, (s) => stateText(s));
  playBtn.addEventListener("click", () => {
    walkthroughUsed = true;
    if (step === VARIANTS.length - 1) playback!.jump(0);
    playback!.play();
  });
  pauseBtn.addEventListener("click", () => playback!.pause());
  resetBtn.addEventListener("click", () => { walkthroughUsed = true; playback!.reset(); });
  reducedMotion.addEventListener("change", applyMotionPreference);
  exportBtn.addEventListener("click", () => {
    const cases = [...new Set([selected, compared])].map((i) => byIndex.get(i)!);
    downloadJson("crown-split-cases.json", { kind: "crown-split-cases", selected, compared, cases }, data, ["C1", "C4", "C6", "C8"]);
  });
}

function render(d: StudyData): void {
  data = d;
  byIndex = new Map(d.cases.map((c) => [c.test_index, c]));
  fillSelects();
  renderClaims();
  wire();
  const prefs = readPrefs(PREFS_KEY, { selected: d.default_case, compared: d.compare_case });
  choose(Number(prefs.selected), Number(prefs.compared));
  stateText("done");
  playState.textContent = "Play steps through the four variants, from Fast-Lin to CROWN-Ada.";
  applyMotionPreference();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    render(await loadData());
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
