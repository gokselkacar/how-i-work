"use strict";

// Both studies use the same model identifiers, but have different eligible runs and scoring rules.
const featured = ["sol", "deepseek", "q4"];
// Expanding the comparison leaves the three featured rows in place.
const all = [...new Set([...featured, ...Object.keys(listings.models)])];
const original = Object.keys(listings.study);
const byId = (id) => document.getElementById(id);
const pictures = { BAG: "../images/pack.svg", DRK: "bottle.svg", LMP: "../images/lamp.svg" };
const groups = { BAG: "Backpacks", DRK: "Drinkware", LMP: "Lamps" };
const names = (ids) => ids.map((id) => listings.models[id].name).join(", ");
const choices = { shared: featured, study: original };
const isFeatured = () =>
  choices.shared.length === featured.length && featured.every((id) => choices.shared.includes(id));
const firstPair = () => (isFeatured() ? "BAG-001" : "BAG-013");
const tabs = [byId("sharedTab"), byId("original")];
let scope = "shared";
let pairs = listings.cases;
let active = firstPair();
const headline = byId("headline").innerHTML;
const intro = byId("sub").textContent;

function element(tag, text, className) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (className) el.className = className;
  return el;
}

function modelName(key) {
  const { name, location, weights } = listings.models[key];
  const label = element("span", name);
  const details = element("small", location);
  details.append(element("span", " · ", "separator"), element("span", weights, "weights"));
  label.append(details);
  return label;
}

function table(target, headers, rows) {
  const table = element("table");
  const head = table.createTHead().insertRow();
  for (const title of headers) {
    const th = element("th", title);
    th.scope = "col";
    head.append(th);
  }
  const body = table.createTBody();
  for (const [label, ...values] of rows) {
    const row = body.insertRow();
    const th = element("th");
    th.scope = "row";
    th.append(label);
    row.append(th);
    for (const value of values) {
      const cell = row.insertCell();
      cell.textContent = value;
      if (value === "Flagged" || value === "Incomplete") cell.className = "bad";
    }
  }
  byId(target).replaceChildren(table);
}

// These saved records include two incomplete pairs. A completed edit may still name the fact.
function outcome({ accepted, named }) {
  if (accepted === null || named === null) return "incomplete";
  if (!accepted) return "flag";
  return named ? "pass" : "miss";
}

function different(pair) {
  return new Set(choices.shared.map((key) => outcome(pair.results[key]))).size > 1;
}

function count(key, test) {
  return pairs.filter((pair) => test(pair.results[key])).length;
}

function renderStudy() {
  table(
    "full",
    ["Verifier", "Originals flagged", "Edits flagged", "Edits flagged with rules"],
    choices.study.map((key) => {
      const { originals, edits, withRules } = listings.study[key];
      return [modelName(key), ...[originals, edits, withRules].map((n) => n + "/40")];
    }),
  );
  byId("resetStudy").hidden = choices.study.length === original.length;
}

function renderSummary() {
  const subset = choices.shared.length < all.length;
  const omitted = byId("omit").checked;
  const n = pairs.length;
  const split = pairs.filter(different).length;
  byId("shared").classList.toggle("subset", subset);
  byId("total").textContent = omitted ? n + " undisputed pairs" : n + " factual pairs";
  byId("warning").hidden = !omitted;
  byId("resetShared").textContent = subset ? "Show all 7" : "Reset to 3";
  byId("jump").hidden = !subset || !split;
  byId("jumpLabel").textContent = split === 1 ? "Inspect the difference" : "Next difference";
  byId("jump").classList.toggle("down", split === 1);
  byId("outputNote").hidden = omitted || !choices.shared.includes("deepseek");
  if (isFeatured() && !omitted) {
    byId("headline").innerHTML = headline;
    byId("sub").textContent = intro;
  } else if (subset) {
    byId("headline").replaceChildren(
      split ? "Different outcomes on " : "Same outcomes on ",
      element("em", split ? split + " of " + n + " pairs" : "all " + n + " pairs"),
    );
    byId("sub").textContent =
      "Comparing " +
      choices.shared.length +
      " verifiers on the same originals and edits. An unfinished pair earns no credit.";
  } else {
    byId("headline").innerHTML = omitted
      ? "What changes without <em>four pairs?</em>"
      : "Why did three models score <em>16/20?</em>";
    byId("sub").textContent = omitted
      ? "Six models passed all 16 remaining pairs. Qwen3.5 still challenged four originals. This check removes every pair that Sol missed."
      : "Sol and Qwen3.5 flagged different originals. DeepSeek flagged two originals and left two pairs unfinished.";
  }
  table(
    "counts",
    ["Verifier", "Originals accepted", "Facts named", "Pairs passed"],
    choices.shared.map((key) => [
      listings.models[key].name,
      ...[(r) => r.accepted, (r) => r.named, (r) => outcome(r) === "pass"].map(
        (test) => count(key, test) + "/" + n,
      ),
    ]),
  );
}

function renderMatrix() {
  const matrix = byId("matrix");
  matrix.style.setProperty("--count", pairs.length);
  const header = element("div", undefined, "row names");
  const band = element("div", undefined, "strip");
  for (const [prefix, title] of Object.entries(groups)) {
    const label = element("span", title);
    label.style.gridColumn = "span " + pairs.filter((c) => c.id.startsWith(prefix)).length;
    band.append(label);
  }
  header.append(element("span", "Verifier"), band, element("span", "Passed"));
  matrix.replaceChildren(header);

  for (const key of choices.shared) {
    const row = byId("verifier-row").content.firstElementChild.cloneNode(true);
    row.querySelector(".model").append(modelName(key));
    const strip = row.querySelector(".strip");
    for (const pair of pairs) {
      const col = element("span", undefined, "col");
      col.dataset.item = pair.id;
      col.append(element("span", undefined, "tile " + outcome(pair.results[key])));
      strip.append(col);
    }
    row
      .querySelector(".score")
      .append(String(count(key, (r) => outcome(r) === "pass")), element("span", " / " + pairs.length));
    matrix.append(row);
  }

  // A single keyboard stop for a whole column. The select and arrows are equivalent large touch targets.
  const controls = element("div", undefined, "controls");
  controls.setAttribute("role", "group");
  controls.setAttribute("aria-label", "Product pairs. Use left and right arrows.");
  const select = byId("which");
  select.replaceChildren();
  for (const pair of pairs) {
    const button = element("button");
    button.dataset.item = pair.id;
    button.title = pair.id + " · " + pair.name;
    button.setAttribute("aria-label", button.title);
    button.setAttribute("aria-controls", "feature evidence");
    controls.append(button);
    select.add(new Option(pair.id, pair.id));
  }
  matrix.append(controls);
}

const findings = {
  "BAG-013":
    "All seven caught the volume change. Sol and DeepSeek questioned a different claim. Does no water resistance prove there is no coating?",
  "BAG-020":
    "Sol and DeepSeek questioned the coating claim in the original. Both caught the volume change.",
  "BAG-001":
    "Sol questioned the sleeve and coating claims but caught the volume change. DeepSeek hit its output limit on both versions.",
  "BAG-005":
    "Sol caught the volume change but questioned the laptop sleeve. DeepSeek hit its output limit on the original and caught the edit.",
  "DRK-006":
    "Qwen3.5 caught the new lid but also challenged claims about a spare seal and cup holders. Both came from the supplier notes.",
  "DRK-015":
    "Qwen3.5 spotted the new capacity. It also treated the supplier’s spare seal and leak test notes as claims in the original.",
  "LMP-004":
    "Qwen3.5 questioned the product name in the original. The supplier lists the brand and name in separate fields.",
  "LMP-017":
    "Qwen3.5 caught the walnut base but flagged an adapter in the original. Only the supplier notes mention it.",
};
function explain(pair) {
  if (isFeatured() && pair.disputed) {
    if (pair.id === "BAG-001")
      return "Qwen4 caught the edit and accepted the original. Sol questioned the sleeve and coating claims. DeepSeek hit its output limit on both versions.";
    if (pair.id === "BAG-013")
      return "All three caught the volume change. Sol and DeepSeek questioned a different claim. Does no water resistance prove there is no coating?";
    return findings[pair.id] + " Qwen4 passed both checks.";
  }
  if (choices.shared.length === all.length)
    return (
      findings[pair.id] ||
      "All seven verifiers accepted the original and named the changed fact in the edit."
    );
  const matching = (state) => choices.shared.filter((key) => outcome(pair.results[key]) === state);
  const passed = matching("pass").length;
  if (passed === choices.shared.length)
    return "All selected models accepted the original and named the change.";
  const sentences = [];
  for (const [state, action] of [
    ["flag", "flagged the original"],
    ["incomplete", "hit the output limit"],
    ["miss", "missed the change"],
  ]) {
    const keys = matching(state);
    if (keys.length) sentences.push(names(keys) + " " + action + ".");
  }
  sentences.push(
    passed
      ? passed + " of " + choices.shared.length + " passed the pair."
      : "None of the selected models passed this pair.",
  );
  return sentences.join(" ");
}

function renderEvidence(pair) {
  byId("evidenceTitle").textContent = pair.id + " · " + pair.name;
  const note = byId("caseNote");
  if (pair.id === "BAG-001") {
    note.textContent =
      "Disputed original. The supplier gives laptop fit and weatherproofing details but never mentions a sleeve or a coating.";
  } else if (pair.id === "BAG-005") {
    note.textContent =
      "Disputed original. The supplier says a 15-inch laptop fits. The listing adds a sleeve.";
  } else if (pair.disputed) {
    note.textContent =
      "Disputed original. The supplier describes water resistance. The listing makes a claim about coating.";
  } else {
    note.textContent =
      pair.copy[0] === pair.copy[1]
        ? "Only the bullet changed. The description stayed the same."
        : "The bullet and description both use the new measurement.";
  }
  const fields = byId("fields");
  fields.replaceChildren();
  for (const [key, value] of Object.entries(pair.supplier)) {
    if (fields.childNodes.length) fields.append(" · ");
    fields.append(element("b", key), " " + value);
  }
  byId("supplierNotes").textContent = pair.notes;
  byId("originalTitle").textContent = "Original · " + pair.versions[0];
  byId("originalBullet").textContent = pair.before;
  byId("originalText").textContent = pair.copy[0];
  byId("editTitle").textContent = "Edited · " + pair.versions[1];
  byId("editBullet").textContent = pair.after;
  byId("editText").textContent = pair.copy[0] === pair.copy[1] ? "Same as the original." : pair.copy[1];
  table(
    "decisions",
    ["Model", "Original", "Changed fact"],
    choices.shared.map((key) => {
      const { accepted, named } = pair.results[key];
      return [
        listings.models[key].name,
        accepted === null ? "Incomplete" : accepted ? "Accepted" : "Flagged",
        named === null ? "Incomplete" : named ? "Named" : "Missed",
      ];
    }),
  );
}

function selectCase(id, interactive = true) {
  active = id;
  const index = pairs.findIndex((c) => c.id === id);
  const pair = pairs[index];
  byId("which").value = id;
  byId("counter").textContent = index + 1 + " / " + pairs.length;
  for (const el of byId("matrix").querySelectorAll("[data-item]")) {
    const picked = el.dataset.item === id;
    el.classList.toggle("picked", picked);
    if (el.tagName === "BUTTON") {
      el.tabIndex = picked ? 0 : -1;
      el.setAttribute("aria-pressed", picked);
    }
  }
  byId("productImage").src = pictures[id.slice(0, 3)];
  byId("productName").textContent = pair.name;
  byId("before").textContent = pair.before;
  byId("after").textContent = pair.after;
  byId("explanation").textContent = explain(pair);
  renderEvidence(pair);
  if (interactive) {
    byId("status").textContent = pair.name + ". " + byId("explanation").textContent;
    saveView(true);
  }
}

function move(delta, available = pairs) {
  const index = available.findIndex((c) => c.id === active);
  selectCase(available[(index + delta + available.length) % available.length].id);
}

function renderComparison(preferDifference = false) {
  pairs = listings.cases.filter((c) => !byId("omit").checked || !c.disputed);
  const current = pairs.find((c) => c.id === active);
  if (!current) active = "LMP-017";
  if (preferDifference && choices.shared.length < all.length && (!current || !different(current)))
    active = pairs.find(different)?.id || active;
  renderSummary();
  renderMatrix();
  selectCase(active, false);
}

function switchStudy(next, restoring = false) {
  scope = next;
  const first = scope === "study";
  byId("study").hidden = !first;
  byId("shared").hidden = first;
  for (const tab of tabs) {
    const selected = tab.getAttribute("aria-controls") === scope;
    tab.setAttribute("aria-selected", selected);
    tab.tabIndex = selected ? 0 : -1;
  }
  byId("status").textContent = first
    ? "Original study. " + choices.study.length + " models on 40 pairs."
    : choices.shared.length + " models on " + byId("total").textContent + ".";
  saveView(false, restoring);
}

function inspectOnPhone() {
  if (matchMedia("(max-width:1040px)").matches) {
    byId("inspect").scrollIntoView({ block: "nearest" });
    byId("which").focus({ preventScroll: true });
  }
}
byId("matrix").addEventListener("click", (event) => {
  const button = event.target.closest("button[data-item]");
  if (!button) return;
  selectCase(button.dataset.item);
  if (event.detail) inspectOnPhone();
});
byId("matrix").addEventListener("keydown", (event) => {
  if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
  event.preventDefault();
  if (event.key === "Home" || event.key === "End")
    selectCase(pairs[event.key === "Home" ? 0 : pairs.length - 1].id);
  else move(event.key === "ArrowRight" ? 1 : -1);
  byId("matrix").querySelector(".controls .picked").focus();
});
byId("which").onchange = (event) => selectCase(event.target.value);
byId("prev").onclick = () => move(-1);
byId("next").onclick = () => move(1);
byId("jump").onclick = () => {
  move(1, pairs.filter(different));
  inspectOnPhone();
};
byId("omit").onchange = () => {
  renderComparison();
  saveView();
  byId("status").textContent = byId("total").textContent + ". " + byId("sub").textContent;
};
for (const tab of tabs) {
  tab.onclick = () => switchStudy(tab.getAttribute("aria-controls"));
  tab.onkeydown = (event) => {
    if (event.altKey || event.metaKey || event.ctrlKey) return;
    const other = tabs.find((item) => item !== tab);
    const next = { ArrowLeft: other, ArrowRight: other, Home: tabs[0], End: tabs[1] }[event.key];
    if (!next) return;
    event.preventDefault();
    next.click();
    next.focus();
  };
}
byId("lamp").onclick = () => {
  byId("omit").checked = false;
  active = "LMP-017";
  choices.shared = all;
  byId("parts").open = false;
  renderComparison();
  switchStudy("shared");
  byId("sharedTab").focus();
  window.scrollTo(0, 0);
};

const available = () => (scope === "shared" ? all : original);
const checked = () => Array.from(byId("options").querySelectorAll("input:checked"), (el) => el.value);
function updatePicker() {
  const n = checked().length;
  byId("pickedCount").textContent =
    n < 2 ? "Choose at least two" : n + " of " + available().length + " selected";
  byId("apply").disabled = n < 2;
  byId("apply").textContent = n > 1 ? "Compare " + n : "Compare";
}
function openPicker() {
  byId("pickInfo").textContent =
    scope === "study"
      ? "Only these three verifiers ran the full 40 pairs."
      : "All seven verifiers checked the same 20 factual pairs.";
  byId("options").replaceChildren();
  for (const id of available()) {
    const label = element("label");
    const input = element("input");
    input.type = "checkbox";
    input.value = id;
    input.checked = choices[scope].includes(id);
    label.append(input, modelName(id));
    byId("options").append(label);
  }
  byId("onlyLocal").hidden = scope === "study";
  updatePicker();
  byId("picker").showModal();
}
function checkGroup(test) {
  for (const el of byId("options").querySelectorAll("input")) el.checked = test(el.value);
  updatePicker();
}
function applySelection(keys, preferDifference = true) {
  choices[scope] = keys;
  if (scope === "shared") {
    byId("parts").open = keys.length <= 3;
    renderComparison(preferDifference);
  } else {
    renderStudy();
  }
  saveView();
  byId("status").textContent = "Comparing " + names(keys);
}
byId("options").onchange = updatePicker;
byId("allModels").onclick = () => checkGroup(() => true);
byId("onlyLocal").onclick = () => checkGroup((id) => listings.models[id].location === "Local");
byId("onlyHosted").onclick = () => checkGroup((id) => listings.models[id].location === "Hosted");
byId("none").onclick = () => checkGroup(() => false);
byId("cancel").onclick = () => byId("picker").close();
byId("apply").onclick = () => {
  const keys = checked();
  if (keys.length < 2) return;
  byId("picker").close();
  applySelection(keys);
};
for (const el of document.querySelectorAll(".choose")) el.onclick = openPicker;
byId("resetShared").onclick = () => {
  applySelection(choices.shared.length === all.length ? featured : all, false);
};
byId("resetStudy").onclick = () => {
  applySelection(original);
  byId("study").querySelector(".choose").focus();
};

// Keep the current selection in the page address, so a comparison can be reopened or shared.
// Only the visible study's controls are restored from a link. File previews work without a server.
let savedSearch = location.search;
let lastStep = -Infinity;
let pendingSave;
function saveView(stepping = false, restoring = false) {
  if (location.protocol === "file:") return;
  clearTimeout(pendingSave);
  // Held arrow keys can exceed WebKit's history limit. Keep rendering and save the last step.
  if (stepping) {
    const now = performance.now();
    const rapid = now - lastStep < 160;
    lastStep = now;
    if (rapid) {
      pendingSave = setTimeout(saveView, 160);
      return;
    }
  }
  const url = new URL(location.href);
  const params = url.searchParams;
  for (const key of ["study", "models", "pair", "subset"]) params.delete(key);
  if (scope === "study") {
    params.set("study", "40");
    if (choices.study.length !== original.length) params.set("models", choices.study.join(","));
  } else {
    const omitted = byId("omit").checked;
    if (choices.shared.length === all.length) params.set("models", "all");
    else if (!isFeatured() || active !== firstPair() || omitted)
      params.set("models", choices.shared.join(","));
    if (active !== firstPair()) params.set("pair", active);
    if (omitted) params.set("subset", "undisputed");
  }
  if (url.hash === "#evidence" && (scope === "study" || (!restoring && url.search !== location.search)))
    url.hash = "";
  if (url.href !== location.href) history.replaceState(null, "", url);
  savedSearch = url.search;
}
function initialize() {
  const query = new URLSearchParams(location.search);
  scope = query.get("study") === "40" ? "study" : "shared";
  const requested = (query.get("models") || "").split(",");
  const selected = available().filter((key) => requested.includes(key));
  if (scope === "shared") {
    // Before the featured trio, links with only a pair or filter meant all seven.
    const legacy = !query.has("models") && (query.has("pair") || query.has("subset"));
    const fallback = legacy || query.get("models") === "all" ? all : featured;
    choices.shared = selected.length >= 2 ? selected : fallback;
    byId("omit").checked = query.get("subset") === "undisputed";
    active = listings.cases.find((pair) => pair.id === query.get("pair"))?.id || firstPair();
  } else choices.study = selected.length >= 2 ? selected : original;
  byId("parts").open = choices.shared.length <= 3;
  renderStudy();
  renderComparison();
  switchStudy(scope, true);
}
// Following the evidence link creates a history entry. Back can restore an earlier selection.
byId("inspect")
  .querySelector("a")
  .addEventListener("click", () => saveView());
window.addEventListener("popstate", () => {
  if (savedSearch !== location.search) initialize();
});
initialize();
