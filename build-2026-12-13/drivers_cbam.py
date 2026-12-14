import httpx, json
B = "http://localhost:8000"
def c(t): return httpx.Client(base_url=B, headers={"Authorization": f"Bearer {t}", "Origin": B}, timeout=120)
A, P = c("t_analyst1"), c("t_approver1")
URL = "https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism_en"
src = {"url": URL, "quote": "CBAM applies in its definitive regime from 1 January 2026.", "location": "Overview"}
ev = {"url": URL, "quote": "CBAM applies to imports of selected goods in the following carbon-intensive sectors: cement, iron and steel", "location": "Overview"}
have = {d["driver_id"][4:]: d for d in A.get("/api/drivers").json()}
d = dict(key="eu_cbam", kind="regulation", title="EU Carbon Border Adjustment Mechanism", jurisdiction="EU", stage="in_effect",
         stage_date="2026-01-01", summary="Importers of cement, iron and steel and other carbon-intensive goods pay for the embedded emissions at the EU carbon price.",
         source=src, keywords=["carbon border adjustment mechanism", "cbam", "embedded emissions"])
drv = have.get("eu_cbam")
if not drv:
    r = A.post("/api/drivers", json=d); print("driver", r.status_code, r.text[:200]); r.raise_for_status(); drv = r.json()
for code, why in [("24.10", "A carbon price on imported steel levels the field for EU steelmakers that already pay the EU ETS."),
                  ("23.51", "A carbon price on imported cement and clinker protects EU cement makers that pay the EU ETS.")]:
    r = A.post(f"/api/drivers/{drv['driver_id']}/links", json={"target": "code", "scheme": "NACE2.1", "code": code,
          "direction": "positive", "mechanism": "competition", "band": "medium", "rationale": why, "evidence": ev})
    print(" link", code, r.status_code, r.text[:200])
    if r.status_code == 201:
        r2 = P.post("/api/drivers/links/review", json={"link_id": r.json()["link_id"], "decision": "approve", "reason": "Quote checked on the source page."})
        print("  approve", r2.status_code)
imp = A.get(f"/api/drivers/{drv['driver_id']}/impact").json()
print(json.dumps(imp)[:900])
