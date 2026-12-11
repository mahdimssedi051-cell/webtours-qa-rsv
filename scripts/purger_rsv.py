import time
from jira_lib import *
r = jira("POST", f"/rest/api/3/project/{KEY}/restore")
print("restauration :", r.status_code, r.text[:150])
r = jira("DELETE", f"/rest/api/3/project/{KEY}?enableUndo=false")
print("suppression définitive :", r.status_code, r.text[:150])
time.sleep(3)
print("existe encore :", jira("GET", f"/rest/api/3/project/{KEY}").status_code)
