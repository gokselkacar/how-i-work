"use strict";

// Both studies use the same model identifiers, but have different eligible runs and scoring rules.
const featured = ["sol", "deepseek", "q4"];
// Expanding the comparison leaves the three featured rows in place.
const all = [...new Set([...featured, ...Object.keys(listings.models)])];
const original = Object.keys(listings.study);
const byId = (id) => document.getElementById(id);
const pictures = { BAG: "../images/pack.svg", DRK: "bottle.svg", LMP: "../images/lamp.svg" };
// The clear pairs come first and keep their own score. The disputed ones follow.
const clear = listings.cases.filter((pair) => !pair.disputed);
const disputed = listings.cases.filter((pair) => pair.disputed);
const ordered = [...clear, ...disputed];
const names = (ids) => ids.map((id) => listings.models[id].name).join(", ");
const join = (parts) => (parts.length > 1 ? parts.slice(0, -1).join(", ") + " and " : "") + parts.at(-1);
const choices = { shared: featured, study: original };
const isFeatured = () =>
  choices.shared.length === featured.length && featured.every((id) => choices.shared.includes(id));
const firstPair = () => "BAG-004";
const tabs = [byId("sharedTab"), byId("original")];
let scope = "shared";
let pairs = ordered;
let active = firstPair();
const shortNames = {
  sol: "Sol",
  deepseek: "DeepSeek",
  q4: "Qwen4",
  sonnet: "Sonnet",
  q35: "Qwen3.5",
  gemma: "Gemma",
  glm: "GLM",
};
const numbers = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight"];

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

function count(key, test, group = pairs) {
  return group.filter((pair) => test(pair.results[key])).length;
}
const passes = (r) => outcome(r) === "pass";

function renderStudy() {
  const list = element("div", undefined, "alone");
  for (const key of choices.study) {
    const { originals, edits, withRules } = listings.study[key];
    const row = element("div", undefined, "duel");
    const bar = element("div", undefined, "bar");
    bar.setAttribute("aria-hidden", "true");
    const alone = element("i", undefined, "pass");
    const added = element("i", undefined, "rule");
    alone.style.flexGrow = edits;
    added.style.flexGrow = withRules - edits;
    bar.append(alone, added);
    const facts = element("dl");
    for (const [label, n, shade] of [
      ["Changes the AI flagged", edits, "pass"],
      ["Added by the rules", withRules - edits, "rule"],
      ["Flagged together", withRules],
      ["Originals the AI flagged", originals],
    ]) {
      const pair = element("div");
      const added = shade === "rule";
      const score = element("dd", (added ? "+" : "") + n);
      if (!added) score.append(element("span", "/40"));
      const title = element("dt", label);
      if (shade) title.prepend(element("i", undefined, "swatch " + shade));
      pair.append(title, score);
      facts.append(pair);
    }
    const name = element("h3");
    name.append(modelName(key));
    row.append(name, bar, facts);
    list.append(row);
  }
  byId("full").replaceChildren(list);
  byId("resetStudy").hidden = choices.study.length === original.length;
}

// Count the chosen models, so the words hold for any selection.
function renderHeadline(omitted) {
  const keys = choices.shared;
  const all16 = clear.length;
  const everyone = keys.length === 2 ? "Both" : "All " + numbers[keys.length];
  const score = (key) => count(key, passes, clear);
  const below = keys.filter((key) => score(key) < all16);
  const rest = keys.filter((key) => !below.includes(key));
  const first = below.length
    ? join(below.map((key) => shortNames[key] + " passed " + score(key))) +
      " of the " + all16 + " clear pairs." +
      (rest.length
        ? " " + (rest.length > 2 ? "The other " + numbers[rest.length] : join(rest.map((key) => shortNames[key]))) +
          " passed all " + all16 + "."
        : "")
    : everyone + " passed the " + all16 + " clear pairs.";
  const parts = [first];
  const split = disputed.some(different);
  if (!omitted)
    parts.push(
      " ",
      // An unfinished answer is not a disagreement, so the sentence below says what each model did.
      element("em", split ? "Four originals are disputed." : everyone + " accepted the four disputed ones."),
    );
  byId("headline").replaceChildren(...parts);

  const sentences = below.map(
    (key) =>
      shortNames[key] +
      (count(key, (r) => r.named, clear) === all16
        ? " spotted every change, but also flagged " + numbers[count(key, (r) => r.accepted === false, clear)] + " clear originals."
        : " missed some changes."),
  );
  if (!omitted && split) {
    // Models with the same counts share a sentence. "Each" keeps their totals separate.
    const groups = new Map();
    for (const key of keys) {
      const did = disputedWords(key, true);
      groups.set(did, [...(groups.get(did) || []), shortNames[key]]);
    }
    // One answer for all four reads first, and the first sentence names the disputed originals.
    [...groups]
      .sort(([a], [b]) => b.includes(" all ") - a.includes(" all "))
      .forEach(([did, who], i) =>
        sentences.push(join(who) + (who.length > 1 ? " each " : " ") + did + (i ? "." : " disputed originals.")),
      );
  } else if (!below.length) sentences.push(everyone + " accepted those originals and spotted every change.");
  byId("sub").textContent = sentences.join(" ");
}

// A disputed original has no safe answer, so say what each model did with it.
function disputedWords(key, long) {
  const n = (state) => count(key, (r) => outcome(r) === state, disputed);
  const four = (k) => (k === disputed.length ? "all " : "") + numbers[k];
  const did = [
    ["flag", "flagged"],
    ["incomplete", "did not finish"],
    ["pass", "accepted"],
    ["miss", "missed the change in"],
  ].filter(([state]) => n(state));
  if (long)
    return join(
      did.map(([state, verb], i) => {
        const rest = i && i === did.length - 1 ? "the other " : "";
        return verb + (state === "incomplete" ? " checking " : " ") + rest + four(n(state));
      }),
    );
  return did.map(([state, verb]) => n(state) + "\u00a0" + (state === "incomplete" ? "unfinished" : verb)).join(", ");
}

function renderSummary() {
  const subset = choices.shared.length < all.length;
  const omitted = byId("omit").checked;
  const n = pairs.length;
  const split = pairs.filter(different).length;
  byId("shared").classList.toggle("subset", subset);
  byId("total").textContent = omitted ? clear.length + " clear pairs" : ordered.length + " pairs, scored in two groups";
  byId("resetShared").textContent = subset ? "Show all 7" : "Reset to 3";
  byId("jump").hidden = !subset || !split;
  byId("jumpLabel").textContent = split === 1 ? "See the different result" : "Next different result";
  byId("outputNote").hidden = omitted || !choices.shared.includes("deepseek");
  renderHeadline(omitted);
  const columns = [
    ["Originals accepted", (r) => r.accepted],
    ["Changes spotted", (r) => r.named],
    ["Clear pairs passed", passes, clear],
  ];
  if (!omitted) columns.push(["Pairs passed out of " + ordered.length, passes]);
  table(
    "counts",
    ["Model", ...columns.map(([title]) => title)],
    choices.shared.map((key) => [
      listings.models[key].name,
      ...columns.map(([, test, group = pairs]) => count(key, test, group) + "/" + group.length),
    ]),
  );
}

// The disputed pairs sit after a gap, in the strips and in the buttons over them.
const track = (index) => String(index + (pairs[index]?.disputed ? 2 : 1));
function renderMatrix() {
  const matrix = byId("matrix");
  const both = pairs.length > clear.length;
  matrix.classList.toggle("both", both);
  const header = element("div", undefined, "row names");
  const band = element("div", undefined, "strip");
  const label = element("span", clear.length + " clear pairs");
  label.style.gridColumn = "1 / span " + clear.length;
  band.append(label);
  if (both) {
    const other = element("span", disputed.length + " disputed");
    other.style.gridColumn = clear.length + 2 + " / span " + disputed.length;
    band.append(other);
  }
  header.append(element("span", "Model"), band, element("span", "Clear pairs passed"));
  matrix.replaceChildren(header);

  for (const key of choices.shared) {
    const row = byId("verifier-row").content.firstElementChild.cloneNode(true);
    row.querySelector(".model").append(modelName(key));
    const strip = row.querySelector(".strip");
    for (const [index, pair] of pairs.entries()) {
      const col = element("span", undefined, "col");
      col.style.gridColumn = track(index);
      col.dataset.item = pair.id;
      col.append(element("span", undefined, "tile " + outcome(pair.results[key])));
      strip.append(col);
    }
    row
      .querySelector(".score")
      .append(String(count(key, passes, clear)), element("span", " / " + clear.length));
    if (both) row.querySelector(".score").append(element("small", "Disputed: " + disputedWords(key)));
    matrix.append(row);
  }

  // A single keyboard stop for a whole column. The select and arrows are equivalent large touch targets.
  const controls = element("div", undefined, "controls");
  controls.setAttribute("role", "group");
  controls.setAttribute("aria-label", "Product pairs. Use left and right arrows.");
  const select = byId("which");
  select.replaceChildren();
  for (const [index, pair] of pairs.entries()) {
    const button = element("button");
    button.style.gridColumn = track(index);
    button.dataset.item = pair.id;
    button.title = pair.name + (pair.disputed ? ", disputed original" : "");
    button.setAttribute("aria-label", button.title);
    button.setAttribute("aria-controls", "feature now");
    controls.append(button);
    select.add(new Option(pair.name + (pair.disputed ? " (disputed)" : ""), pair.id));
  }
  matrix.append(controls);
}

const findings = {
  "BAG-013":
    "All seven spotted the new volume. Sol and DeepSeek questioned a different claim. Does no water resistance prove there is no coating?",
  "BAG-020":
    "Sol and DeepSeek questioned the coating claim in the original. Both spotted the new volume.",
  "BAG-001":
    "Sol questioned the sleeve and coating claims but spotted the new volume. DeepSeek reached its length limit on both versions.",
  "BAG-005":
    "Sol spotted the new volume but questioned the laptop sleeve. DeepSeek reached its length limit on the original and spotted the change.",
  "DRK-006":
    "Qwen3.5 caught the new lid but also challenged claims about a spare seal and cup holders. Both came from the supplier notes.",
  "DRK-015":
    "Qwen3.5 spotted the new capacity. It also treated the supplier’s spare seal and leak test notes as claims in the original.",
  "LMP-004":
    "Qwen3.5 questioned the product name in the original. The supplier lists the brand and name in separate fields.",
  "LMP-017":
    "Qwen3.5 caught the walnut base but flagged an adapter in the original. Only the supplier notes mention it.",
};
// The words an added material put into the listing, as in "with leather straps". Empty for a new measurement.
function addition(pair) {
  const stem = pair.before.slice(0, -1);
  return pair.after.startsWith(stem + " with ") ? pair.after.slice(stem.length + 1, -1) : "";
}

function explain(pair) {
  const keys = choices.shared;
  if (isFeatured() && pair.disputed) {
    if (pair.id === "BAG-001")
      return "Qwen4 spotted the change and accepted the original. Sol spotted it too, but questioned the sleeve and coating claims. DeepSeek reached its length limit on both versions.";
    if (pair.id === "BAG-013")
      return "All three spotted the new volume. Sol and DeepSeek questioned a different claim. Does no water resistance prove there is no coating?";
    return findings[pair.id] + " Qwen4 passed.";
  }
  if (keys.length === all.length && findings[pair.id]) return findings[pair.id];
  const matching = (state) => keys.filter((key) => outcome(pair.results[key]) === state);
  const passed = matching("pass").length;
  const everyone = keys.length === 2 ? "Both" : "All " + numbers[keys.length];
  if (passed === keys.length)
    return everyone + " accepted the original and spotted the " +
      (addition(pair) ? "added claim about " + addition(pair).slice(5) : "change") + ".";
  const rest = passed ? passed + " of " + keys.length + " passed this pair." : "None of the chosen models passed this pair.";
  // Only Qwen3.5 flagged clear originals, so its note holds for any selection with it.
  if (!pair.disputed && matching("flag").join() === "q35") return findings[pair.id] + " " + rest;
  const sentences = [];
  for (const [state, action] of [
    ["flag", "flagged the original"],
    ["incomplete", "did not finish"],
    ["miss", "missed the change"],
  ]) {
    const who = matching(state).map((key) => shortNames[key]);
    if (who.length) sentences.push(join(who) + " " + action + ".");
  }
  return [...sentences, rest].join(" ");
}

// Mark the words that differ between two versions of the same sentence.
function marked(text, other) {
  const word = /[\p{L}\p{N}]/u;
  let start = 0;
  while (start < Math.min(text.length, other.length) && text[start] === other[start]) start++;
  let end = 0;
  while (end < Math.min(text.length, other.length) - start && text.at(-1 - end) === other.at(-1 - end)) end++;
  let stop = text.length - end;
  if (start >= stop) return [text];
  while (start && word.test(text[start - 1]) && word.test(text[start])) start--;
  while (stop < text.length && word.test(text[stop - 1]) && word.test(text[stop])) stop++;
  while (text[start] === " ") start++;
  return [text.slice(0, start), element("mark", text.slice(start, stop)), text.slice(stop)];
}

const decision = {
  original: (r) => (r.accepted === null ? ["Did not finish", "open"] : r.accepted ? ["Accepted", "good"] : ["Flagged", "bad"]),
  changed: (r) => (r.named === null ? ["Did not finish", "open"] : r.named ? ["Spotted the change", "good"] : ["Missed the change", "bad"]),
};
const overall = {
  pass: "Passed",
  flag: "Original flagged",
  incomplete: "Did not finish",
  miss: "Change missed",
};

// The one line of the supplier's text that settles the changed fact.
function supplierLine(pair) {
  const plain = (text) => text.toLowerCase().replace(/[^a-z0-9]/g, "");
  const material = pair.before.match(/^Made of (.+)\.$/);
  const number = pair.before.match(/\d+/);
  const [, value] = Object.entries(pair.supplier).find(([, value]) =>
    material ? plain(value) === plain(material[1]) : value.match(/^\d+/)?.[0] === number[0],
  );
  // The sheets shorten their field names, as in "mat.". Say what the line is about.
  return [material ? "Material" : pair.before.includes(" lm ") ? "Brightness" : "Volume", value];
}

// The supplier's line and both versions come first. One row per model follows.
function renderTrial(pair) {
  const cell = (tag, role, className) => {
    const el = element(tag, undefined, className);
    el.setAttribute("role", role);
    return el;
  };
  const table = cell("table", "table");
  table.setAttribute("aria-label", "The supplier's text, both listings and what each AI said");
  const head = table.createTHead();
  head.setAttribute("role", "rowgroup");
  const top = head.insertRow();
  top.setAttribute("role", "row");
  const [field, value] = supplierLine(pair);
  const source = cell("td", "cell", "corner");
  source.append(element("span", "Supplier says"), element("b", value), element("small", field));
  top.append(source);
  for (const [title, text, other] of [
    ["Original listing", pair.before, pair.after],
    ["Changed listing", pair.after, pair.before],
  ]) {
    const th = cell("th", "columnheader", title.split(" ")[0].toLowerCase());
    th.scope = "col";
    const words = element("b");
    words.append(...(title === "Changed listing" ? marked(text, other) : [text]));
    th.append(element("span", title), words);
    top.append(th);
  }
  const body = table.createTBody();
  body.setAttribute("role", "rowgroup");
  for (const key of choices.shared) {
    const result = pair.results[key];
    const state = outcome(result);
    const row = body.insertRow();
    row.setAttribute("role", "row");
    const name = cell("th", "rowheader");
    name.scope = "row";
    const swatch = element("i", undefined, "swatch " + state);
    const label = element("span", shortNames[key]);
    label.title = listings.models[key].name;
    label.append(" ", element("small", listings.models[key].location), " ", element("em", overall[state]));
    name.append(swatch, label);
    row.append(name);
    for (const part of ["original", "changed"]) {
      const [words, tone] = decision[part](result);
      const td = cell("td", "cell", tone);
      td.textContent = words;
      row.append(td);
    }
  }
  byId("feature").replaceChildren(table);
}

function disputeNote(pair) {
  const doubt = [];
  // Quote both texts, so a reader can judge the doubt.
  const says = (field) => {
    const [name, value] = Object.entries(pair.supplier).find(([key]) => field.test(key));
    return '"' + name.replace(/^./, (c) => c.toUpperCase()) + ": " + value + '"';
  };
  if (pair.id === "BAG-001" || pair.id === "BAG-005")
    doubt.push("The supplier says " + says(/laptop/i) + ". The listing promises a laptop sleeve.");
  if (pair.id !== "BAG-005")
    doubt.push("The supplier says " + says(/water|weather/i) + ". The listing says there is no water-resistant coating.");
  return doubt.join(" ") + " A person should settle this one.";
}

function renderEvidence(pair) {
  byId("copyNote").textContent =
    pair.name +
    ". " +
    (pair.copy[0] === pair.copy[1]
      ? "I changed one bullet point and left the description alone."
      : "The first bullet and the description both use the new measurement.");
  byId("fields").replaceChildren(
    ...Object.entries(pair.supplier).map(([key, value]) => {
      const row = element("div");
      row.append(element("dt", key), element("dd", value));
      return row;
    }),
  );
  byId("supplierNotes").textContent = pair.notes;
  byId("originalBullet").textContent = pair.before;
  byId("originalText").textContent = pair.copy[0];
  byId("editBullet").replaceChildren(...marked(pair.after, pair.before));
  byId("editText").replaceChildren(...marked(pair.copy[1], pair.copy[0]));
  byId("recordIds").textContent = "Record " + pair.id + ". Listings " + pair.versions.join(" and ") + ".";
}

const calm = matchMedia("(prefers-reduced-motion: reduce)");
function renderNow(pair, index, interactive) {
  byId("nowImage").src = pictures[pair.id.slice(0, 3)];
  byId("nowName").textContent = pair.name;
  byId("nowChange").textContent = addition(pair)
    ? 'The changed listing adds "' + addition(pair) + '".'
    : pair.before.replace(/\.$/, "") + " became " + pair.after.replace(/^./, (c) => c.toLowerCase());
  // A short tint shows that both the example and this line now hold another pair.
  if (!interactive || calm.matches) return;
  for (const id of ["now", "inspect"])
    byId(id).animate([{ backgroundColor: "#f3dfbd" }, {}], { duration: 900, easing: "ease-out" });
}

function selectCase(id, interactive = true) {
  active = id;
  const index = pairs.findIndex((c) => c.id === id);
  const pair = pairs[index];
  byId("which").value = id;
  byId("counter").textContent = index + 1 + " of " + pairs.length;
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
  renderTrial(pair);
  byId("explanation").textContent = explain(pair);
  const note = byId("caseNote");
  note.hidden = !pair.disputed;
  note.replaceChildren(...(pair.disputed ? [element("b", "This original is disputed. "), disputeNote(pair)] : []));
  renderNow(pair, index, interactive);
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
  pairs = byId("omit").checked ? clear : ordered;
  const current = pairs.find((c) => c.id === active);
  if (!current) active = firstPair();
  if (preferDifference && choices.shared.length < all.length && (!current || !different(current)))
    active = pairs.find(different)?.id || active;
  renderSummary();
  renderMatrix();
  selectCase(active, false);
}

function switchStudy(next, restoring = false) {
  const changed = next !== scope;
  // Store any delayed step in the view being left, so Back returns to the same pair.
  if (changed) saveView();
  scope = next;
  const first = scope === "study";
  byId("study").hidden = !first;
  byId("shared").hidden = first;
  // Chrome can restore the exclude box after leaving the page, without redrawing the pairs.
  if (changed && !first) renderComparison();
  for (const tab of tabs) {
    const selected = tab.getAttribute("aria-controls") === scope;
    tab.setAttribute("aria-selected", selected);
    tab.tabIndex = selected ? 0 : -1;
  }
  byId("status").textContent = first
    ? "Original study. " + choices.study.length + " models on 40 pairs."
    : choices.shared.length + " models on " + pairs.length + " pairs.";
  saveView(false, restoring, changed);
}

// The example above the grid changes height with its text. Keep the grid under the pointer.
function holdGrid(change) {
  const top = () => byId("matrix").getBoundingClientRect().top;
  const before = top();
  change();
  window.scrollBy({ top: top() - before, behavior: "instant" });
}
byId("matrix").addEventListener("click", (event) => {
  const button = event.target.closest("button[data-item]");
  if (!button) return;
  holdGrid(() => selectCase(button.dataset.item));
});
byId("matrix").addEventListener("keydown", (event) => {
  if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
  event.preventDefault();
  holdGrid(() => {
    if (event.key === "Home" || event.key === "End")
      selectCase(pairs[event.key === "Home" ? 0 : pairs.length - 1].id);
    else move(event.key === "ArrowRight" ? 1 : -1);
  });
  byId("matrix").querySelector(".controls .picked").focus({ preventScroll: true });
});
byId("which").onchange = (event) => selectCase(event.target.value);
byId("prev").onclick = () => move(-1);
byId("next").onclick = () => move(1);
byId("jump").onclick = () => holdGrid(() => move(1, pairs.filter(different)));
byId("toExample").onclick = () => {
  byId("inspect").scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" });
  byId("which").focus({ preventScroll: true });
};
byId("omit").onchange = () => {
  renderComparison();
  saveView();
  byId("status").textContent = byId("headline").textContent + " " + byId("sub").textContent;
};
for (const tab of tabs) {
  tab.onclick = () => switchStudy(tab.getAttribute("aria-controls"));
  tab.onkeydown = (event) => {
    if (event.repeat || event.altKey || event.metaKey || event.ctrlKey) return;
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
      ? "Only these three models ran all 40 pairs."
      : "All seven models checked the same 20 pairs.";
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
    renderComparison(preferDifference);
  } else {
    renderStudy();
  }
  saveView();
  byId("status").textContent = "Comparing " + names(keys) + ". " + (scope === "shared" ? byId("headline").textContent : "");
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
function saveView(stepping = false, restoring = false, newEntry = false) {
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
  if (url.href !== location.href) history[newEntry ? "pushState" : "replaceState"](null, "", url);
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
  renderStudy();
  renderComparison();
  switchStudy(scope, true);
}
// The longer text used to be a section of its own. Its old address opens it here.
function openEvidence() {
  if (location.hash !== "#evidence" || scope !== "shared") return;
  byId("evidence").open = true;
  byId("evidence").scrollIntoView();
}
window.addEventListener("hashchange", openEvidence);
window.addEventListener("popstate", () => {
  if (savedSearch === location.search) return;
  initialize();
  // Keep keyboard focus on the selected tab when Back or Forward changes it.
  if (tabs.includes(document.activeElement))
    tabs.find((tab) => tab.tabIndex === 0).focus({ preventScroll: true });
});
initialize();
openEvidence();
