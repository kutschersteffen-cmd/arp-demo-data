import json, sys, httpx
B = "http://localhost:8000"
def c(tok): return httpx.Client(base_url=B, headers={"Authorization": f"Bearer {tok}", "Origin": B}, timeout=120)
A, P = c("t_analyst1"), c("t_approver1")
YN = {"type": "yes_no"}
def m(f, w=1, rule=YN): return {"field_id": f, "weight": w, "missing_policy": "reweight", "rule": rule}
def th(i, n, *ms, w=100, combine="weighted"): return {"id": i, "name": n, "weight": w, "combine": combine, "metrics": list(ms)}
def pi(i, n, w, *ts): return {"id": i, "name": n, "weight": w, "combine": "weighted", "themes": list(ts)}
defn = {
  "pillars": [
    pi("ambition", "Ambition", 35,
       th("targets", "Net-zero targets", m("tp_a_headline_1", 2), m("tp_a_ambition_3"), m("tp_a_ambition_4"), w=60),
       th("scope", "Scope coverage", m("tp_a_coverage_7"), m("tp_a_coverage_8"), m("tp_a_pathway_11"), w=40)),
    pi("governance", "Governance", 30,
       th("accountability", "Board accountability", m("tp_a_accountability_21", 2), m("tp_a_incentives_26"), w=50),
       th("management", "Management and planning", m("tp_a_management_33"), m("tp_a_management_34"), m("tp_a_planning_42"), w=50)),
    pi("delivery", "Delivery", 35,
       th("progress", "Progress against targets", m("tp_a_progress_66", 2), m("tp_a_progress_72"), m("tp_a_emissions_61"), w=60, combine="weakest"),
       th("capital", "Capital alignment", m("tp_a_capex_75"), m("tp_a_production_39"), m("tp_a_production_40"), w=40)),
  ],
  "rules": [
    {"type": "cap", "field_id": "tc_new_unabated_coal", "op": "=", "value": True, "at_most": "BB"},
    {"type": "notch", "field_id": "tp_a_progress_66", "op": "=", "value": False, "bands": 1},
  ],
  "rating_scale": "7_band", "provisional_below": 50,
}
name = "Transition plan quality"
have = [r for r in P.get("/api/ratings").json() if r.get("name") == name]
if have:
    print("exists", have[0]); sys.exit(0)
r = A.post("/api/ratings", json={"name": name, "definition": defn}); print(r.status_code, r.text[:400]); r.raise_for_status()
rid = r.json()["scorecard_id"]; d = P.get(f"/api/ratings/{rid}").json(); print(json.dumps(d)[:800])
