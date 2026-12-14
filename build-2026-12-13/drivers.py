import httpx, json
B = "http://localhost:8000"
def c(t): return httpx.Client(base_url=B, headers={"Authorization": f"Bearer {t}", "Origin": B}, timeout=120)
A, P = c("t_analyst1"), c("t_approver1")
TAX = ("tax_electrolyser_makers", 1)
g = A.get(f"/api/theme-graph/{TAX[0]}/{TAX[1]}").json()
node = {n["name"]: n["node_id"] for n in g["nodes"]}
NZIA = "https://single-market-economy.ec.europa.eu/industry/sustainability/net-zero-industry-act_en"
CRMA = "https://single-market-economy.ec.europa.eu/sectors/raw-materials/areas-specific-interest/critical-raw-materials/critical-raw-materials-act_en"
IRS = "https://www.irs.gov/credits-deductions/clean-hydrogen-production-credit"
drivers = [
  dict(key="eu_nzia", kind="regulation", title="EU Net-Zero Industry Act", jurisdiction="EU", stage="in_effect",
       summary="Sets a goal for EU net-zero manufacturing capacity of at least 40% of annual deployment needs by 2030; electrolysers are in scope.",
       source={"url": NZIA, "quote": "Hydrogen technologies, including electrolysers and fuel cells", "location": "Scope section"},
       keywords=["net-zero industry act", "nzia", "net-zero technologies"],
       links=[("Electrolyser manufacturing", "positive", "demand", "medium",
               "Electrolysers are named net-zero technologies; the 40% EU manufacturing goal favours EU electrolyser makers.", True)]),
  dict(key="eu_crma", kind="regulation", title="EU Critical Raw Materials Act", jurisdiction="EU", stage="in_effect",
       summary="2030 benchmarks for EU extraction, processing and recycling of strategic raw materials, and a cap on dependence on one third country.",
       source={"url": CRMA, "quote": "no more than 65% of the EU’s annual consumption from a single third country", "location": "Benchmarks for 2030"},
       keywords=["critical raw materials act", "crma", "strategic raw materials"],
       links=[("Platinum", "positive", "supply", "weak",
               "Diversified platinum-group supply lowers the supply risk for PEM electrolysers.", True),
              ("Iridium", "positive", "supply", "medium",
               "Iridium is the scarcest PEM input; a cap on single-country dependence eases stack supply.", False)]),
  dict(key="us_clean_h2_credit", kind="policy", title="US clean hydrogen production credit", jurisdiction="US", stage="in_effect",
       summary="Production credit per kilogram of qualified clean hydrogen from the Inflation Reduction Act of 2022.",
       source={"url": IRS, "quote": "provides a production credit for each kilogram of qualified clean hydrogen produced", "location": "Overview"},
       keywords=["clean hydrogen production credit", "45v", "inflation reduction act"],
       links=[("Green hydrogen production", "positive", "subsidy", "strong",
               "A per-kilogram credit lowers the cost of electrolytic hydrogen and pulls electrolyser orders upstream.", True)]),
]
have = {d["key"]: d for d in A.get("/api/drivers").json()}
for d in drivers:
    links = d.pop("links")
    if d["key"] in have:
        drv = have[d["key"]]
    else:
        r = A.post("/api/drivers", json=d); print(d["key"], r.status_code, r.text[:200]); r.raise_for_status(); drv = r.json()
    for name, direction, mech, band, why, approve in links:
        r = A.post(f"/api/drivers/{drv['driver_id']}/links", json={"target": "node", "taxonomy_id": TAX[0], "version": TAX[1],
              "node_id": node[name], "direction": direction, "mechanism": mech, "band": band, "rationale": why,
              "evidence": d["source"]})
        print(" link", name, r.status_code, r.text[:200])
        if r.status_code == 201 and approve:
            r2 = P.post("/api/drivers/links/review", json={"link_id": r.json()["link_id"], "decision": "approve", "reason": "Quote checked on the source page."})
            print("  approve", r2.status_code, r2.text[:120])
for d in A.get("/api/drivers").json():
    imp = A.get(f"/api/drivers/{d['driver_id']}/impact").json()
    print(d["key"], json.dumps(imp)[:500])
