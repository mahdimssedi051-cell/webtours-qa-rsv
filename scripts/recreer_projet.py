import time
from jira_lib import *

me = jira("GET", "/rest/api/3/myself").json()
p = jira("GET", f"/rest/api/3/project/{KEY}")
if p.ok and p.json().get("style") == "next-gen":
    r = jira("DELETE", f"/rest/api/3/project/{KEY}")
    print("suppression RSV (team-managed) :", r.status_code)
    time.sleep(3)
    for _ in range(10):  # la clé reste réservée (corbeille) -> purge
        jira("POST", f"/rest/api/3/project/{KEY}/delete") if False else None
        break
p = jira("GET", f"/rest/api/3/project/{KEY}")
if not p.ok:
    body = {"key": KEY, "name": "RSV - WebTours QA", "projectTypeKey": "software",
            "projectTemplateKey": "com.pyxis.greenhopper.jira:gh-scrum-template",
            "leadAccountId": me["accountId"], "description": "Tests WebTours : RSVA, RSVF, RSVI",
            "assigneeType": "PROJECT_LEAD"}
    r = jira("POST", "/rest/api/3/project", json=body)
    print("création RSV (company-managed) :", r.status_code, r.text[:300])
p = jira("GET", f"/rest/api/3/project/{KEY}").json()
print("style:", p.get("style"), "id:", p.get("id"))

# schéma de types de ticket du projet
pid = p["id"]
s = jira("GET", f"/rest/api/3/issuetypescheme/project?projectId={pid}").json()
sch = s["values"][0]["issueTypeScheme"]
print("schéma :", sch["id"], sch["name"])
tous = {t["name"]: t["id"] for t in jira("GET", "/rest/api/3/issuetype").json()}
voulus = ["Test", "Test Plan", "Test Execution", "Test Set", "Precondition"]
ajout = [tous[n] for n in voulus if n in tous]
r = jira("PUT", f"/rest/api/3/issuetypescheme/{sch['id']}/issuetype", json={"issueTypeIds": ajout})
print("ajout types Xray :", r.status_code, r.text[:200])
t = jira("GET", f"/rest/api/3/issuetype/project?projectId={pid}").json()
print("Types du projet :", [x["name"] for x in t])
