from jira_lib import *
me = jira("GET", "/rest/api/3/myself").json()
body = {
    "key": KEY, "name": "RSV - WebTours QA",
    "projectTypeKey": "software",
    "projectTemplateKey": "com.pyxis.greenhopper.jira:gh-simplified-agility-scrum",
    "leadAccountId": me["accountId"],
    "description": "Tests WebTours : modules RSVA, RSVF, RSVI",
    "assigneeType": "PROJECT_LEAD",
}
r = jira("POST", "/rest/api/3/project", json=body)
print(r.status_code, r.text[:400])
p = jira("GET", f"/rest/api/3/project/{KEY}")
if p.ok:
    t = jira("GET", f"/rest/api/3/issuetype/project?projectId={p.json()['id']}").json()
    print("Types :", [x["name"] for x in t], "| style:", p.json().get("style"))
