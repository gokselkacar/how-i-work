#!/usr/bin/env python3
"""recall: ranked search over earlier decisions and earlier agents' work, for any project.

Agents must find earlier decisions and earlier work without reading trackers and memory end to end, and
cite them ("on <date> you decided <ref>: ..., so ...").

Usage:
  recall WORDS...                 ranked search over every source of the current project (stemmed: limit ~ limits)
  recall --decisions WORDS...     owner decisions only (decision index, decision rows, memory, owner-marked lines)
  recall --ref D-12               everything that mentions one reference (D-12, ADR-7, #123, mem:name)
  options: --profile NAME   --source index|decision|tracker|memory|reference|evidence|rules|repo
           --since YYYY-MM-DD  --until YYYY-MM-DD  --limit N (default 8)  --full
  recall --chats WORDS...         the chat log: what the owner and agents said in every Claude / Codex session
                                  (add --owner for the owner's own words only, --all-projects to drop the project filter)
  --history                       every entry on the topic, newest first, labelled CURRENT / REPLACED / DONE / EXPIRED
  --current                       current decisions only (default shows replaced ones in a short history block)
  recall --where                  show which profile applies here and what it searches
  recall --refresh                update the index only, with a full walk of every source folder (no search, no receipt)

Ranking: an entry scores by how much of the question it covers, each word weighted by how rare it is in the
index, minus a small penalty for very long entries; ties go to the decision index, then decision rows, then
memory. A raw decision row gives way to its own index line, and takes that line's status. Entries are labelled
from their status text: REPLACED / DONE / EXPIRED go to a history block, NARROWED / UNTIL / UNCLEAR are tagged.

Profiles (which sources a project searches) live in the `profiles` folder beside this file (or in
$AGENT_RECALL_PROFILES) and are picked by the current folder (`match`). A relative path in a profile is read
from the folder that holds the profile. A repository can instead carry `.agent-recall.json` at its root. Every
profile also searches the global layer (profiles/global.json: memory, references, global CLAUDE.md / AGENTS.md)
and, inside a git repository, that repository's AGENTS.md, CLAUDE.md, DECISIONS.md, README.md and decision docs.
Index: ~/.cache/agent-recall/<profile>.db (SQLite FTS5, private to this user; $AGENT_RECALL_CACHE moves it),
refreshed for changed files on every run. Read-only on sources. Each search writes a receipt
(receipts.log in the cache folder) that unlocks rule-file edits.
"""
import glob, hashlib, json, math, os, re, sqlite3, sys, time
from contextlib import closing

H = os.path.expanduser("~")
HERE = os.path.dirname(os.path.realpath(__file__))
PROFILE_DIR = os.path.realpath(os.environ.get("AGENT_RECALL_PROFILES") or os.path.join(HERE, "profiles"))
CACHE = os.path.realpath(os.path.expanduser(os.environ.get("AGENT_RECALL_CACHE") or f"{H}/.cache/agent-recall"))
RECEIPTS = f"{CACHE}/receipts.log"
LOCAL_FILE = ".agent-recall.json"
PRUNE = {"node_modules", ".git", ".venv", "venv", "__pycache__", "dist", "build", ".next", "Pods", "worktrees", ".expo"}
DOC_NAMES = r"(result|report|summary|readme|runbook|decisions?|handoff|verdict|triage|adr|architecture)[^/]*\.md$"
DATE = re.compile(r"\b(20\d\d-[01]\d-[0-3]\d)")
ENTRY = re.compile(r"^(> )?(- 20\d\d-|\| [A-Z]{1,4}-\d|- \*\*|\d+\. \*\*|- \[)")
BOOST = ("(case source when 'index' then -6 when 'decision' then -3 when 'repo' then -3 when 'memory' then -2 "
         "when 'reference' then -2 else 0 end)")
# How much a source counts as "the decision itself" (added to an entry's coverage, which runs 0..1). In `decisions`
# the distilled index and the decision rows lead; owner-marked lines in logs and reports only fill in behind them.
PRIOR = {"decisions": {"index": .30, "decision": .22, "repo": .25, "memory": .20, "reference": .15, "rules": .10},
         "recall": {"index": .12, "decision": .08, "repo": .12, "memory": .08, "reference": .06, "rules": .04}}
# Meaning search (optional): a small embedding model running on this machine ranks decision lines by meaning, so a
# question in other words than the decision ("money" for "spending cap") still finds it. Nothing leaves the machine.
# It needs the Ollama app running with the model pulled; without either, search silently uses words only.
EMBED_URL = os.environ.get("AGENT_RECALL_EMBED_URL", "http://127.0.0.1:11434/api/embed")
EMBED_MODEL = os.environ.get("AGENT_RECALL_EMBED_MODEL", "qwen3-embedding:0.6b")  # "off" disables meaning search
EMBED_CTX = 2048     # tokens of context the model is loaded with (its default of 32k takes 4.8 GB of memory)
EMBED_PREFIX = {"nomic-embed-text": ("search_document: ", "search_query: "),
                "qwen3-embedding": ("", "Instruct: Given a question, retrieve the earlier decision or rule that answers it\nQuery: ")}
EMBED_CHARS = 1500   # of each entry
EMBED_PER_SEARCH = 300  # new entries embedded during an ordinary search (the rest wait for the next one or --refresh)
VEC_TOP = 40         # entries the meaning ranking contributes to a search
VEC_WEIGHT = float(os.environ.get("AGENT_RECALL_VEC_WEIGHT", "0.6"))
VEC_RAW = float(os.environ.get("AGENT_RECALL_VEC_RAW", "0.3"))  # share of that weight for raw decision-log rows: a
#                      log row records one event ("approved this deploy"); the index line and memory state the rule
VERSION = "3"      # index layout; a different stored value rebuilds the index once
WALK_EVERY = 600   # a source folder that is slow to walk is re-walked at most this often (seconds) ...
SLOW_WALK = 0.3    # ... "slow" = longer than this (seconds); its known files are still re-checked on every search
DEFAULTS = {
    "refs": r"\b([A-Z]{1,4}-\d+[a-z]?|#\d{2,5}|mem:[a-z0-9][a-z0-9-]+)",
    "owner": r"\bowner (typed|panel|decided|chose|rule|said|answer)|verbatim|OWNER\b",
    "decision_row": r"^\| [A-Z]{1,4}-\d",
}
GLOBAL_PROTECTED_NAMES = ["CLAUDE.md", "AGENTS.md"]
# Decision lifecycle: old decisions are kept for history and labelled, never deleted.
REPLACED = re.compile(r"· status: (superseded|replaced|retired|withdrawn|reversed)\b|^\s*-?\s*\[SUPERSEDED"
                      r"|^\| [A-Z]{1,4}-\d+[a-z]? \| \W{0,3}SUPERSEDED\b|^\s*-?\s*~~", re.I)
ONE_OFF = re.compile(r"· status: (done|fixed|used|expired|ended)\b(?! \(lasting effect kept\))|^\s*-?\s*\[DONE\b", re.I)
NARROWED = re.compile(r"· status: narrowed by ([^·]{1,70})|^\s*-?\s*\[NARROWED by ([^\]:]{1,70})", re.I)
TEMPORARY = re.compile(r"· status: (?:temporary|standing) until ([^·]{1,70})|^\s*-?\s*\[UNTIL ([^\]]{1,70})\]", re.I)
UNCLEAR = re.compile(r"· status: unclear\b", re.I)
KEPT = re.compile(r"· status: done \(lasting effect kept\)", re.I)
INDEX_LINE = re.compile(r"^- (20\d\d-[01]\d-[0-3]\d) · (.+?) · ")
ROW_ID = re.compile(r"^\| ([A-Z]{1,4}-\d+[a-z]?) \|")
GROUP_REF = re.compile(r"[A-Z]{1,4}-\d+[a-z]?$")
DECISION_DOC = re.compile(r"(^|/)(DECISIONS?[^/]*\.md|(adr|adrs|decisions)/[^/]+\.md)$", re.I)


STOP = set("""a an and are as at be been being but by can could did do does doing for from had has have how i if in into is
it its just let lets like me my no not of on or our should so some such than that the their them then there these they
this those to too us was we were what when where which while who whom why will with would you your yeah okay ok also
really thing things going think maybe still sure right please thanks need needs want wants know make about any all
again before after more most other same each very yes now new old one get got way thank thanks looks look good great
nice fine cool perfect done""".split())


# Everyday words of a question or a working chat ("is X turned on", "can we use Y"): they sit in many entries and
# name no topic, so they count half in ranking and never trigger a hint.
SOFT = set("""add added adding allow allowed apply ask asked back break broke build call change changed check checked
continue early fail failed find first fix fixed give go goes ahead happen happens here keep last later list long much
many must next open put read ready rule rules run running say says see send set show shown started step stop
tell test today together tomorrow try turn turned update use used using wait work working write yesterday status
happened something anything everything through morning tonight week soon quick quickly instead already treated
handle handles decide decides allowed kind""".split())


def query_terms(words):
    """Search words minus filler; keeps refs (D-12, ADR-7), numbers and real words."""
    out = []
    for w in words:
        for t in re.findall(r"[A-Za-z]+-\d+[a-z]?|\d+|[A-Za-z][A-Za-z0-9-]*", w):
            t = t.strip("-")
            if t and t.lower() not in STOP and (len(t) > 1 or t.isdigit()):
                out.append(t)
    return list(dict.fromkeys(out))[:24]


def _stem(t):
    """Light stem: plural and verb endings off, so limit ~ limits ~ limited and deploy ~ deployed ~ deploying."""
    t = t.lower()
    if re.match(r"[a-z]+-\d|\d", t) or len(t) <= 4:
        return t
    for suf in ("ations", "ation", "ings", "ing", "ies", "ied", "ed", "es", "s", "ly", "y", "e"):
        if t.endswith(suf) and len(t) - len(suf) >= 4:
            return t[:-len(suf)]
    return t


def _term_rx(t):
    """Matches the term at a word start (so `quest` is not found inside `request`); refs and numbers match whole."""
    s = _stem(t)
    if re.match(r"[a-z]+-\d|\d", s):  # refs and numbers match whole
        return re.compile(r"(?<![a-z0-9-])" + re.escape(s) + r"(?![a-z0-9])")
    if len(s) <= 3:  # short words (AI, PR, SSO) match whole, plural allowed
        return re.compile(r"(?<![a-z0-9-])" + re.escape(s) + r"s?(?![a-z0-9])")
    return re.compile(r"(?<![a-z0-9])" + re.escape(s))


def _fts(t):
    s = _stem(t)
    if re.match(r"[a-z]+-\d|\d", s) or len(s) <= 3:
        return f'"{t}"'
    return f'"{s}"*' if s == t.lower() else f'("{t}" OR "{s}"*)'


def term_weights(c, table, terms):
    """Rarity weight per term (idf over the whole index): `postgres` counts for more than `turned`."""
    try:
        n = int(c.execute("select value from meta where key = ?", ("n:" + table,)).fetchone()[0])
    except Exception:
        n = 100000
    w = {}
    for t in terms:
        try:
            df = c.execute(f"select count(*) from {table} where {table} match ?", ("text: " + _fts(t),)).fetchone()[0]
        except sqlite3.Error:
            df = 0
        w[t] = math.log(1 + n / (1 + df)) * (0.5 if t.lower() in SOFT else 1.0)
    return w


def score_rows(c, table, cols, terms, where_sql, params, order_boost="0", pool=400, text_at=5, ctx_at=None, prior=None,
               with_id=False):
    """Candidates from FTS (any term), scored by weighted coverage: the share of the question's words (weighted by
    rarity) the entry contains, minus a small penalty for very long entries, plus a small bonus when two adjacent
    question words sit together. Returns rows + (bm25 score, matched count, coverage 0..1, matched term set)."""
    w, ps = list(where_sql), list(params)
    if not terms:
        rows = c.execute(f"select {cols}, 0 as score from {table}" + (f" where {' and '.join(w)}" if w else "") +
                         f" order by date desc limit {pool}", ps).fetchall()
        return [r + (0, 0.0, frozenset()) for r in rows]
    weights = term_weights(c, table, terms)
    total = sum(weights.values()) or 1.0
    sel = f"select rowid, {cols}, bm25({table}) + {order_boost} as score from {table} where {table} match ?"
    tail = (" and " + " and ".join(w) if w else "") + f" order by score, date desc limit "
    got = {}
    queries = [("text: (" + " OR ".join(_fts(t) for t in terms) + ")", pool)]
    rare = sorted(terms, key=lambda t: -weights[t])[:3]
    if len(terms) > 2:  # entries holding the rarest words together must be candidates even when long ones crowd the pool
        queries += [(f"text: ({_fts(a)} AND {_fts(b)})", 60) for i, a in enumerate(rare) for b in rare[i + 1:]]
    for q, lim in queries:
        try:
            for r in c.execute(sel + tail + str(lim), [q] + ps):
                got.setdefault(r[0], r[1:])
        except sqlite3.Error:
            continue
    ids = {id(v): k for k, v in got.items()}
    rxs = [(t, _term_rx(t)) for t in terms]
    pairs = [re.compile(_term_rx(a).pattern + r"[a-z0-9]*[^a-z0-9]+(?:[a-z0-9]+[^a-z0-9]+){0,2}" + re.escape(_stem(b)))
             for a, b in zip(terms, terms[1:])]
    out = []
    for r in got.values():
        low = r[text_at].lower()
        hit = frozenset(t for t, rx in rxs if rx.search(low))
        cov = sum(weights[t] for t in hit)
        if ctx_at is not None and r[ctx_at]:  # words found only in the entry's heading / memory description: half credit
            ctx = r[ctx_at].lower()
            extra = frozenset(t for t, rx in rxs if t not in hit and rx.search(ctx))
            cov += 0.5 * sum(weights[t] for t in extra)
            hit |= extra
        cov /= total
        adj = cov - 0.04 * max(0.0, math.log2(max(len(low), 1) / 500)) + (0.04 if any(p.search(low) for p in pairs) else 0)
        if prior and cov > 0:
            adj += prior.get(r[0], 0)
            if r[0] == "index" and (KEPT.search(r[text_at]) or UNCLEAR.search(r[text_at])):
                adj -= 0.08  # a one-off that already happened, or a line its drafter could not confirm: weaker guidance
        out.append(r + (len(hit), round(cov, 4), hit, ids[id(r)], round(adj, 4)))
    out = order(out, cols.replace(" ", "").split(",").index("date"), -6)
    return out if with_id else [r[:-2] for r in out]


def order(rows, date_at, bm25_at):
    """Entries that match about equally well (last element, in steps of 0.05): the newest first (the newest owner
    decision wins), then bm25."""
    rows.sort(key=lambda r: r[bm25_at])
    rows.sort(key=lambda r: r[date_at] or "", reverse=True)
    rows.sort(key=lambda r: -round(r[-1] / 0.05))
    return rows


def ranked(c, terms, where_sql, params, pool=400, need_all=False, mode="decisions", query=None):
    """Decision/work entries for the words. Rows: (source, path, line, date, refs, text, score, matched, coverage,
    matched terms, pref, ctx). With `query` (the question as typed) and meaning search available, entries close in
    meaning join the candidates and move up, also when they share no word with the question."""
    cols = "source, path, line, date, refs, text, pref, ctx"
    rows = score_rows(c, "docs", cols, terms, where_sql, params, order_boost=f"{BOOST} - owner*2", pool=pool,
                      text_at=5, ctx_at=7, prior=PRIOR[mode], with_id=True)
    sem = meaning(c, query) if query and terms and not need_all else {}
    USED["meaning"] = bool(sem) if query and terms and not need_all else None
    if sem:
        have = {r[12] for r in rows}
        extra = [i for i in sem if i not in have]
        if extra:
            w = (" and " + " and ".join(where_sql)) if where_sql else ""
            try:
                got = c.execute(f"select rowid, {cols} from docs where rowid in ({','.join('?' * len(extra))}){w}",
                                extra + list(params)).fetchall()
            except sqlite3.Error:
                got = []
            for g in got:
                adj = PRIOR[mode].get(g[1], 0) - (0.08 if g[1] == "index" and (KEPT.search(g[6]) or UNCLEAR.search(g[6])) else 0)
                rows.append(g[1:] + (0, 0, 0.0, frozenset(), g[0], adj))
        rows = order([r[:-1] + (r[-1] + VEC_WEIGHT * (VEC_RAW if r[0] == "decision" else 1.0) * sem.get(r[12], 0.0),)
                      for r in rows], 3, 8)
    rows = [r[:6] + r[8:12] + r[6:8] for r in rows]
    return [r for r in rows if not need_all or r[7] >= len(terms)]


USED = {"meaning": None}  # did the last search rank by meaning too? (None: not asked)


def _embed(texts, query=False, timeout=60):
    """Vectors from the local model, or None when it is off, not running or slow (search then uses words only)."""
    if EMBED_MODEL in ("", "off") or not texts:
        return None
    import json, urllib.request
    pre = EMBED_PREFIX.get(EMBED_MODEL.split(":")[0], ("", ""))[1 if query else 0]
    body = json.dumps({"model": EMBED_MODEL, "input": [pre + t[:EMBED_CHARS] for t in texts], "truncate": True,
                       "options": {"num_ctx": EMBED_CTX}}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(EMBED_URL, body, {"Content-Type": "application/json"}),
                                    timeout=timeout) as r:
            v = json.load(r).get("embeddings")
        return v if v and len(v) == len(texts) else None
    except Exception as e:
        if isinstance(getattr(e, "reason", e), ConnectionRefusedError):
            _wake()
        return None


def _wake():
    """The local model server is not running (after a restart, say): on macOS, start the Ollama app hidden in the
    background, at most once in ten minutes. This search still uses words only; the next one finds the model."""
    stamp = f"{CACHE}/ollama-wake"
    try:
        if time.time() - os.path.getmtime(stamp) < 600:
            return
    except OSError:
        pass
    try:
        open(stamp, "w").close()
        if re.search(r"//(127\.0\.0\.1|localhost)[:/]", EMBED_URL) and os.path.isdir("/Applications/Ollama.app"):
            import subprocess
            subprocess.Popen(["/usr/bin/open", "-g", "-j", "-a", "Ollama"], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
    except Exception:
        pass


def _vkey(text):
    import hashlib
    return hashlib.sha1((EMBED_MODEL + "\0" + text[:EMBED_CHARS]).encode("utf-8", "replace")).hexdigest()


def embed_new(c, limit=EMBED_PER_SEARCH):
    """Give decision entries (index lines, decision rows, memory, a repository's decision docs) a vector. Vectors are
    kept by text, so re-reading a file re-embeds only its new lines. Returns how many were embedded."""
    if EMBED_MODEL in ("", "off"):
        return 0
    import array
    c.execute("create table if not exists emb(hash text primary key, v blob)")
    c.execute("create table if not exists vec(id integer primary key, hash text)")
    rows = c.execute("select rowid, text from docs where source in ('index', 'decision', 'memory') "
                     "or (source = 'repo' and owner = 1)").fetchall()
    keys = [(i, _vkey(t), t) for i, t in rows]
    known = {h for (h,) in c.execute("select hash from emb")}
    todo, seen = [], set()
    for _, h, t in keys:
        if h not in known and h not in seen:
            seen.add(h)
            todo.append((h, t))
    done = 0
    for at in range(0, len(todo[:limit] if limit else todo), 64):
        batch = (todo[:limit] if limit else todo)[at:at + 64]
        vs = _embed([t for _, t in batch])
        if not vs:
            break
        for (h, _), v in zip(batch, vs):
            n = math.sqrt(sum(x * x for x in v)) or 1.0
            c.execute("insert or replace into emb values (?, ?)", (h, array.array("f", [x / n for x in v]).tobytes()))
        done += len(batch)
    c.execute("delete from vec")
    c.executemany("insert into vec values (?, ?)", [(i, h) for i, h, _ in keys])
    c.execute("delete from emb where hash not in (select hash from vec)")
    c.execute("insert or replace into meta values ('emb', ?)", (f"{EMBED_MODEL} {len(todo) - done}",))
    return done


def meaning(c, query):
    """{docs rowid: 0..1} for the VEC_TOP entries closest in meaning to the question (1 = the closest). Empty when
    meaning search is off or the model does not answer within a few seconds."""
    top = nearest(c, query, VEC_TOP)
    if not top:
        return {}
    hi, lo = top[0][1], top[-1][1]
    return {i: (s - lo) / ((hi - lo) or 1.0) for i, s in top}


def nearest(c, query, k, timeout=5):
    """[(docs rowid, cosine similarity)] for the k decision entries closest in meaning to the text, best first."""
    try:
        m = c.execute("select value from meta where key = 'emb'").fetchone()
        if not m or m[0].rsplit(" ", 1)[0] != EMBED_MODEL:
            return []
        got = c.execute("select vec.id, emb.v from vec join emb on emb.hash = vec.hash").fetchall()
    except sqlite3.Error:
        return []
    q = _embed([query], query=True, timeout=timeout) if got else None
    if not q:
        return []
    try:
        import numpy as np
    except Exception:
        return []
    qv = np.asarray(q[0], dtype=np.float32)
    qv /= (np.linalg.norm(qv) or 1.0)
    dim = len(qv)
    got = [g for g in got if len(g[1]) == dim * 4]
    if not got:
        return []
    sims = np.frombuffer(b"".join(g[1] for g in got), dtype=np.float32).reshape(len(got), dim) @ qv
    return [(got[j][0], float(sims[j])) for j in np.argsort(-sims)[:k]]


def pref_of(text):
    """The entry's own reference: an index line's ref field or a decision row's id ('' for other text)."""
    m = INDEX_LINE.match(text)
    if m:
        return m.group(2).strip()
    m = ROW_ID.match(text)
    return m.group(1) if m else ""


def dedupe(rows, per_ref=2):
    """One entry per decision: drop repeats of text and non-index entries whose refs an index line already covers.
    A raw decision row gives way to its own index line (the distilled, status-labelled statement) when that line
    also matches the question; at most `per_ref` index lines per reference."""
    best_index = {}
    for r in rows:
        if r[0] == "index" and GROUP_REF.fullmatch(r[10] or "") and r[10] not in best_index:
            best_index[r[10]] = r
    seen_text, covered, count, emitted, shown, out = set(), set(), {}, set(), set(), []
    for r in rows:
        key = re.sub(r"\s+", " ", r[5])[:160].lower()
        refs = set(r[4].split()) if r[4] else set()
        g = r[10] if GROUP_REF.fullmatch(r[10] or "") else ""
        if r[0] != "index" and g and g in best_index and id(best_index[g]) not in emitted \
                and best_index[g][8] >= 0.6 * r[8]:
            r = best_index[g]  # show the index line in the raw row's place
            key = re.sub(r"\s+", " ", r[5])[:160].lower()
            refs = set(r[4].split()) if r[4] else set()
        if key in seen_text or id(r) in emitted or (r[0] != "index" and ((refs and refs <= covered) or g in shown)):
            continue
        if r[0] == "index" and g:
            count[g] = count.get(g, 0) + 1
            if per_ref and count[g] > per_ref:
                continue
        seen_text.add(key)
        emitted.add(id(r))
        if r[0] == "index":
            covered |= refs
            if g:
                shown.add(g)
        out.append(r)
    return out


def state(text, today=None):
    """CURRENT, REPLACED (an owner decision changed it: history only), DONE (a one-off that already happened) or
    EXPIRED (a temporary rule whose date has passed)."""
    return state_tag(text, today)[0]


def state_tag(text, today=None):
    """(state, tag). The tag says what a still-current entry carries: NARROWED by ..., UNTIL ..., UNCLEAR."""
    head = text if INDEX_LINE.match(text) else text[:600]
    if REPLACED.search(head):
        return "REPLACED", ""
    if ONE_OFF.search(head):
        return "DONE", ""
    m = TEMPORARY.search(head)
    if m:
        until = (m.group(1) or m.group(2)).strip()
        d = DATE.match(until)
        if d and d.group(1) < (today or time.strftime("%Y-%m-%d", time.gmtime())):
            return "EXPIRED", ""
        return "CURRENT", "UNTIL " + until
    m = NARROWED.search(head)
    if m:
        return "CURRENT", "NARROWED by " + (m.group(1) or m.group(2)).strip()
    if UNCLEAR.search(head):
        return "CURRENT", "UNCLEAR, check src"
    if KEPT.search(head):
        return "CURRENT", "DONE, effect kept"
    return "CURRENT", ""


def index_states(c, prefs):
    """Status of raw decision rows, taken from their index lines (the decision log itself rarely marks a row as
    superseded): {ref: (state, tag)}. REPLACED / DONE / EXPIRED only when every index line of the ref says so."""
    out = {}
    for g in prefs:
        try:
            lines = [state_tag(t) for (t,) in c.execute("select text from docs where source = 'index' and pref = ?", (g,))]
        except sqlite3.Error:
            lines = []
        if not lines:
            continue
        states = {s for s, _ in lines}
        if states <= {"REPLACED"}:
            out[g] = ("REPLACED", "")
        elif "CURRENT" not in states:
            out[g] = (sorted(states)[0], "")
        else:
            tags = [t for s, t in lines if s == "CURRENT" and t.startswith("NARROWED")]
            part = states - {"CURRENT"}
            out[g] = ("CURRENT", tags[0] if tags else ("partly " + "/".join(sorted(part)) + " in the index" if part else ""))
    return out


def snippet(text, terms, width=300):
    """The part of a long entry that holds most of the question's words (not just its first lines)."""
    flat = re.sub(r"\s+", " ", text)
    if len(flat) <= width or not terms or INDEX_LINE.match(flat):
        return flat[:width]  # an index line starts with its date, ref and decision: always show that part
    low = flat.lower()
    pos = sorted((m.start(), i) for i, t in enumerate(terms) for m in _term_rx(t).finditer(low))[:400]
    if not pos:
        return flat[:width]

    def distinct(a):
        return len({i for p, i in pos if a <= p < a + width})

    best_start, best = 0, distinct(0)
    for p, _ in pos:
        s = max(0, p - 40)
        d = distinct(s)
        if d > best:
            best_start, best = s, d
    if best_start == 0:
        return flat[:width]
    m = ROW_ID.match(flat)
    head = (m.group(0) + " ") if m else ""
    s = flat.rfind(" ", 0, best_start) + 1
    return head + "… " + flat[s:s + width - len(head)]


def ex(p, base=None):
    p = os.path.expanduser(p)
    if base and not os.path.isabs(p):
        p = os.path.join(base, p)
    return os.path.realpath(p)


def _load(path):
    with open(path) as f:
        return json.load(f)


def repo_root(cwd):
    d = os.path.realpath(cwd)
    while True:
        if os.path.exists(os.path.join(d, ".git")) or os.path.exists(os.path.join(d, LOCAL_FILE)):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def repo_name(root):
    return "repo-" + re.sub(r"[^a-z0-9._-]", "", os.path.basename(root).lower()) + "-" + hashlib.sha1(root.encode()).hexdigest()[:6]


def local_profile(root):
    """A repository's own .agent-recall.json is untrusted (it arrives with any clone). It may only add files inside
    that repository, labelled `repo`, plus a description, a decision index and a decision log inside the repository. It cannot name
    the profile, change the patterns, drop the global layer or narrow the edit guard."""
    try:
        raw = _load(os.path.join(root, LOCAL_FILE))
    except Exception:
        raw = {}
    if not isinstance(raw, dict):
        raw = {}

    def inside(p):
        q = ex(p, root)
        return q if os.path.commonpath([q, root]) == root else None

    prof = {"name": repo_name(root), "description": str(raw.get("description", ""))[:200], "roots": [], "files": []}
    for r in raw.get("roots", []) if isinstance(raw.get("roots"), list) else []:
        q = isinstance(r, dict) and isinstance(r.get("path"), str) and inside(r["path"])
        if q:
            prof["roots"].append({"source": "repo", "path": q})
    for f in raw.get("files", []) if isinstance(raw.get("files"), list) else []:
        q = isinstance(f, dict) and isinstance(f.get("path"), str) and inside(f["path"])
        if q:
            prof["files"].append({"source": "repo", "path": q})
    def plain(p):
        """The session-start hook shows the index and the decision log by name, so a name may hold no free text. The
        check runs on the resolved path, because a link with a plain name can point at a file with any name."""
        q = inside(p) if isinstance(p, str) else None
        return q if q and re.fullmatch(r"[\w./-]{1,200}", os.path.relpath(q, root)) else None

    idx, log = plain(raw.get("index")), plain(raw.get("decision_log"))
    if idx:
        prof["index"] = idx
    if log and os.path.isfile(log):
        prof["decision_log"] = os.path.relpath(log, root)
    return prof


def load_profile(name=None, cwd=None):
    """Pick the profile for a folder: --profile/AGENT_RECALL_PROFILE, else the longest `match`, else the
    repository's .agent-recall.json, else a per-repository default. Then add the global and repository layers."""
    cwd = cwd or os.getcwd()
    name = name or os.environ.get("AGENT_RECALL_PROFILE")
    root = repo_root(cwd)
    prof, base, src = None, None, None
    named = {}
    for p in glob.glob(os.path.join(PROFILE_DIR, "*.json")):
        if os.path.basename(p) != "global.json":
            try:
                named[p] = _load(p)
            except Exception:
                continue
    if name:
        name = re.sub(r"[^a-z0-9._-]", "", name.lower()).lstrip(".")
        src = os.path.join(PROFILE_DIR, f"{name}.json")
        prof = named.get(src)
    if prof is None and not name:
        best = 0
        real = os.path.realpath(cwd)
        for p, cand in named.items():
            for m in cand.get("match", []):
                m = ex(m, os.path.dirname(p))
                if (real == m or real.startswith(m + "/")) and len(m) > best:
                    prof, best, src = cand, len(m), p
    if prof is None and root and os.path.exists(os.path.join(root, LOCAL_FILE)):
        prof, base = local_profile(root), root
    if prof is None:
        prof = {"name": repo_name(root) if root else "global"}
    elif base is None and src:
        base = os.path.dirname(src)  # a named profile: its relative paths are read from the folder that holds it
    prof = dict(prof)
    prof["_base"] = base
    roots = [dict(r, path=ex(r["path"], base)) for r in prof.get("roots", [])]
    files = [dict(f, path=ex(f["path"], base)) for f in prof.get("files", [])]
    g = _load(os.path.join(PROFILE_DIR, "global.json")) if os.path.exists(os.path.join(PROFILE_DIR, "global.json")) else {}
    if prof.get("include_global", True):
        roots += [dict(r, path=ex(r["path"])) for r in g.get("roots", [])]
        files += [dict(f, path=ex(f["path"])) for f in g.get("files", [])]
    # The global protected folders always apply, whatever a profile says.
    prof["protected_dirs"] = list(prof.get("protected_dirs", [])) + g.get("protected_dirs", [])
    if root and prof.get("include_repo", True):
        for n in ("AGENTS.md", "CLAUDE.md", "DECISIONS.md", "README.md"):
            files.append({"source": "repo", "path": os.path.join(root, n)})
        for sub in ("docs", "doc", "adr"):
            roots.append({"source": "repo", "path": os.path.join(root, sub), "names": DOC_NAMES})
        for sub in ("docs/adr", "docs/decisions", "decisions"):
            roots.append({"source": "repo", "path": os.path.join(root, sub)})
    if prof.get("index"):
        prof["index"] = ex(prof["index"], base)
        files.append({"source": "index", "path": prof["index"]})
    # Another project's decision index is that project's alone, even when it sits in a folder the global layer searches.
    prof["_foreign"] = {ex(o["index"], os.path.dirname(p)) for p, o in named.items()
                        if p != src and isinstance(o.get("index"), str)} - \
                       {prof.get("index")}
    prof["_roots"], prof["_files"], prof["_repo"] = roots, files, root
    prof["_protected_dirs"] = [ex(d, base).rstrip("/") + "/" for d in prof.get("protected_dirs", [])]
    if PROFILE_DIR.rstrip("/") + "/" not in prof["_protected_dirs"]:
        prof["_protected_dirs"].append(PROFILE_DIR.rstrip("/") + "/")  # the profiles decide what is guarded
    prof["_protected_names"] = set(prof.get("protected_names", [])) | set(GLOBAL_PROTECTED_NAMES)
    for k, v in DEFAULTS.items():
        prof.setdefault(k, v)
    prof["name"] = re.sub(r"[^a-z0-9._-]", "", str(prof["name"]).lower()).lstrip(".") or "global"
    prof["db"] = f"{CACHE}/{prof['name']}.db"
    return prof


def walk(prof, r):
    root, pat = r["path"], re.compile(r["names"], re.I) if r.get("names") else None
    skip = [ex(s) for s in r.get("skip", [])]
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in PRUNE and not x.startswith(".")]
        if any(d == s or d.startswith(s + "/") for s in skip):
            dirs[:] = []
            continue
        for f in fs:
            if not f.endswith(".md") or ".bak" in f or f.startswith(".") or f == "MEMORY.md":
                continue  # MEMORY.md is the pointer list sessions already have loaded; its lines repeat the memories
            if pat and not pat.search(f):
                continue
            yield os.path.join(d, f)


def files(prof, c=None, force=True):
    """(source, path, root) of every file to index. A folder that is slow to walk (hundreds of thousands of
    entries) is walked at most every WALK_EVERY seconds; in between only its already known files are re-checked,
    so a search stays fast and a new report there shows up within WALK_EVERY (or at once with --refresh)."""
    seen = set(prof.get("_foreign", ()))
    walks = dict(c.execute("select key, value from meta where key like 'walk:%'")) if c is not None else {}
    for r in prof["_roots"]:
        root = r["path"]
        if not os.path.isdir(root):
            continue
        ts, dur = (walks.get("walk:" + root) or "0 0").split()[:2]
        if c is not None and not force and float(dur) > SLOW_WALK and time.time() - float(ts) < WALK_EVERY:
            # Rules can split one folder into several sources. A cached walk
            # must not let the first rule claim the other rules' files.
            cached = c.execute("select path from files where root = ? and (source = ? or path = ?)",
                               (root, r["source"], prof.get("index")))
            found = [p for (p,) in cached if os.path.isfile(p)]
        else:
            t = time.time()
            found = list(walk(prof, r))
            if c is not None:
                c.execute("insert or replace into meta values (?, ?)", ("walk:" + root, f"{time.time():.0f} {time.time() - t:.2f}"))
        for p in found:
            if p not in seen:
                seen.add(p)
                yield ("index" if p == prof.get("index") else r["source"]), p, root
    for f in prof["_files"]:
        if os.path.isfile(f["path"]) and f["path"] not in seen:
            seen.add(f["path"])
            yield f["source"], f["path"], ""


def chunks(text, row=None):
    """Entries (log lines, decision rows, bullets) become one chunk each; other text splits by heading/paragraph.
    `row` is the profile's decision_row: a profile whose decision rows carry no id (dated table rows, say) still gets
    one chunk per row. Without it a long table was one block cut at 6,000 characters, and its last rows were never found.
    Yields (line, text, context): context is the nearest heading above, or a memory file's name and description."""
    lines = text.splitlines()
    buf, start, out, ctx, base = [], 1, [], "", ""
    if lines and lines[0].strip() == "---":  # memory frontmatter: its name and description describe every chunk
        fm = "\n".join(lines[1:40]).split("\n---", 1)[0]
        ctx = base = " ".join(m.group(1).strip().strip('"') for m in re.finditer(r"^(?:name|description):\s*(.+)$", fm, re.M))[:300]

    def flush():
        if buf:
            t = "\n".join(buf).strip()
            if t:
                out.append((start, t[:6000], ctx))

    for i, l in enumerate(lines, 1):
        if ENTRY.match(l) or l.startswith("#") or (row and row.match(l)):
            flush()
            buf, start = [l], i
            if l.startswith("#"):
                ctx = (base + " " + l.lstrip("# ").strip()[:200]).strip()
            else:
                out.append((i, l.strip()[:6000], ctx))
                buf = []
            continue
        if not l.strip() and sum(len(x) for x in buf) > 1500:
            flush()
            buf, start = [], i + 1
            continue
        if not buf:
            start = i
        buf.append(l)
    flush()
    return out


def _private(path, mode):
    """The index holds decision text and chat messages: this user only."""
    try:
        if os.stat(path).st_mode & 0o777 != mode:
            os.chmod(path, mode)
    except OSError:
        pass


def connect(prof, readonly=False):
    if readonly:
        return sqlite3.connect(f"file:{prof['db']}?mode=ro", uri=True, timeout=2)
    os.makedirs(CACHE, mode=0o700, exist_ok=True)
    _private(CACHE, 0o700)
    c = sqlite3.connect(prof["db"], timeout=30)
    try:
        _private(prof["db"], 0o600)
        c.execute("pragma journal_mode=wal")  # hooks read while a search refreshes
        c.execute("create table if not exists meta(key text primary key, value text)")
        v = c.execute("select value from meta where key = 'version'").fetchone()
        if not v or v[0] != VERSION:
            c.execute("drop table if exists docs")
            c.execute("drop table if exists files")
            c.execute("delete from meta")
            c.execute("insert into meta values ('version', ?)", (VERSION,))
            c.commit()
        c.execute("create table if not exists files(path text primary key, mtime real, source text, root text)")
        c.execute("create virtual table if not exists docs using fts5(text, source unindexed, path unindexed, "
                  "line unindexed, date unindexed, refs, owner unindexed, pref unindexed, ctx, tokenize='porter unicode61')")
    except BaseException:
        c.close()
        raise
    return c


def refresh(c, prof, force=False):
    """Index new and changed files. Returns the number of changed files, or None when another refresh of this
    index is running (the search then uses what is indexed so far instead of waiting)."""
    import fcntl
    with open(prof["db"] + ".lock", "w") as lock:
        _private(prof["db"] + ".lock", 0o600)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return None
        try:
            return _refresh(c, prof, force)
        except sqlite3.OperationalError:  # locked by a reader that would not let go: search what is there
            c.rollback()
            return None
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def _settings_changed(c, key, settings):
    """Save the effective inputs alongside the rows they describe in this transaction."""
    value = hashlib.sha256(json.dumps(settings, sort_keys=True).encode("utf-8")).hexdigest()
    if c.execute("select value from meta where key=?", (key,)).fetchone() == (value,):
        return False
    c.execute("insert or replace into meta values (?, ?)", (key, value))
    return True


def _refresh(c, prof, force):
    refs, owner, drow = re.compile(prof["refs"]), re.compile(prof["owner"], re.I), re.compile(prof["decision_row"])
    # A pattern can change the meaning of an unchanged file. A folder filter
    # only needs a fresh walk, even for folders normally cached for ten minutes.
    reparse = _settings_changed(c, "parsing", [refs.pattern, owner.pattern, drow.pattern])
    selection = [prof["_roots"], prof.get("index"), sorted(prof.get("_foreign", ()))]
    rewalk = _settings_changed(c, "selection", selection)
    known = {p: (stamp, src, root) for p, stamp, src, root in c.execute("select path, mtime, source, root from files")}
    present, changed = set(), 0
    for src, p, root in files(prof, c, force or rewalk):
        try:
            m = os.path.getmtime(p)
        except OSError:
            continue
        if not reparse and known.get(p) == (m, src, root):
            present.add(p)
            continue
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        present.add(p)
        fdate = time.strftime("%Y-%m-%d", time.gmtime(m))
        decision_doc = src in ("repo", "memory") and (src == "memory" or DECISION_DOC.search(p))
        c.execute("delete from docs where path=?", (p,))
        rows = []
        for line, t, ctx in chunks(text, drow):
            s = "decision" if drow.match(t) and src != "index" else src
            d = DATE.search(t)
            date = d.group(1) if d else ("" if s in ("decision", "tracker", "index") else fdate)
            rows.append((t, s, p, line, date, " ".join(sorted(set(refs.findall(t)))),
                         1 if (s in ("index", "decision") or decision_doc or owner.search(t)) else 0, pref_of(t), ctx))
        c.executemany("insert into docs values (?,?,?,?,?,?,?,?,?)", rows)
        c.execute("insert or replace into files values (?,?,?,?)", (p, m, src, root))
        changed += 1
    for p in set(known) - present:
        c.execute("delete from docs where path=?", (p,))
        c.execute("delete from files where path=?", (p,))
        changed += 1
    if changed:
        # Row IDs can be reused. Don't rank new rows with old vectors, even if
        # meaning search was off when the files changed.
        c.execute("delete from meta where key = 'emb'")
    if changed or not c.execute("select 1 from meta where key = 'n:docs'").fetchone():
        c.execute("insert or replace into meta values ('n:docs', (select count(*) from docs_docsize))")
    c.commit()
    m = c.execute("select value from meta where key = 'emb'").fetchone()
    if changed or force or not m or m[0] != f"{EMBED_MODEL} 0":  # new entries, another model, or a backlog
        try:
            embed_new(c, limit=0 if force else EMBED_PER_SEARCH)
            c.commit()
        except sqlite3.Error:
            c.rollback()
    return changed


def write_receipt(prof, argv, n):
    os.makedirs(CACHE, mode=0o700, exist_ok=True)
    with open(RECEIPTS, "a") as r:
        r.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{prof['name']}\t{' '.join(argv)}\t{n}\n")
    _private(RECEIPTS, 0o600)


def fresh_receipt(prof, seconds=1800):
    import calendar
    try:
        with open(RECEIPTS, "rb") as f:  # the log only grows: the newest lines are enough
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 65536))
            tail = f.read().decode("utf-8", "replace")
        for line in reversed(tail.strip().splitlines()):
            ts, name = line.split("\t")[:2]
            if name == prof["name"]:
                return time.time() - calendar.timegm(time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")) < seconds
    except Exception:
        pass
    return False


def where(prof):
    print(f"profile: {prof['name']}  ({prof.get('description', 'no description')})")
    print(f"db: {prof['db']}\nrepository: {prof['_repo'] or '-'}\nindex: {prof.get('index') or '-'}")
    print(f"decision log: {prof.get('decision_log') or '-'}")
    for r in prof["_roots"]:
        if os.path.isdir(r["path"]):
            print(f"  dir  {r['source']:9} {r['path'].replace(H, '~')}" + (f"  (names ~ {r['names'][:40]})" if r.get("names") else ""))
    for f in prof["_files"]:
        if os.path.isfile(f["path"]):
            print(f"  file {f['source']:9} {f['path'].replace(H, '~')}")
    print("protected: " + ", ".join([d.replace(H, '~') for d in prof["_protected_dirs"]] + sorted(prof["_protected_names"])))
    if EMBED_MODEL in ("", "off"):
        print("meaning search: off")
    else:
        try:
            with closing(connect(prof, readonly=True)) as c:
                m = c.execute("select value from meta where key = 'emb'").fetchone()
                n = c.execute("select count(*) from vec").fetchone()[0]
            up = bool(_embed(["ping"], query=True, timeout=5))
            print(f"meaning search: model {EMBED_MODEL} ({'answering' if up else 'NOT answering: start the Ollama app'}), "
                  f"{n} decision entries embedded" + (f", {m[0].rsplit(' ', 1)[1]} waiting" if m else ", not built yet"))
        except Exception:
            print(f"meaning search: model {EMBED_MODEL}, not built yet (run `recall --refresh`)")


def project_prefixes(prof):
    """Folders whose chats belong to this project: the repository, or the profile's `match` plus `chat_also`
    (earlier locations of the same project, so chats from before a move stay findable)."""
    if prof.get("_repo") and not prof.get("match"):
        return [prof["_repo"]]
    return [ex(m, prof.get("_base")) for m in list(prof.get("match", [])) + list(prof.get("chat_also", []))]


PANEL = re.compile(r"Q: (.*?)\nA: (.*?)(?=\nQ: |\nNote on |\Z)", re.S)


def chat_body(text, terms, width=300):
    """A question-panel answer shows each answer in full with its question shortened: the answer is the decision."""
    if not text.startswith("[question panel answer]"):
        return snippet(text, terms, width)
    parts = []
    for q, a in PANEL.findall(text):
        q, a = re.sub(r"\s+", " ", q), re.sub(r"\s+", " ", a)
        parts.append(f"Q: {q[:110]}{'…' if len(q) > 110 else ''} A: {a[:220]}")
    notes = re.findall(r"\n(Note on .*)", text)
    return ("[question panel answer] " + " | ".join(parts + [re.sub(r'\s+', ' ', n)[:200] for n in notes]))[:max(width, 600)]


def search_chats(prof, argv, opts, terms):
    """The chat log: what the owner and agents said in every Claude Code and Codex session (chats.py)."""
    sys.path.insert(0, HERE)
    import chats
    got = chats.refresh()
    where_sql, params = [], []
    if opts.get("ref"):
        where_sql.append("text LIKE ?")
        params.append(f"%{opts['ref']}%")
    if opts.get("decisions") or opts.get("owner"):
        where_sql.append("speaker = 'owner'")
    pre = [] if opts.get("all-projects") else project_prefixes(prof)
    if pre:  # a message with no recorded folder (typed Codex prompts) could belong to any project: keep it
        where_sql.append("(cwd = '' or " + " or ".join("cwd = ? or cwd like ?" for _ in pre) + ")")
        for p in pre:
            params += [p, p + "/%"]
    for k, op in (("since", "date >= ?"), ("until", "date <= ?")):
        if opts.get(k):
            where_sql.append(op)
            params.append(opts[k])
    if not where_sql and not terms:
        sys.exit("give words, --ref or a filter")
    lim = int(opts["limit"])
    with closing(chats.connect()) as c:
        rows = score_rows(c, "chats", "speaker, tool, cwd, session, date, text", terms, where_sql, params,
                          order_boost="- (speaker = 'owner')*2", pool=300, text_at=5)
    if opts.get("ref"):
        rx = re.compile(r"(?<![A-Za-z0-9-])" + re.escape(opts["ref"]) + r"(?![A-Za-z0-9])")
        rows = [r for r in rows if rx.search(r[5])]
    if terms and rows and rows[0][7] < len(terms):
        print(f"(no message has all of: {' '.join(terms)}; showing the closest)")
    seen = set()
    for sp, tool, cwd, ses, d, text, _, _, cov, _ in rows:
        key = re.sub(r"\s+", " ", text)[:200]
        if key in seen or len(seen) >= lim:
            continue
        seen.add(key)
        body = text if opts.get("full") else chat_body(text, terms)
        print(f"{d or 'date ?'} · {tool} {sp} · {(cwd or '-').replace(H, '~')} · session {ses[:13]}\n    {body}")
    scope = "all projects" if not pre else f"profile {prof['name']}"
    note = "index busy, searched what is indexed so far" if got is None else f"refreshed {got[0]} transcripts"
    print(f"-- {len(seen)} chat messages, {scope} ({note}). Owner lines are the owner's own words; cite the date.")
    write_receipt(prof, argv, len(seen))


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    opts, words, it = {"limit": 8}, [], iter(argv)
    for a in it:
        if a in ("--source", "--since", "--until", "--limit", "--ref", "--profile"):
            opts[a[2:]] = next(it, "")
        elif a in ("--decisions", "--any", "--full", "--where", "--refresh", "--chats", "--owner", "--all-projects",
                   "--history", "--current"):
            opts[a[2:]] = True
        else:
            words.append(a)
    prof = load_profile(opts.get("profile"))
    if opts.get("where"):
        return where(prof)
    if opts.get("chats"):
        terms = query_terms(words)
        return search_chats(prof, argv, opts, terms)
    with closing(connect(prof)) as c:
        return search_docs(c, prof, argv, opts, words)


def search_docs(c, prof, argv, opts, words):
    n = refresh(c, prof, force=bool(opts.get("refresh")))
    if opts.get("refresh"):
        print(f"{prof['name']}: " + ("another refresh is running" if n is None else f"refreshed {n} changed files"))
        return
    terms = query_terms(words)
    where_sql, params = [], []
    if opts.get("ref"):
        where_sql.append("(refs LIKE ? OR text LIKE ?)")
        params += [f"%{opts['ref']}%", f"%{opts['ref']}%"]
    if opts.get("decisions"):
        where_sql.append("owner = 1")
    for k, op in (("source", "source = ?"), ("since", "date >= ?"), ("until", "date <= ?")):
        if opts.get(k):
            where_sql.append(op)
            params.append(opts[k])
    if not terms and not where_sql:
        sys.exit("give words, --ref or a filter")
    rows = ranked(c, terms, where_sql, params, mode="decisions" if opts.get("decisions") else "recall",
                  query=None if opts.get("ref") else " ".join(words))
    if opts.get("ref"):  # D-5 must not bring D-56
        rx = re.compile(r"(?<![A-Za-z0-9-])" + re.escape(opts["ref"]) + r"(?![A-Za-z0-9])")
        rows = [r for r in rows if rx.search(r[5]) or rx.search(r[4] or "")]
    if opts.get("ref"):  # the decision itself (its index lines, then its log row) before entries that mention it
        rows.sort(key=lambda r: 0 if r[10] == opts["ref"] and r[0] == "index" else 1 if r[10] == opts["ref"] else 2)
    rows = dedupe(rows, per_ref=0 if (opts.get("ref") or opts.get("history")) else 2)
    lim = int(opts["limit"])
    raw = {r[10] for r in rows[:lim * 6] if r[0] != "index" and GROUP_REF.fullmatch(r[10] or "")}
    from_index = index_states(c, raw)

    def st(r):
        if r[0] != "index" and r[10] in from_index:
            return from_index[r[10]]
        return state_tag(r[5])

    def show(r, label, width=300):
        s, p, line, d, refs, text = r[:6]
        tag = st(r)[1]
        mark = f"[{label}] " if label else (f"[{tag}] " if tag else "")
        ref = r[10] or " ".join((refs or "").split()[:6])  # the entry's own ref when it has one, else refs it mentions
        body = text if opts.get("full") else snippet(text, terms, width)
        print(f"{d or 'date ?'} · {mark}{s} · {ref or '-'} · {p.replace(H, '~')}:{line}\n    {body}")

    if opts.get("history"):  # everything, newest first, each labelled: how a decision changed over time
        rows = sorted(rows[:lim], key=lambda r: r[3] or "", reverse=True)
        for r in rows:
            show(r, st(r)[0])
        shown = len(rows)
    else:
        cur = [r for r in rows if st(r)[0] == "CURRENT"][:lim]
        old = [] if opts.get("current") else [r for r in rows[:lim * 4] if st(r)[0] != "CURRENT"][:2]
        for r in cur:
            show(r, "")
        if old:
            print("== Older or one-off entries (history only, do not follow; a CURRENT entry above or a newer decision "
                  "replaces them; --history shows the full chain):")
            for r in old:
                show(r, st(r)[0], 200)
        shown = len(cur) + len(old)
    note = "index busy, searched what is indexed so far" if n is None else f"refreshed {n} changed files"
    if USED["meaning"] is False and EMBED_MODEL not in ("", "off"):
        note += "; word matches only, the local meaning model did not answer (is the Ollama app running?)"
    print(f"-- {shown} results, profile {prof['name']} ({note}). "
          "Cite date + ref; the newest owner decision wins.")
    write_receipt(prof, argv, shown)


if __name__ == "__main__":
    main(sys.argv[1:])
