from jira_lib import *
r = jira("GET", "/rest/api/3/project/search?maxResults=50")
for p in r.json().get("values", []):
    print(p["key"], "|", p["name"], "|", p.get("projectTypeKey"), "|", p.get("style"))
print("total :", r.json().get("total"))
