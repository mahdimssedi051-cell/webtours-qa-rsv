from jira_lib import *
f = jira("POST", "/rest/api/3/filter", json={
    "name": "RSV - Testing Board",
    "jql": f'project = {KEY} AND issuetype in (Test, "Test Plan", "Test Execution", Bug) ORDER BY Rank ASC',
    "description": "Tests, plan, exécution et bugs WebTours"})
print("filtre :", f.status_code, f.text[:200])
fid = f.json()["id"]
# le filtre doit être partagé avec le projet pour créer le board
jira("POST", f"/rest/api/3/filter/{fid}/permission", json={"type": "project", "projectId": jira("GET", f"/rest/api/3/project/{KEY}").json()["id"]})
b = jira("POST", "/rest/agile/1.0/board", json={"name": "Testing Board", "type": "kanban", "filterId": int(fid)})
print("board :", b.status_code, b.text[:300])
if b.ok:
    print("URL :", f"{BASE}/jira/software/projects/{KEY}/boards/{b.json()['id']}")
