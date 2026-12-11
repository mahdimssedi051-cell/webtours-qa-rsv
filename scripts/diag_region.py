import os, requests
from jira_lib import *
for b in ["https://xray.cloud.getxray.app", "https://eu.xray.cloud.getxray.app", "https://au.xray.cloud.getxray.app"]:
    a = requests.post(b + "/api/v2/authenticate", json={"client_id": os.environ["XRAY_CLIENT_ID"], "client_secret": os.environ["XRAY_CLIENT_SECRET"]}, timeout=30)
    if not a.ok:
        print(b, "auth", a.status_code); continue
    r = requests.post(b + "/api/v2/graphql", json={"query": "{ getTests(limit:1){ total } }"}, headers={"Authorization": "Bearer " + a.json()}, timeout=60)
    print(b, "auth OK | graphql", r.status_code, r.text[:200])
