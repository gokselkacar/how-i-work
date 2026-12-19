"""Run the long-table example offline. Uses a temporary profile, file and index."""
import json
import os
import tempfile
from contextlib import closing
from pathlib import Path

DATED_ROW = r"^\| 20\d\d-\d\d-\d\d \|"


def sample():
    rows = [f"| 2026-03-{i % 28 + 1:02d} | Routine decision {i} about packing, labels and the weekly order. | note {i} |"
            for i in range(150)]
    rows.append("| 2026-04-30 | Samovar rentals stop for the winter. | the last row |")
    table = "# Decisions\n\n| Date | Decision | Note |\n|---|---|---|\n" + "\n".join(rows) + "\n"
    return rows, table


def main():
    with tempfile.TemporaryDirectory(prefix="decision-search-demo-") as temp:
        folder = Path(temp)
        os.environ.update(AGENT_RECALL_PROFILES=temp, AGENT_RECALL_CACHE=str(folder / "cache"),
                          AGENT_RECALL_EMBED_MODEL="off")
        import recall  # Read the isolated settings only after setting up this process.

        rows, table = sample()
        log = folder / "decisions.md"
        log.write_text(table, encoding="utf-8")
        profile = {"name": "demo", "include_global": False, "include_repo": False,
                   "files": [{"source": "tracker", "path": str(log)}]}
        query = "samovar rentals"
        print(f'Search for "{query}" in {len(rows)} invented decisions.')
        for heading in ("Without the row rule", "With the row rule"):
            (folder / "demo.json").write_text(json.dumps(profile), encoding="utf-8")
            config = recall.load_profile("demo", cwd=temp)
            with closing(recall.connect(config)) as db:
                if recall.refresh(db, config) is None:
                    raise SystemExit("Could not refresh the test index.")
                stored = {line for (chunk,) in db.execute("select text from docs") for line in chunk.splitlines()}
                complete = sum(row in stored for row in rows)
                hits = recall.ranked(db, recall.query_terms(query.split()), [], [], mode="recall", query=query)
            result = f"line {hits[0][2]}" if hits else "no match"
            print(f"{heading} | {complete}/{len(rows)} complete rows | {result}")
            profile["decision_row"] = DATED_ROW  # The file and the database stay in place.

        if complete != len(rows) or not hits or hits[0][5] != rows[-1] or hits[0][2] != len(table.splitlines()):
            raise SystemExit("The index lost part of the table or returned the wrong line.")
        print(hits[0][5])


if __name__ == "__main__":
    main()
