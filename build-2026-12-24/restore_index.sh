#!/usr/bin/env bash
# Take back what the native runs did to the search index of reports the pack already had: they read them with the
# plain text reader. Usage: restore_index.sh <dsn of the fresh import> <dsn of the target>
# Kept: the passages a model call refers to, and the full index of documents that are new.
set -euo pipefail
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
psql "$1" -qc "\copy (select chunk_id from document_chunks) to '$work/chunks'"
psql "$1" -qc "\copy (select section_id from document_sections) to '$work/sections'"
psql "$1" -qc "\copy document_index_state to '$work/state'"
psql "$1" -qc "\copy (select doc_id, last_seen_at from documents) to '$work/docs'"
psql "$2" -v ON_ERROR_STOP=1 <<SQL
begin;
create temp table base_chunks (chunk_id varchar primary key);
create temp table base_sections (section_id varchar primary key);
create temp table base_state (like document_index_state);
create temp table base_docs (doc_id varchar primary key, last_seen_at timestamptz);
\copy base_chunks from '$work/chunks'
\copy base_sections from '$work/sections'
\copy base_state from '$work/state'
\copy base_docs from '$work/docs'
create temp table gone as select c.chunk_id from document_chunks c join base_docs using (doc_id)
  where not exists (select from base_chunks b where b.chunk_id = c.chunk_id)
    and not exists (select from model_call_chunks m where m.chunk_id = c.chunk_id);
delete from chunk_embeddings where chunk_id in (select chunk_id from gone);
delete from chunk_embeddings e using document_chunks c, base_docs d where c.chunk_id = e.chunk_id and c.doc_id = d.doc_id
  and not exists (select from base_chunks b where b.chunk_id = e.chunk_id);
delete from document_chunks where chunk_id in (select chunk_id from gone);
delete from document_sections s where not exists (select from base_sections b where b.section_id = s.section_id)
  and not exists (select from document_chunks c where c.section_id = s.section_id);
delete from document_index_state where doc_id in (select doc_id from base_state);
insert into document_index_state select * from base_state;
update documents d set last_seen_at = b.last_seen_at from base_docs b where b.doc_id = d.doc_id and b.last_seen_at <> d.last_seen_at;
commit;
SQL
