"""Re-cut the stored document index of every indexed registry document: drop its chunks and sections, cut again.
Vectors stay in chunk_embeddings (keyed by chunk id) and are reused for the same spans."""
from arp.config import get_settings
from arp.retrieval.index import _registry_rows, _load, index_documents, IndexCounts
from arp.db.session import require_dsn
from arp.cli.documents import _document_content_store
import psycopg
s = get_settings(); dsn = require_dsn(s); store = _document_content_store()
conn = psycopg.connect(dsn.replace("postgresql+psycopg", "postgresql"), autocommit=True)
indexed = {r[0] for r in conn.execute("select distinct doc_id from document_chunks")}
docs = []
for row in _registry_rows(dsn, None):
    if row.doc_id in indexed:
        doc = _load(row, store)
        assert doc is not None, row.doc_id
        docs.append(doc)
print("docs", len(docs))
with conn.transaction():
    keys = [r[0] for r in conn.execute("select distinct content_key from document_chunks")]
    print("chunks deleted", conn.execute("delete from document_chunks").rowcount)
    print("sections deleted", conn.execute("delete from document_sections").rowcount)
total = IndexCounts()
for doc in docs:
    c = index_documents([doc], s, embed=True)
    print(doc.doc_id, c.summary(), "reused", c.vectors_reused, "embedded", c.vectors_embedded, flush=True)
    total.add(c)
print("TOTAL", total.summary(), "reused", total.vectors_reused, "embedded", total.vectors_embedded)
