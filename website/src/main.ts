import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Strike { line: number; text: string; outcome: "reject" | "accept"; category: string; notice: string; control: "accept" | "reject" }
interface Case { program: string; name: string; original: string; source: string[]; strikes: Strike[] }
type Data = StudyData & { cases: Case[] };

const PREFS_KEY = "study-110-bench";
const SAVED_PROGRAM = "compiler/tests/should-pass/code-generation/functions/NoRet.via";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text) node.textContent = text;
  return node;
}

const shortPath = (p: string) => p.replace(/^compiler\/tests\/should-pass\//, "");
const verdictText = (s: Strike) => (s.outcome === "reject" ? `rejected: ${s.category}` : "accepted: still compiles");

function listing(target: HTMLElement, c: Case, strike: Strike, compare?: Strike): void {
  target.replaceChildren();
  const ol = el("ol", "src");
  c.source.forEach((line, i) => {
    const li = el("li");
    li.value = i + 1;
    const code = el("code", "", line || " ");
    li.append(code);
    if (i + 1 === strike.line) {
      li.className = "struck";
      li.append(el("span", `mark-note ${strike.outcome}`, verdictText(strike)));
      li.setAttribute("aria-label", `Line ${i + 1}, struck: ${line.trim()}. ${verdictText(strike)}`);
    } else if (compare && i + 1 === compare.line) {
      li.className = "compared";
      li.append(el("span", "mark-note compare", `compare: ${compare.outcome === "reject" ? "rejected" : "accepted"}`));
    }
    ol.append(li);
  });
  target.append(ol);
}

function claimText(data: StudyData, id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function renderStrip(data: Data): void {
  const body = $("#strip").querySelector("tbody")!;
  body.replaceChildren();
  for (const c of data.cases) {
    const tr = el("tr");
    const th = el("th", "mono", shortPath(c.program));
    th.scope = "row";
    const marks = el("td", "marks");
    for (const s of c.strikes) {
      const m = el("span", `mark ${s.outcome === "reject" ? "rej" : "acc"}`);
      m.setAttribute("role", "img");
      m.setAttribute("aria-label", `line ${s.line} ${s.outcome === "reject" ? "rejected" : "accepted"}`);
      marks.append(m);
    }
    const cats = [...new Set(c.strikes.filter((s) => s.outcome === "reject").map((s) => s.category))];
    tr.append(th, marks, el("td", "cats", cats.join(", ") || "none rejected"));
    body.append(tr);
  }
}

function render(data: Data): void {
  for (const id of ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9"]) {
    const node = document.querySelector(`#${id.toLowerCase()}-text`);
    if (node) node.textContent = claimText(data, id);
  }
  $("#prov").textContent = `${data.package_version}, sha256 ${data.data_sha256}`;

  const saved = data.cases.find((c) => c.program === SAVED_PROGRAM) ?? data.cases[0];
  const savedStrike = saved.strikes[0];
  $("#saved-name").textContent = `${shortPath(saved.program)}, line ${savedStrike.line} struck`;
  listing($("#saved-listing"), saved, savedStrike);
  $("#saved-verdict").textContent = `Deleted: ${savedStrike.text}. Compiler: ${verdictText(savedStrike)}. Same line repeated: ${savedStrike.control === "accept" ? "accepted" : "rejected"}.`;

  renderStrip(data);

  const programSel = $<HTMLSelectElement>("#program");
  const compareSel = $<HTMLSelectElement>("#compare");
  const options = $("#strike-options");
  programSel.replaceChildren(...data.cases.map((c, i) => new Option(shortPath(c.program), String(i))));

  const prefs = readPrefs(PREFS_KEY, { program: SAVED_PROGRAM, line: 0 });
  let caseIdx = Math.max(0, data.cases.findIndex((c) => c.program === prefs.program));
  let strikeIdx = 0;
  let compareIdx = -1;
  const lineIdx = data.cases[caseIdx].strikes.findIndex((s) => s.line === prefs.line);
  if (lineIdx >= 0) strikeIdx = lineIdx;

  const current = () => data.cases[caseIdx];

  function show(): void {
    const c = current();
    const s = c.strikes[strikeIdx];
    const cmp = compareIdx >= 0 && compareIdx !== strikeIdx ? c.strikes[compareIdx] : undefined;
    programSel.value = String(caseIdx);
    options.querySelectorAll<HTMLInputElement>("input").forEach((r, i) => { r.checked = i === strikeIdx; });
    $("#ev-title").textContent = `${shortPath(c.program)}, line ${s.line} struck`;
    listing($("#ev-listing"), c, s, cmp);
    const result = $("#ev-result");
    result.textContent = verdictText(s);
    result.dataset.outcome = s.outcome;
    $("#ev-notice").textContent = s.notice || "No notice: the compiler accepted the edited program and printed a protocol assignment.";
    $("#ev-control").textContent = `Repeating "${s.text}" instead: ${s.control === "accept" ? "accepted" : "rejected"}.`;
    $("#ev-compare").textContent = cmp ? `Line ${cmp.line}, "${cmp.text}": ${verdictText(cmp)}.` : c.strikes.length > 1 ? "Choose a line above to compare." : "No other line in this program.";
    writePrefs(PREFS_KEY, { program: c.program, line: s.line });
  }

  function buildLineControls(): void {
    const c = current();
    options.replaceChildren();
    c.strikes.forEach((s, i) => {
      const id = `strike-${i}`;
      const wrap = el("div", "radio");
      const input = el("input");
      input.type = "radio";
      input.name = "strike";
      input.id = id;
      input.value = String(i);
      input.addEventListener("change", () => { strikeIdx = i; show(); });
      const label = el("label", "mono", `line ${s.line}: ${s.text}`);
      label.htmlFor = id;
      wrap.append(input, label);
      options.append(wrap);
    });
    compareSel.replaceChildren(new Option("None", "-1"), ...c.strikes.map((s, i) => new Option(`line ${s.line}: ${s.text}`, String(i))));
    compareSel.value = "-1";
    compareSel.disabled = c.strikes.length < 2;
    compareIdx = -1;
  }

  programSel.onchange = () => { caseIdx = Number(programSel.value); strikeIdx = 0; playback.reset(); buildLineControls(); show(); };
  compareSel.onchange = () => { compareIdx = Number(compareSel.value); show(); };

  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const playState = $("#playstate");
  const playback = new Playback(current().strikes.length, 1200, (i) => {
    const n = current().strikes.length;
    strikeIdx = Math.min(i, n - 1);
    show();
  }, (state) => { playState.textContent = state; playBtn.disabled = state === "playing"; });
  playBtn.onclick = () => {
    playback.setSteps(current().strikes.length);
    playback.reset();
    playback.play();
  };
  pauseBtn.onclick = () => playback.pause();
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);

  $("#export").onclick = () => {
    const c = current();
    const s = c.strikes[strikeIdx];
    const cmp = compareIdx >= 0 && compareIdx !== strikeIdx ? c.strikes[compareIdx] : null;
    downloadJson(`strike-${c.name.replace(/\W+/g, "-")}-line-${s.line}.json`, {
      program: c.program, line: s.line, struck_text: s.text, outcome: s.outcome, category: s.category, control: s.control,
      compare: cmp ? { line: cmp.line, outcome: cmp.outcome } : null, source_commit: "34b7a4d",
    }, data, ["C1", "C3", "C5"]);
  };

  buildLineControls();
  show();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
