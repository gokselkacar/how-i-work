#!/usr/bin/env python3
"""Chat log index for recall: what was said in every Claude Code and Codex session on this machine.

Indexes only conversation text: the owner's typed messages (speaker `owner`), including the ones typed while an
agent was working and the question-panel answers; prompts that agents, scripts or other sessions sent to an
agent (`agent-prompt`); and agents' text replies (`agent`). Tool calls, tool output, thinking, system and
injected instruction text are left out. Secret-shaped strings (API keys, private keys, "password: ...") are
masked before they are stored. Rows stay after a transcript file is cleaned up, so the index is also the
long-term archive. Local only (chats.db in the cache folder, ~/.cache/agent-recall unless $AGENT_RECALL_CACHE
moves it, readable by this user only); never synced or uploaded.

  chats.py --refresh      index new or changed transcript files (incremental)
"""
import json, os, re, sqlite3, sys, time
from contextlib import closing

H = os.path.expanduser("~")
DB = os.path.join(os.path.realpath(os.path.expanduser(os.environ.get("AGENT_RECALL_CACHE") or f"{H}/.cache/agent-recall")),
                  "chats.db")
CLAUDE_DIRS = [f"{H}/.claude/projects"]
CODEX_HISTORY = f"{H}/.codex/history.jsonl"
CODEX_DIRS = [f"{H}/.codex/sessions", f"{H}/.codex/archived_sessions"]
VERSION = "2"  # reader version: a different stored value re-reads every transcript that still exists (rows of
#                deleted transcripts are kept) and masks secrets in the rows already stored
TAGS = re.compile(r"<(system-reminder|command-[a-z-]+|local-command-[a-z-]+|task-notification|user-prompt-submit-hook|"
                  r"ide_[a-z_]+|pasted_content[^>]*)>.*?</\1[^>]*>", re.S)
PEER = re.compile(r"^(?:Another Claude session sent a message:\s*)?<(cross-session-message|agent-message)\b([^>]*)>\s*(.*?)\s*"
                  r"(?:</\1>|\Z)", re.S)
SKIP_START = ("This session is being continued", "Caveat:", "[Request interrupted", "Base directory for this skill",
              "# AGENTS.md", "<environment_context", "<user_instructions", "<permissions", "## Memory",
              "[Cross-session delivery notice", "[SYSTEM NOTIFICATION")
SECRETS = re.compile(
    r"sk-ant-[A-Za-z0-9_-]{20,}|\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"
    r"|\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})|\bxox[abpsr]-[A-Za-z0-9-]{10,}"
    r"|\b[sr]k_(?:live|test)_[A-Za-z0-9]{16,}|\bAIza[0-9A-Za-z_-]{30,}"
    r"|\beyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S)
PASSWORD = re.compile(r"(?i)\b(pass(?:word|wd|phrase)?|pwd)(\s*(?:is|[:=])\s*[`'\"]?)(?=[^\s,;]*[\d!@#$%^&*])([^\s,;`'\"]{6,})")
TOKEN = re.compile(r"(?i)\b(secret|token|api[_ -]?key)(\s*(?:is|[:=])\s*[`'\"]?)(?=[A-Za-z0-9_./+=-]*\d)([A-Za-z0-9_./+=-]{16,})")
MAXLEN = 4000


def _private(path, mode):
    try:
        if os.stat(path).st_mode & 0o777 != mode:
            os.chmod(path, mode)
    except OSError:
        pass


def connect(readonly=False):
    if readonly:
        return sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=2)
    os.makedirs(os.path.dirname(DB), mode=0o700, exist_ok=True)
    _private(os.path.dirname(DB), 0o700)
    c = sqlite3.connect(DB, timeout=30)
    try:
        _private(DB, 0o600)
        c.execute("pragma journal_mode=wal")
        c.execute("create table if not exists files(path text primary key, mtime real, size integer)")
        c.execute("create table if not exists meta(key text primary key, value text)")
        c.execute("create virtual table if not exists chats using fts5(text, speaker unindexed, tool unindexed, "
                  "cwd unindexed, session unindexed, date unindexed, path unindexed, tokenize='porter unicode61')")
    except BaseException:
        c.close()
        raise
    return c


def mask(t):
    """Never store a secret someone pasted into a chat: keys, tokens, private keys and `password: value`."""
    t = SECRETS.sub("[secret removed]", t)
    t = PASSWORD.sub(lambda m: m.group(1) + m.group(2) + "[secret removed]", t)
    return TOKEN.sub(lambda m: m.group(1) + m.group(2) + "[secret removed]", t)


def clean(t):
    t = TAGS.sub("", t or "")
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S).strip()  # desktop reply markers ("<!-- reply 1 -->")
    if not t or t.startswith(SKIP_START) or t.startswith("<"):
        return ""
    return mask(t)[:MAXLEN]


def peer(t):
    """A message another session sent (a relay, a coordinator's note): its body, with the sender's name."""
    m = PEER.match((t or "").strip())
    if not m:
        return ""
    name = re.search(r'from-name="([^"]*)"', m.group(2))
    body = clean(m.group(3))
    return (f"[from {name.group(1)}] " if name and body else "") + body


def texts(content, kind):
    if isinstance(content, str):
        return [content]
    out = []
    for b in content or []:
        if isinstance(b, dict) and b.get("type") in kind:
            out.append(b.get("text") or "")
    return out


def is_human(j):
    """Owner-typed turn: newer transcripts say origin.kind/turnOrigin 'human'; older ones only name the entrypoint
    (desktop app or terminal CLI = the owner; sdk-py / sdk-cli = scripts and headless reviews). Subagents never."""
    if j.get("isSidechain"):
        return False
    kind = (j.get("origin") or {}).get("kind") or j.get("turnOrigin")
    if kind:
        return kind == "human"
    return j.get("entrypoint") in ("claude-desktop", "cli")


def queued_rows(j, cwd, session, path):
    """A message that arrived while the agent was working is stored as a `queued_command` attachment, not as a
    user turn. The owner's mid-turn messages (often corrections) carry origin.kind 'human'; coordinator and
    other-session messages are agent prompts; task and CI notifications are skipped."""
    a = j.get("attachment") or {}
    if a.get("type") != "queued_command" or a.get("isMeta") and (a.get("origin") or {}).get("kind") not in ("peer", "coordinator"):
        return
    kind = (a.get("origin") or {}).get("kind") if isinstance(a.get("origin"), dict) else None
    date = (j.get("timestamp") or a.get("timestamp") or "")[:10]
    for t in texts(a.get("prompt"), ("text",)):
        if kind == "human" and not j.get("isSidechain"):
            t = clean(t)
            if len(t) >= 2:
                yield (t, "owner", "claude", cwd, session, date, path)
        elif kind in ("peer", "coordinator"):
            t = peer(t) or clean(t)
            if len(t) >= 40:
                yield (t, "agent-prompt", "claude", cwd, session, date, path)


def _lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        yield from f


def claude_rows(path):
    cwd = session = ""
    for line in _lines(path):
        if '"queued_command"' in line and '"attachment"' in line[:600] and '"type":"api-request' not in line[:80]:
            try:
                j = json.loads(line)
            except ValueError:
                continue
            if j.get("type") == "attachment":
                cwd = j.get("cwd") or cwd
                session = j.get("sessionId") or session
                yield from queued_rows(j, cwd, session, path)
            continue
        panel = '"answers"' in line and '"toolUseResult"' in line
        if (('"tool_use_id"' in line and not panel) or '"type":"api-request' in line or '"role"' not in line):
            continue
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") not in ("user", "assistant"):
            continue
        cwd = j.get("cwd") or cwd
        session = j.get("sessionId") or session
        m = j.get("message") or {}
        date = (j.get("timestamp") or "")[:10]
        if panel:
            r = j.get("toolUseResult")
            if isinstance(r, dict) and isinstance(r.get("answers"), dict) and r["answers"]:
                qa = [f"Q: {q}\nA: {a}" for q, a in r["answers"].items()]
                notes = r.get("annotations") or {}
                qa += [f"Note on {q[:80]}: {v.get('notes')}" for q, v in notes.items() if isinstance(v, dict) and v.get("notes")]
                yield (mask("[question panel answer]\n" + "\n".join(qa))[:MAXLEN], "owner", "claude", cwd, session, date, path)
            continue
        if j["type"] == "user":
            if j.get("isMeta") and (j.get("origin") or {}).get("kind") != "peer":
                continue
            speaker = "owner" if is_human(j) else "agent-prompt"
            parts = texts(m.get("content"), ("text",))
        else:
            speaker = "agent"
            parts = texts(m.get("content"), ("text",))
        for t in parts:
            t = (peer(t) if speaker == "agent-prompt" else "") or clean(t)
            if len(t) >= (2 if speaker == "owner" else 40):
                yield (t, speaker, "claude", cwd, session, date, path)


def codex_rows(path):
    cwd = session = ""
    interactive = True
    for line in _lines(path):
        if '"session_meta"' in line[:200] or '"turn_context"' in line[:200]:
            try:
                p = json.loads(line).get("payload") or {}
            except ValueError:
                continue
            cwd = p.get("cwd") or cwd
            session = p.get("id") or p.get("session_id") or session
            if p.get("originator"):
                interactive = p["originator"] != "codex_exec"
            continue
        if '"type":"message"' not in line or ('"role":"user"' not in line and '"role":"assistant"' not in line):
            continue
        try:
            j = json.loads(line)
        except ValueError:
            continue
        p = j.get("payload") or {}
        if p.get("type") != "message" or p.get("role") not in ("user", "assistant"):
            continue
        date = (j.get("timestamp") or "")[:10]
        if p["role"] == "user":
            speaker = "owner" if interactive else "agent-prompt"
            parts = texts(p.get("content"), ("input_text",))
        else:
            speaker = "agent"
            parts = texts(p.get("content"), ("output_text",))
        for t in parts:
            t = clean(t)
            if len(t) >= (2 if speaker == "owner" else 40):
                yield (t, speaker, "codex", cwd, session, date, path)


def codex_history_rows(path):
    """~/.codex/history.jsonl: the owner's typed Codex prompts (CLI), one per line."""
    for line in _lines(path):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        t = clean(j.get("text"))
        if len(t) >= 2:
            yield (t, "owner", "codex", "", j.get("session_id") or "",
                   time.strftime("%Y-%m-%d", time.gmtime(j.get("ts") or 0)), path)


def transcripts():
    if os.path.isfile(CODEX_HISTORY):
        yield "codex-history", CODEX_HISTORY
    for tool, dirs in (("claude", CLAUDE_DIRS), ("codex", CODEX_DIRS)):
        for root in dirs:
            for d, _, fs in os.walk(root):
                for f in fs:
                    if f.endswith(".jsonl"):
                        yield tool, os.path.join(d, f)


def refresh(c=None, quiet=True):
    """Skip (return None) when another refresh holds the lock, so searches never wait on a long build."""
    import fcntl
    os.makedirs(os.path.dirname(DB), mode=0o700, exist_ok=True)
    with open(DB + ".lock", "w") as lock:
        _private(DB + ".lock", 0o600)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return None
        try:
            if c is not None:  # The caller owns this connection.
                return _refresh(c, quiet)
            with closing(connect()) as db:
                return _refresh(db, quiet)
        except sqlite3.OperationalError:
            return None
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def upgrade(c, quiet=True):
    """Reader changed: mask secrets in the rows already stored (they may be the only copy) and forget file
    stamps, so every transcript that still exists is read again with the new reader."""
    n = 0
    for rowid, text in c.execute("select rowid, text from chats").fetchall():
        m = mask(text)
        if m != text:
            c.execute("update chats set text = ? where rowid = ?", (m, rowid))
            n += 1
    c.execute("update files set mtime = 0")
    c.execute("insert or replace into meta values ('version', ?)", (VERSION,))
    c.commit()
    if not quiet:
        print(f"reader v{VERSION}: masked secrets in {n} stored rows; re-reading existing transcripts", flush=True)


def _refresh(c, quiet):
    v = c.execute("select value from meta where key = 'version'").fetchone()
    if not v or v[0] != VERSION:
        upgrade(c, quiet)
    known = {p: (m, s) for p, m, s in c.execute("select path, mtime, size from files")}
    n = rows = 0
    for tool, p in transcripts():
        try:
            st = os.stat(p)
        except OSError:
            continue
        if known.get(p) == (st.st_mtime, st.st_size):
            continue
        try:
            new = list({"claude": claude_rows, "codex": codex_rows, "codex-history": codex_history_rows}[tool](p))
        except OSError:
            continue
        c.execute("delete from chats where path=?", (p,))  # transcripts only grow; re-read the whole file
        c.executemany("insert into chats values (?,?,?,?,?,?,?)", new)
        c.execute("insert or replace into files values (?,?,?)", (p, st.st_mtime, st.st_size))
        n += 1
        rows += len(new)
        if n % 200 == 0:
            c.commit()
            if not quiet:
                print(f"{n} files, {rows} messages", flush=True)
    if n or not c.execute("select 1 from meta where key = 'n:chats'").fetchone():
        c.execute("insert or replace into meta values ('n:chats', (select count(*) from chats_docsize))")
    c.commit()
    return n, rows


if __name__ == "__main__":
    if "--refresh" in sys.argv:
        t = time.time()
        got = refresh(quiet=False)
        if got is None:
            print("chats: another refresh is running")
        else:
            print(f"chats: indexed {got[0]} changed transcripts, {got[1]} messages, {time.time() - t:.0f}s")
    else:
        sys.exit(__doc__)
