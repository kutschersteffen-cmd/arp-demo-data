import httpx, json
B = "http://localhost:8000"; BASE = "/api/transition-projects/climate_transition"
def c(t): return httpx.Client(base_url=B, headers={"Authorization": f"Bearer {t}", "Origin": B}, timeout=300)
A, P, P2 = c("t_analyst1"), c("t_approver1"), c("t_approver2")
YN = {"type": "yes_no"}
def grp(i, w, *ids): return {"id": i, "name": i.capitalize(), "weight": w, "indicators": [{"id": x, "rule": YN} for x in ids]}
sc = {"groups": [grp("ambition", 30, "tp_a_headline_1", "tp_a_ambition_3", "tp_a_coverage_7"),
                 grp("governance", 30, "tp_a_accountability_21", "tp_a_incentives_26", "tp_a_management_33"),
                 grp("delivery", 40, "tp_a_progress_66", "tp_a_progress_72", "tp_a_capex_75", "tp_a_emissions_61")]}
r = A.post(BASE + "/scorecards/preview", json={"scorecard": sc}); print("preview", r.status_code, r.text[:600])
if P.get(BASE + "/scorecards").json():
    print("have", json.dumps(P.get(BASE + "/scorecards").json())[:300]); raise SystemExit
r = A.post(BASE + "/scorecards", json={"name": "Transition plan credibility", "scorecard": sc}); print(r.status_code, r.text[:300]); r.raise_for_status()
sid = r.json()["id"]
print("ratify", P.post(f"{BASE}/scorecards/{sid}/versions/1/ratify").status_code)
r = A.post(BASE + "/assessments", json={}); print("assess", r.status_code, r.text[:600])
