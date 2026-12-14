"""Seed decarbonisation levers for the 10 Climate transition companies (feasibility needs them).
Each lever is taken from the company's own report in the pack (page in the comment); statuses are the
analyst's reading of that text. PUT as analyst1, so they are saved as analyst inputs."""
import json, sys, urllib.request

API = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
H = {"Authorization": "Bearer t_analyst1", "Content-Type": "application/json"}

def L(name, status, region=None):
    return {"name": name, "status": status, **({"region": region} if region else {})}

COMPANIES = {
    # RWE annual report 2025 p.108
    "isin_DE0007037129": ("RWE AG", "Power & Utilities", "EU", [
        L("Lignite phase-out in Germany by 2030", "planned"),
        L("Amer hard-coal plant converted to biomass", "implemented"),
        L("Eemshaven biomass co-firing", "piloting"),
        L("Gas plants retrofitted for CCS or hydrogen", "planned")]),
    # E.ON p.95-96
    "isin_DE000ENAG999": ("E.ON SE", "Power & Utilities", "EU", [
        L("Replace gas-fired plant output with renewables", "planned"),
        L("Customers switched from gas to heat pumps and PV", "piloting")]),
    # Engie p.12, 17, 201
    "isin_FR0010208488": ("Engie SA", "Power & Utilities", "EU", [
        L("Coal exit in Europe (end 2025)", "implemented"),
        L("95 GW renewables and storage by 2030", "piloting")]),
    # NextEra 10-K p.41
    "isin_US65339F1012": ("NextEra Energy Inc", "Power & Utilities", "US", [
        L("Wind, solar and storage additions", "implemented")]),
    # Duke 10-K p.240
    "isin_US26441C2044": ("Duke Energy Corp", "Power & Utilities", "US", [
        L("Coal fleet retirement under the Carbon Plan", "planned")]),
    # BASF p.180-185
    "isin_DE000BASF111": ("BASF SE", "Chemicals", "EU", [
        L("Renewable electricity sourcing", "implemented"),
        L("Low-emission steam (heat pumps, e-boilers)", "planned")]),
    # Dow 10-K p.8, 34
    "isin_US2605571031": ("Dow Inc", "Chemicals", "US", [
        L("Fort Saskatchewan Path2Zero cracker", "planned"),
        L("Renewable power purchase agreements", "implemented")]),
    # Heidelberg Materials p.7, 13, 46
    "isin_DE0006047004": ("Heidelberg Materials AG", "Cement", "EU", [
        L("Brevik carbon capture and storage", "implemented"),
        L("Alternative fuels and clinker substitution", "implemented"),
        L("Padeswood carbon capture and storage", "planned")]),
    # thyssenkrupp p.113, 119
    "56f10004-19e9-4625-b3c0-e2b74d264e1a": ("thyssenkrupp AG", "Steel", "EU", [
        L("Hydrogen-ready direct reduction plant", "planned"),
        L("Switch to renewable electricity", "piloting"),
        L("Energy and process efficiency", "implemented")]),
    # Nucor 10-K p.15-16
    "isin_US6703461052": ("Nucor Corp", "Steel", "US", [
        L("Electric arc furnace steelmaking", "implemented"),
        L("CCS at the Convent DRI plant (with ExxonMobil)", "planned")]),
}

for ref, (company, sector, region, levers) in COMPANIES.items():
    body = {"company": company, "sector": sector, "region": region, "levers": levers}
    req = urllib.request.Request(f"{API}/api/transition-projects/climate_transition/companies/{ref}/inputs",
                                 data=json.dumps(body).encode(), headers=H, method="PUT")
    with urllib.request.urlopen(req) as r:
        print(r.status, company, len(levers), "levers")
