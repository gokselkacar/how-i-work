"""Check what the public search and prompt hook actually return on fictional records.

Run as a separate process with Python 3.9+. Pass --html to print a standalone report.
All profiles, databases and search receipts are temporary. No chat sources or model.
"""
import argparse
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Each tuple is (date, decision ID, advice, status). IDs are only unique within a project.
SHOP = [
    ("2026-01-08", "D-2", "Poster orders ship on Fridays only.", "superseded by D-20"),
    ("2026-01-13", "D-3", "The print lead approves colour proofs before production.", "current"),
    ("2026-01-21", "D-4", "Use recycled paper for the catalogue.", "current"),
    ("2026-01-28", "D-5", "Send the spring proof to the printer once.", "done"),
    ("2026-02-03", "D-6", "Collect sample books at the front desk.", "current"),
    ("2026-02-10", "D-7", "Store the copper plates in drawer seven.", "current"),
    ("2026-03-01", "D-20", "Poster orders ship on weekdays.", "current"),
]
BINDERY = [
    ("2026-03-03", "D-4", "Use linen paper for the catalogue.", "current"),
    ("2026-03-11", "D-6", "Collect sample books at the loading door.", "current"),
]
# Score the first current result by exact ID AND answer. A matching ID alone
# could accept advice from the wrong project. History must never count as a hit.
CASES = [
    ("shop", "When do poster orders ship?", "D-20", "Poster orders ship on weekdays."),
    ("shop", "Who approves colour proofs?", "D-3", "The print lead approves colour proofs before production."),
    ("shop", "Which paper goes in the catalogue?", "D-4", "Use recycled paper for the catalogue."),
    ("bindery", "Which paper goes in the catalogue?", "D-4", "Use linen paper for the catalogue."),
    ("shop", "Where do I collect sample books?", "D-6", "Collect sample books at the front desk."),
    ("bindery", "Where do I collect sample books?", "D-6", "Collect sample books at the loading door."),
    ("shop", "Where do we store copper plates?", "D-7", "Store the copper plates in drawer seven."),
]
PROMPT = "The print lead approves colour proofs before production."
QUIET = [("Small talk", "Thank you, that looks good."),
         ("Automated event", "<task-notification>" + PROMPT + "</task-notification>")]


def make_data(folder):
    for name, rows in (("shop", SHOP), ("bindery", BINDERY)):
        index = folder / (name + ".md")
        index.write_text("\n".join(f"- {day} · {ref} · {body} · status: {state}"
                                   for day, ref, body, state in rows) + "\n", encoding="utf-8")
        profile = dict(name=name, index=str(index), include_global=False, include_repo=False)
        (folder / (name + ".json")).write_text(json.dumps(profile), encoding="utf-8")


def search(recall, project, question):
    """Read the same current and history sections a user sees on the command line."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        recall.main(["--profile", project, "--decisions", "--full", *question.split()])
    current, history = [], []
    section = current
    lines = iter(buf.getvalue().splitlines())
    for line in lines:
        if line.startswith("== Older or one-off entries"):
            section = history
        elif line.startswith("-- "):
            if not line.startswith(f"-- {len(current) + len(history)} results, profile {project} "):
                raise ValueError("Unexpected search result count or profile")
            return current, history
        else:
            date, source, ref, _ = line.split(" · ", 3)
            entry = next(lines).strip().split(" · ")
            if not source.endswith("index") or entry[:2] != ["- " + date, ref]:
                raise ValueError("Unexpected search result format")
            section.append((ref, entry[2]))
    raise ValueError("Missing search result footer")


def hint(hook, profile, message):
    buf = io.StringIO()
    with redirect_stdout(buf):
        hook.prompt(profile, {"prompt": message})
    text = buf.getvalue()
    return json.loads(text)["hookSpecificOutput"]["additionalContext"] if text.strip() else ""


def evaluate(folder):
    # Import after selecting the scratch profile directory and disabling embeddings.
    os.environ.update(AGENT_RECALL_CACHE=str(folder / "cache"), AGENT_RECALL_PROFILES=str(folder),
                      AGENT_RECALL_EMBED_MODEL="off")
    sys.path.insert(0, str(HERE))
    import recall
    import hook
    make_data(folder)
    results = []
    for project, query, ref, answer in CASES:
        current, history = search(recall, project, query)
        forbidden = {"D-2", "D-5"} if project == "shop" else set()
        stale = [row for row in current if row[0] in forbidden]
        ok = current[:1] == [(ref, answer)] and not stale
        actual = describe(current[0]) if current else "No current result"
        if stale:
            actual += ". Also shown as current · " + ", ".join(row[0] for row in stale)
        results.append((project, query, f"{ref} · {answer}", actual, ok))

    profile = recall.load_profile("shop", cwd=str(folder))
    if " · D-3 · " not in hint(hook, profile, PROMPT):
        raise ValueError("The prompt hook did not return D-3 on a direct match. Silence cannot be scored.")
    for label, message in QUIET:
        actual = hint(hook, profile, message)
        results.append((label, message, "No hint", actual or "No hint", not actual))

    # Change just the old record's status. Keep the index path, cache and query fixed.
    query = CASES[0][1]
    marked = search(recall, "shop", query)
    index = folder / "shop.md"
    original = index.read_text(encoding="utf-8")
    index.write_text(original.replace(" · status: superseded by D-20", ""), encoding="utf-8")
    missing = search(recall, "shop", query)
    index.write_text(original, encoding="utf-8")
    restored = search(recall, "shop", query)
    older = ("D-2", "Poster orders ship on Fridays only.")
    newer = CASES[0][2:]
    if marked != restored or restored != ([newer], [older]) or missing != ([newer, older], []):
        raise ValueError(f"Unexpected comparison. Missing status {missing!r}. Restored {restored!r}.")
    return results, missing, restored


def describe(row):
    return " · ".join(row)


def render_comparison(name, sections):
    """Display each result in its actual section, including superseded entries."""
    parts = [f'<div class="{name}"><div class="sources">']
    for label, rows in zip(("Current", "History"), sections):
        for ref, text in rows:
            style = " old" if label == "History" else (" warn" if ref == "D-2" else "")
            parts.append(f'<div class="entry"><span class="ref">{escape(ref)}</span>'
                         f'<span class="source">{escape(text)}</span>'
                         f'<span class="state{style}">{label}</span></div>')
    explanation = ("<b>Two current rules.</b> The old Friday rule still appears alongside the new one."
                   if name == "missing" else
                   "<b>One current rule.</b> The Friday rule moved to history. The first result stayed the same.")
    return "\n".join(parts + [f'</div><p class="explain">{explanation}</p></div>'])


def report(results, missing, marked):
    """Refresh just the measured content of the standalone, readable HTML snapshot."""
    template = (HERE / "decision-check.html").read_text(encoding="utf-8")
    parts = [render_comparison("missing", missing), render_comparison("fixed", marked), "</section>",
             "<h2>What the corrected index returned</h2>"]
    hits = sum(r[-1] for r in results[:len(CASES)])
    silent = sum(r[-1] for r in results[len(CASES):])
    parts.append(f'<div class="totals"><span><strong>{hits}/{len(CASES)}</strong> search checks passed</span>'
                 f'<span><strong>{silent}/{len(QUIET)}</strong> prompts stayed quiet</span></div>')
    for i, (project, query, expected, actual, ok) in enumerate(results, 1):
        label = "Print shop" if project == "shop" else project.capitalize()
        title = "Automatic notification" if project == "Automated event" else query
        result = ("First match" if i <= len(CASES) else "No hint") if ok else "Failed"
        status = "label" if ok else "label failed"
        parts.append(f'<details><summary><span class="number">{i:02d}</span>'
                     f'<span><small>{escape(label)}</small>{escape(title)}</span>'
                     f'<span class="{status}">{result}</span></summary>')
        if query != title:
            parts.append(f'<p><strong>Input</strong> · {escape(query)}</p>')
        parts.append(f'<p><strong>Expected</strong> · {escape(expected)}</p>'
                     f'<p><strong>Returned</strong> · {escape(actual)}</p></details>')
    before, start, rest = template.partition("<!-- results start -->")
    _, end, after = rest.partition("<!-- results end -->")
    if not start or not end:
        raise ValueError("Missing report boundaries")
    return before + start + "\n" + "\n".join(parts) + "\n" + end + after



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", action="store_true", help="write an offline HTML report to stdout")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="decision-check-") as tmp:
        results, missing, marked = evaluate(Path(tmp).resolve())
    if args.html:
        sys.stdout.write(report(results, missing, marked))
    else:
        for project, query, expected, actual, ok in results:
            print(f"{'PASS' if ok else 'FAIL'} | {project} | {query}\n  Expected {expected}\n  Returned {actual}")
        print(f"{sum(r[-1] for r in results)}/{len(results)} checks passed.")
        for label, (current, history) in (("Missing status", missing), ("Marked as replaced", marked)):
            print(f"{label} | current {[r[0] for r in current]} | history {[r[0] for r in history]}")
    return 0 if all(r[-1] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
