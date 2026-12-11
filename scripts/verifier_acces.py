# -*- coding: utf-8 -*-
from jira_lib import *

me = jira("GET", "/rest/api/3/myself")
print("Jira /myself :", me.status_code, me.json().get("displayName") if me.ok else me.text[:200])
p = jira("GET", f"/rest/api/3/project/{KEY}")
print("Projet", KEY, ":", p.status_code, p.json().get("name") if p.ok else p.text[:200])
if p.ok:
    c = jira("GET", f"/rest/api/3/issuetype/project?projectId={p.json()['id']}")
    print("Types de ticket :", [t["name"] for t in c.json()])
try:
    xray_token()
    print("Xray : authentification OK")
except Exception as e:
    print("Xray : ECHEC", str(e)[:200])
