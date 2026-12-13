"""Demo data: theme graph for the ratified electrolyser taxonomy v1 (graph started read-only data, STRATA pilot edges
imported and approved), then exposures from the electrolyser theme run. Writes past require_writable on purpose."""
import json, sys
from arp.runtime.container import wire
wire()
from arp.config import get_settings
from arp.domains.rd_lab import theme_graph as tg, theme_graph_io as tio, theme_graph_review as tr
from arp.domains.rd_lab import public as rd_lab
from arp.storage.factories import get_taxonomy_store, get_run_store
from arp.research.theme_exposures import sync_after_graph_init
noop = lambda t: None
tg.require_writable = noop; tio.require_writable = noop; tr.require_writable = noop
from arp.domains.rd_lab.theme_graph_models import ReviewIn
tid, ver = sys.argv[1], int(sys.argv[2])
tax = rd_lab.load_taxonomy(get_taxonomy_store(), tid, ver)
print(tg.init_graph(tax, "approver1"))
if len(sys.argv) > 3:
    print(tio.import_json(tax, json.load(open(sys.argv[3])), created_by="strata-pilot"))
    for item in tr.review_queue(tax):
        tr.review_item(tax, ReviewIn(item_id=item.item_id, decision="approve", reason="Checked against the cited page (STRATA pilot curation)."), "approver1")
print("synced runs", sync_after_graph_init(get_run_store(), tid, ver))
