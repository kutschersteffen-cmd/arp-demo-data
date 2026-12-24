"""Copies whole runs, exactly as ARP stored them, from one ARP database into another that was loaded from the same package.

    python copy_runs.py <source dsn> <target dsn> <run_id>... [--theme <taxonomy_id>]... [--document <doc_id>]... [--move <old path>=<new path>]

Only adds rows: a row whose key the target has already is an error, except the shared rows a run points to (schemas, field
definitions, passages), which are kept as the target has them. Needs `psql`. Both databases must stem from the same
package, so that the numbers ARP gave the new rows are free in the target.
"""

import argparse
import subprocess

RUNS = "run_id in ({runs})"
OBSERVED = "observation_id in (select id from field_observations where run_id in ({runs}))"
CALLS = "call_id in (select call_id from model_calls where run_id in ({runs}))"
PASSAGES = f"chunk_id in (select chunk_id from model_call_chunks where {CALLS})"
SCHEMAS = ("schema_id in (select s from runs, unnest(array[params->>'schema_id', params->>'extraction_schema_id']) s "
           "where run_id in ({runs}))")
FIELDS = (f"(field_id in (select field_id from data_schema_fields where {SCHEMAS}) "
          "or field_id in (select field_id from field_observations where run_id in ({runs})))")
THEME = "taxonomy_id in ({themes})"
NEW_DOCS = "doc_id in ({documents})"  # documents the target lacks: with their whole search index
SHARED = {"fields", "field_definitions", "data_schemas", "data_schema_fields", "document_sections", "document_chunks"}
TABLES = [  # parents first
    ("fields", FIELDS), ("field_definitions", FIELDS), ("data_schemas", SCHEMAS), ("data_schema_fields", SCHEMAS),
    ("app_documents", "split_part(doc_key, ':', 1) in ({themes})"),
    ("theme_graphs", THEME), ("theme_graph_nodes", THEME), ("theme_graph_edges", THEME),
    ("documents", NEW_DOCS),
    ("runs", RUNS), ("run_companies", RUNS), ("run_inputs", RUNS), ("run_log", RUNS), ("run_attempts", RUNS), ("jobs", RUNS),
    ("run_results", RUNS), ("run_traces", RUNS), ("stage_events", RUNS),
    ("field_observations", RUNS), ("value_citations", OBSERVED), ("review_items", RUNS),
    ("review_item_observations", OBSERVED), ("company_facts", OBSERVED), ("company_theme_exposures", RUNS),
    ("document_sections", f"section_id in (select section_id from document_chunks where {PASSAGES} or {NEW_DOCS})"),
    ("document_chunks", f"({PASSAGES} or {NEW_DOCS})"),
    ("chunk_embeddings", f"chunk_id in (select chunk_id from document_chunks where {NEW_DOCS})"), ("document_index_state", NEW_DOCS),
    ("model_calls", RUNS), ("model_call_chunks", CALLS),
]


def psql(dsn: str, sql: str, data: str | None = None) -> str:
    done = subprocess.run(["psql", dsn, "-Atq", "-v", "ON_ERROR_STOP=1", "-c", sql], input=data, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"{sql[:120]}: {done.stderr.strip()}")
    return done.stdout


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source")
    ap.add_argument("target")
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--theme", action="append", default=[])
    ap.add_argument("--document", action="append", default=[])
    ap.add_argument("--move", default="")
    args = ap.parse_args()
    quoted = {"runs": ",".join(f"'{r}'" for r in args.runs), "themes": ",".join(f"'{t}'" for t in args.theme) or "''",
              "documents": ",".join(f"'{d}'" for d in args.document) or "''"}
    script = ["begin;"]
    for table, where in TABLES:
        cols = psql(args.source, f"select string_agg(quote_ident(column_name), ',' order by ordinal_position) from information_schema.columns "
                                 f"where table_schema = 'public' and table_name = '{table}' and is_generated = 'NEVER'").strip()
        rows = psql(args.source, f"copy (select {cols} from {table} where {where.format(**quoted)}) to stdout")
        if args.move:
            old, new = args.move.split("=")
            rows = rows.replace(old, new)
        print(f"{table}: {rows.count(chr(10))}")
        conflict = " on conflict do nothing" if table in SHARED else ""
        script += [f"create temp table t_{table} on commit drop as select {cols} from {table} limit 0;",
                   f"copy t_{table} ({cols}) from stdin;", rows + "\\.",
                   f"insert into {table} ({cols}) overriding system value select * from t_{table}{conflict};"]
    for table, column in (line.split("|") for line in psql(args.target,
            "select table_name, column_name from information_schema.columns where table_schema = 'public' and is_identity = 'YES' "
            "or column_default like 'nextval%' and table_schema = 'public'").splitlines()):
        script.append(f"select setval(pg_get_serial_sequence('{table}', '{column}'), greatest((select max({column}) from {table}), 1));")
    script.append("commit;")
    done = subprocess.run(["psql", args.target, "-q", "-v", "ON_ERROR_STOP=1"], input="\n".join(script), capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stderr)


if __name__ == "__main__":
    main()
