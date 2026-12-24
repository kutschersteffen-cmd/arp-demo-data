"""Adds copied runs to an unpacked package: the database dump, the run folders, the new documents and the stored parses
the runs read. Run `copy_runs.py` into a database restored from the package's db.sql first.

    python add_to_pack.py <unpacked demo-pack> <dsn of that database> <state root of the runs> <run_id>... [--document <path below data/documents>]...

The state root is the v2 checkout the runs worked in: its runs/, data/documents/ and backend/.document_store/ are read.
"""

import argparse
import hashlib
import json
import sqlite3
import subprocess
from pathlib import Path

COLUMNS = ("content_key, key_kind, parser_version, source_suffix, full_text, page_breaks, table_spans, parse_report, "
           "text_sha256, char_len, byte_size, created_at")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pack", type=Path)
    ap.add_argument("dsn")
    ap.add_argument("state", type=Path)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--document", action="append", default=[])
    args = ap.parse_args()
    folders = args.pack / "folders"
    manifest = json.loads((args.pack / "manifest.json").read_text())
    root = manifest["folders"]["runs_dir"].removesuffix("/runs")

    store = sqlite3.connect(f"file:{folders}/document_store_dir/content.db", uri=True)
    store.execute("attach ? as src", (f"file:{args.state}/backend/.document_store/content.db?mode=ro",))
    for run in args.runs:
        (folders / "runs_dir" / run).mkdir()
        for file in sorted((args.state / "runs" / run).iterdir()):
            (folders / "runs_dir" / run / file.name).write_text(file.read_text().replace(str(args.state), root))
            if file.name != "documents.json":
                continue
            for doc in json.loads(file.read_text()):
                key = (doc["content_key"], doc["parser_version"])
                if not store.execute("select 1 from parsed_content where content_key = ? and parser_version = ?", key).fetchone():
                    n = store.execute(f"insert into parsed_content ({COLUMNS}) select {COLUMNS} from src.parsed_content "
                                      "where content_key = ? and parser_version = ?", key).rowcount
                    print(f"{run}: {n} stored parse of {doc['doc_id']}")
    store.commit()
    store.close()

    for rel in args.document:
        raw = (args.state / "data" / "documents" / rel).read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        blob = folders / "blob_store_dir" / sha[:2] / sha
        blob.parent.mkdir(exist_ok=True)
        blob.write_bytes(raw)
        manifest["documents_from_blobs"][rel] = sha

    with (args.pack / "db.sql").open("w") as out:
        subprocess.run(["pg_dump", "--no-owner", "--no-privileges", "--format=plain", "--exclude-table=schema_migrations", args.dsn],
                       stdout=out, check=True)
    for table in manifest["counts"]:
        manifest["counts"][table] = int(subprocess.run(["psql", args.dsn, "-Atqc", f"select count(*) from {table}"],
                                                       capture_output=True, text=True, check=True).stdout)
    (args.pack / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(manifest["counts"])


if __name__ == "__main__":
    main()
