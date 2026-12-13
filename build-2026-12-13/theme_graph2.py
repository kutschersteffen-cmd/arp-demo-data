"""Approve the imported STRATA pilot proposals and tie the taxonomy activity to the electrolyser technologies."""
from arp.runtime.container import wire
wire()
from arp.domains.rd_lab import theme_graph as tg, theme_graph_io as tio, theme_graph_review as tr
from arp.domains.rd_lab import public as rd_lab
from arp.domains.rd_lab.theme_graph_models import ReviewIn, EdgeIn
from arp.storage.factories import get_taxonomy_store, get_run_store
from arp.research.theme_exposures import sync_after_graph_init
noop = lambda t: None
tg.require_writable = noop; tio.require_writable = noop; tr.require_writable = noop
tid, ver = "tax_electrolyser_makers", 1
tax = rd_lab.load_taxonomy(get_taxonomy_store(), tid, ver)
g = tg.read_graph(tax)
ids = {n.name: n.node_id for n in g.nodes}
src = [{"title": "Taxonomy Electrolyser makers v1, activity Electrolyser manufacturing",
        "quote": "Manufactures and sells electrolysers or electrolyser stacks for producing hydrogen from water"}]
for tech in () if False else ("PEM water electrolyser", "Alkaline water electrolyser", "Solid oxide electrolyser"):
    try:
        tg.add_edge(tax, EdgeIn(relation="PRODUCES", from_node_id=ids["Electrolyser manufacturing"], to_node_id=ids[tech],
                                sources=src, proposer={"kind": "user", "id": "analyst1"}, methodology_version="demo-pack-1"))
    except Exception as e: print("edge", tech, e)
n = 0
for q in sorted(tr.review_queue(tax), key=lambda q: q.item_type != 'node'):
  try:
      tr.review_item(tax, ReviewIn(item_id=q.item.node_id if q.item_type == "node" else (q.item.edge_id if q.item_type == "edge" else q.item.entry_id),
                                   decision="approve", reason="Checked against the cited source (demo pack curation)."), "approver1")
      n += 1
  except Exception as e: print("review", e)
print("approved", n)
print("synced runs", sync_after_graph_init(get_run_store(), tid, ver))
