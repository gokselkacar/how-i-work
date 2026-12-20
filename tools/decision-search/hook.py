#!/usr/bin/env python3
"""Prior-decisions hooks for Claude Code and Codex: block rule edits until the session has run a search.

Wire the three modes in ~/.claude/settings.json and, with the same three events, in ~/.codex/hooks.json (Codex CLI
0.162 sent the same JSON and accepted the same answers when I tested it). The project profile comes from the
session's folder (see recall.py).
  session-start  SessionStart: tells the session where this project's decisions live and how to cite them,
                 and refreshes the project's search index in the background.
  prompt         UserPromptSubmit: attaches the one current owner decision a message is clearly about (see prompt()).
  pretool        PreToolUse (Edit|Write|MultiEdit|NotebookEdit|Bash, and Codex's apply_patch): denies edits to rule files (memory,
                 references, profiles, CLAUDE.md, AGENTS.md, plus the profile's own) unless THIS session ran
                 `recall` or `decisions` for this project in the last 30 minutes. The hook notes each search it
                 sees a session start (sessions.log), so one session's search does not open the gate for another.
Any internal error exits 0 with no output (fail open), so a broken hook never blocks all work.
"""
import json, os, re, subprocess, sys
from contextlib import closing

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import recall  # noqa: E402

H = os.path.expanduser("~")
def emit(event, context):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}))


def session_start(prof):
    idx = prof.get("index")
    where = []
    if idx:
        where.append(f"the decision index {idx.replace(H, '~')}" + ("" if os.path.exists(idx) else " (not built yet)"))
    if prof.get("decision_log"):
        where.append(f"the decision log {prof['decision_log']}")
    kinds = {s.get("source") for s in prof["_roots"] + prof["_files"]}
    where.append("memory, references, trackers and earlier agents' reports" if kinds & {"tracker", "evidence"}
                 else "memory, references and this repository's AGENTS.md / CLAUDE.md / DECISIONS.md / docs")
    emit("SessionStart",
         f"PRIOR DECISIONS (profile `{prof['name']}`). Before you write a "
         "rule, plan or brief, or give the owner a recommendation, run `decisions <topic words>` (owner decisions) "
         "or `recall <topic words>` (also earlier agents' work). They search " + "; ".join(where) + ". "
         "`recall --chats --owner <words>` searches what the owner typed or answered in the question panel in every "
         "Claude and Codex session (drop --owner for the agents' replies too). Read only the path:line a result points "
         "to (about 40 lines), never whole trackers, the index or chat logs. "
         "Cite what you find: \"On <date> you decided <ref>: <decision>, so I recommend ...\", say how it relates to "
         "the current work, and flag conflicts (the newest owner decision wins). If nothing is found, say so. "
         "Record a new owner decision the same turn where this project keeps decisions"
         + (f" and in {idx.replace(H, '~')}" if idx else "") +
         ". Edits to rule files are blocked until a search for this project has run in the last 30 minutes.")
    try:
        subprocess.Popen([sys.executable, "-I", os.path.join(recall.HERE, "recall.py"), "--refresh"], cwd=os.getcwd(),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, preexec_fn=os.setsid)  # own session: it outlives the hook
    except Exception:
        pass


AUTOMATED = ("<system-reminder>", "[SYSTEM NOTIFICATION", "<task-notification", "<side-sessions-event", "<ci-monitor-event",
             "<cross-session-message", "Another Claude session sent a message", "<agent-message", "[Cross-session")
MIN_INFO = 7.0    # the matched words must carry at least this much rarity weight (two ordinary words are not enough)
MIN_SHARE = 0.7   # ... and at least this share of the message's (or sentence's) weighted words, close together
WINDOW = 220      # "close together" = inside this many characters of one entry


def passage(low, rxs, weights):
    """Rarity weight of the message's words that sit close together in one entry, and which words."""
    pos = sorted((m.start(), t) for t, rx in rxs for m in rx.finditer(low))
    best, words, j = 0.0, frozenset(), 0
    for i in range(len(pos)):
        while pos[i][0] - pos[j][0] > WINDOW:
            j += 1
        s = frozenset(t for _, t in pos[j:i + 1])
        w = sum(weights[t] for t in s)
        if w > best:
            best, words = w, s
    return best, words


def best_decisions(c, terms):
    """Current owner decisions whose text holds most of these words close together: [(share, info, row)]."""
    weights = recall.term_weights(c, "docs", terms)
    total = sum(weights.values()) or 1.0
    rows = recall.ranked(c, terms, ["owner = 1", "source in ('index','decision','memory','reference','repo')"], [],
                         pool=200)
    rows = [r for r in recall.dedupe(rows) if recall.state(r[5]) == "CURRENT" and not r[5].startswith(("#", "---"))]
    rxs = [(t, recall._term_rx(t)) for t in terms]
    pairs = [re.compile(recall._term_rx(a).pattern + r"[a-z0-9]*[^a-z0-9]+" + re.escape(recall._stem(b)))
             for a, b in zip(terms, terms[1:])]
    out = []
    for r in rows[:40]:
        low = r[5].lower()
        info, words = passage(low, rxs, weights)
        share = info / total * (1.15 if any(p.search(low) for p in pairs) else 1.0)  # "release approval" as a phrase
        if len(words) >= 2 and info >= MIN_INFO and share >= MIN_SHARE:
            out.append((round(share, 3), info, r))
    out.sort(key=lambda x: (-x[0], -x[1]))
    return out


def prompt(prof, data):
    """Attach the one current owner decision the message is about (two when a second, different one matches as
    well), about 70 tokens each. Nothing for chit-chat, automated events, other sessions' messages, generic
    wording (many decisions match equally) or weak matches: a wrong hint costs tokens on every message."""
    if not os.path.exists(prof["db"]):
        return
    text = data.get("prompt") or ""
    if text.lstrip().startswith(AUTOMATED):
        return  # automated events and other sessions, not the owner
    units = [text] if len(text) < 400 else [u for u in re.split(r"(?<=[.?!])\s+|\n+", text) if len(u) > 25][:8]
    found = []
    with closing(recall.connect(prof, readonly=True)) as c:
        for u in units:
            terms = [t for t in recall.query_terms(u.split())
                     if (len(t) > 3 or re.match(r"[A-Za-z]+-\d|\d", t)) and t.lower() not in recall.SOFT][:16]
            if len(terms) < 2:
                continue
            got = best_decisions(c, terms)
            if not got or len({g[2][10] or g[2][1] for g in got if g[0] >= got[0][0] * 0.9}) > 3:
                continue  # nothing close, or many different decisions match equally: the words are too generic
            found += got[:2]
    found.sort(key=lambda x: (-x[0], -x[1]))
    picked, seen = [], set()
    for share, info, r in found:
        key = r[10] or r[1] + str(r[2])
        if key in seen or (picked and share < found[0][0] * 0.97):
            continue  # a second line only when it matches as well as the first
        seen.add(key)
        state, tag = recall.state_tag(r[5])
        name = r[10] or ("mem:" + os.path.basename(r[1])[:-3] if r[0] == "memory" else os.path.basename(r[1]))
        body = recall.snippet(recall.INDEX_LINE.sub("", r[5]), recall.query_terms(text.split()), 240)
        picked.append(f"- {r[3] or 'date ?'} · {name}{' [' + tag + ']' if tag else ''} · {body}")
        if len(picked) == 2:
            break
    if picked:
        emit("UserPromptSubmit",
             "Possibly related owner decision (auto-matched on words; check it applies, run `decisions <topic>` for "
             "the source line and more; cite date and ref when it applies):\n" + "\n".join(picked))


def protected(prof, path):
    p = os.path.realpath(os.path.expanduser(path))
    return any(p.startswith(d) for d in prof["_protected_dirs"]) or os.path.basename(p) in prof["_protected_names"]


def bash_targets_protected(prof, cmd):
    c = cmd.replace("~", H).replace("$HOME", H)
    dirs = [d for d in prof["_protected_dirs"]]
    mentions = [d for d in dirs if d in c or d.rstrip("/") in c] + \
               [n for n in prof["_protected_names"] if re.search(r"(^|[/\s'\"])" + re.escape(n) + r"\b", c)]
    if not mentions:
        return False
    return bool(re.search(r"(sed\s+-i|perl\s+-[a-z]*i|\btee\b|\bcp\b|\bmv\b|\brm\b|\bln\b|\bpython3?\b|"
                          r"(?<![0-9&>])>>?\s*['\"]?[~/$])", c))


SEARCH_CMD = re.compile(r"(?:^|[;&|(\n])\s*(?:[A-Za-z_]+=\S+\s+)*(?:\S*/)?"
                        r"(?:decisions|recall|recall\.py)\s+([^;&|\n]+)")


def note_search(prof, data, cmd):
    """Remember that this session is running a search for this project (the gate below asks for it)."""
    sid = data.get("session_id")
    if not sid or not any(not re.search(r"--(where|refresh|help)\b|^-h\b", m.group(1).strip())
                          for m in SEARCH_CMD.finditer(cmd)):
        return
    import time
    path = recall.CACHE + "/sessions.log"
    os.makedirs(recall.CACHE, mode=0o700, exist_ok=True)
    with open(path, "a") as f:
        f.write(f"{int(time.time())}\t{prof['name']}\t{sid}\n")
    recall._private(path, 0o600)


def session_searched(prof, sid, seconds=1800):
    import time
    try:
        with open(recall.CACHE + "/sessions.log", "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 65536))
            tail = f.read().decode("utf-8", "replace")
        for line in reversed(tail.strip().splitlines()):
            ts, name, s = line.split("\t")[:3]
            if time.time() - int(ts) > seconds:
                break
            if name == prof["name"] and s == sid:
                return True
    except Exception:
        pass
    return False


def pretool(prof, data):
    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    if tool == "Bash":
        note_search(prof, data, ti.get("command", ""))
        hit = bash_targets_protected(prof, ti.get("command", ""))
    elif tool == "apply_patch":  # Codex's edit tool: the patch text names each file it adds, updates, deletes or moves
        base = data.get("cwd") or os.getcwd()
        paths = re.findall(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+?)\s*$",
                           str(ti.get("command") or ti.get("patch") or ti.get("input") or ""), re.M)
        hit = any(protected(prof, p if os.path.isabs(os.path.expanduser(p)) else os.path.join(base, p)) for p in paths)
    else:
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        hit = bool(path) and protected(prof, path)
    sid = data.get("session_id")
    if not hit or (session_searched(prof, sid) if sid else recall.fresh_receipt(prof)):
        return
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": (
            f"Prior decisions: this edits a rule file (memory, references, CLAUDE.md, AGENTS.md or a "
            f"`{prof['name']}` rule file). First run `decisions <topic words>` (for example `decisions release approval`), "
            "read what it returns, check the edit agrees with the owner's earlier decisions and cite them to the "
            "owner. Then retry (a search by this session unlocks its rule edits for this project for 30 minutes).")}}))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    try:
        cwd = data.get("cwd") or os.getcwd()
        if os.path.isdir(cwd):
            os.chdir(cwd)
        prof = recall.load_profile(cwd=cwd)
        {"session-start": lambda: session_start(prof), "prompt": lambda: prompt(prof, data),
         "pretool": lambda: pretool(prof, data)}.get(mode, lambda: None)()
    except Exception:
        pass


if __name__ == "__main__":
    main()
