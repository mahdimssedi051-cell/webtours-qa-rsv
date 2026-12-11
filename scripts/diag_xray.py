from jira_lib import *
import requests
h = {"Authorization": f"Bearer {xray_token()}"}
for nom, q in [("lecture", '{ getTests(limit:1){ total } }'),
               ("création", 'mutation { createTest(testType:{name:"Manual"}, jira:{fields:{summary:"essai", project:{key:"%s"}}}) { test { issueId } } }' % KEY)]:
    r = requests.post(f"{XBASE}/api/v2/graphql", json={"query": q}, headers=h, timeout=60)
    print(nom, r.status_code, r.text[:500])
