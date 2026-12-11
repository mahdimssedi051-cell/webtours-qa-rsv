import requests
from jira_lib import *
h = {"Authorization": f"Bearer {xray_token()}"}
r = requests.get(f"{XBASE}/api/v2/export/test?keys=RSV-1", headers=h, timeout=30)
print("export REST :", r.status_code, r.text[:150])
r = requests.post(f"{XBASE}/api/v2/import/execution", headers=h, json={"tests": []}, timeout=30)
print("import REST (vide) :", r.status_code, r.text[:200])
