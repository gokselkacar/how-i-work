#!/usr/bin/env python3
"""recall check: is the decision index still in step with the decision log and memory? Read-only.

  check.py [--profile NAME] [--brief] [--all]

Flags, for the current project's profile (it needs an `index`; `decision_log` and memory are optional):
  1. decision-log rows with no index line of their own (a new decision that search can only find as a raw row);
  2. memory files with no `mem:<name>` line in the index;
  3. decisions a newer entry says it replaces (`related: replaces X`, or a log row that says SUPERSEDES X)
     while no index line of X names the newer one in its status;
  4. temporary lines whose end date has passed (search already treats them as EXPIRED; the label is stale);
  5. index lines with no usable reference (`owner (typed)`, `owner panel`): they cannot be cited, deduplicated
     against their log row or found with --ref.
--brief prints one line (for a start-of-session rules check); --all lists every item instead of the newest 12.
Exit status 1 when anything is flagged, 0 when clean.
"""
import os, re, sys, time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import recall  # noqa: E402

H = os.path.expanduser("~")
REF = re.compile(r"\b[A-Z]{1,4}-\d+[a-z]?\b")


def num(ref):
    m = re.search(r"\d+", ref)
    return int(m.group()) if m else 0


def main(argv):
    if "-h" in argv or "--help" in argv:
        sys.exit(__doc__)
    brief, every = "--brief" in argv, "--all" in argv
    prof = recall.load_profile(argv[argv.index("--profile") + 1] if "--profile" in argv else None)
    idx = prof.get("index")
    if not idx or not os.path.isfile(idx):
        print(f"recall check: profile {prof['name']} has no decision index; nothing to compare")
        return 0
    today = time.strftime("%Y-%m-%d", time.gmtime())
    lines = [(i, l) for i, l in enumerate(Path(idx).read_text(encoding="utf-8", errors="replace").splitlines(), 1)
             if recall.INDEX_LINE.match(l)]
    by_ref, noref, expired = {}, [], []
    for i, l in lines:
        pref = recall.INDEX_LINE.match(l).group(2).strip()
        own = REF.findall(pref)
        for r in own:
            by_ref.setdefault(r, []).append((i, l))
        if not own and not pref.startswith("mem:") and not re.search(r"\.md\b|\b[A-Z]{1,8}-[A-Z0-9][A-Z0-9-]*\b", pref):
            noref.append((i, l))
        m = re.search(r"· status: temporary until (20\d\d-\d\d-\d\d)", l)
        if m and m.group(1) < today:
            expired.append((i, l))

    def unlabelled(old, new):
        """True when no index line of `old` names `new` (a ref or a date) in its status: nothing records the change."""
        ls = by_ref.get(old, [])
        status = " ".join(re.search(r"· status: ([^·]*)", l).group(1) for _, l in ls if "· status: " in l)
        return bool(ls) and not any(n in status for n in new)

    stale = []  # (line, text): X is named as replaced but still reads standing
    for i, l in lines:
        m = re.search(r"· related:[^·]*?replaces ([^,;·]+)", l)
        hit = recall.INDEX_LINE.match(l)
        new = REF.findall(hit.group(2)) or [hit.group(1)]
        for old in REF.findall(m.group(1)) if m else []:
            if old not in new and unlabelled(old, new):
                stale.append((by_ref[old][0][0], f"no {old} line names {new[0]} in its status, but line {i} says it replaces {old}"))
    missing, log = [], (prof.get("decision_log") or "").split(" (")[0].strip()
    log = recall.ex(log, prof.get("_base")) if log else ""
    if log and os.path.isfile(log):
        row = re.compile(prof["decision_row"])
        seen = set()
        for i, l in enumerate(Path(log).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            m = recall.ROW_ID.match(l) if row.match(l) else None
            if not m or m.group(1) in seen:
                continue
            seen.add(m.group(1))
            if m.group(1) not in by_ref:
                missing.append((i, m.group(1), l))
            for s in re.finditer(r"\bSUPERSEDES?\b\W{0,4}((?:(?!\|).){0,160})", l):
                for old in REF.findall(s.group(1)):
                    d = recall.DATE.search(l)
                    if old != m.group(1) and unlabelled(old, [m.group(1)] + ([d.group(1)] if d else [])):
                        stale.append((by_ref[old][0][0], f"no {old} line names {m.group(1)} in its status, but {m.group(1)} (log line {i}) says it supersedes {old}"))
    missing.sort(key=lambda x: -num(x[1]))
    nomem = []
    text = "\n".join(l for _, l in lines)
    for mem_dir in [r["path"] for r in prof["_roots"] if r.get("source") == "memory" and os.path.isdir(r["path"])]:
        for f in sorted(os.listdir(mem_dir)):
            if f.endswith(".md") and f != "MEMORY.md" and f"mem:{f[:-3]}" not in text:
                nomem.append(f[:-3])
    stale = sorted(set(stale))
    total = len(missing) + len(nomem) + len(stale) + len(expired) + len(noref)
    newest = max((num(r) for r in by_ref), default=0)
    recent = [m for m in missing if num(m[1]) > newest - 100]
    if brief:
        print(f"recall check ({prof['name']}): {len(lines)} index lines; log rows without an index line {len(missing)} "
              f"({len(recent)} among the newest 100); memory files without a line {len(nomem)}; replaced-but-standing "
              f"{len(stale)}; expired temporary {len(expired)}; lines without a reference {len(noref)}"
              + ("" if total else " -> clean"))
        return 1 if total else 0
    cap = None if every else 12
    short = idx.replace(H, "~")
    print(f"recall check, profile {prof['name']}: {len(lines)} index lines in {short}")

    def section(title, items, fmt):
        print(f"\n{title}: {len(items)}")
        for it in items[:cap]:
            print("  " + fmt(it))
        if cap and len(items) > cap:
            print(f"  ... {len(items) - cap} more (--all)")

    section("1. Decision-log rows with no index line of their own (newest first)", missing,
            lambda x: f"{x[1]}  {log.replace(H, '~')}:{x[0]}  " + re.sub(r"\s+", " ", x[2])[:150])
    section("2. Memory files with no mem: line in the index", nomem, lambda x: f"mem:{x}")
    section("3. Named as replaced, but no line of the old decision is labelled with the new one (check and label)", stale,
            lambda x: f"{short}:{x[0]}  {x[1]}")
    section("4. Temporary lines past their end date (relabel done / superseded, or extend)", expired,
            lambda x: f"{short}:{x[0]}  {x[1][:150]}")
    section("5. Index lines with no usable reference (give them their log-row or memory ref)", noref,
            lambda x: f"{short}:{x[0]}  {x[1][:150]}")
    print(f"\n{'Nothing flagged.' if not total else str(total) + ' items flagged.'} Search still works meanwhile: raw "
          "log rows and memory are searched directly, and expired lines are already shown as history.")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
