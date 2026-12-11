from jira_lib import *
import requests
t = AUTH[1]
print("token : préfixe", t[:5], "| longueur", len(t), "| espaces autour:", t != t.strip(),
      "| guillemets:", t[0] in "\"'")
cid = requests.get(BASE + "/_edge/tenant_info", timeout=20).json().get("cloudId")
print("cloudId :", cid)
r = requests.get(f"https://api.atlassian.com/ex/jira/{cid}/rest/api/3/myself", auth=AUTH, timeout=30)
print("passerelle api.atlassian.com :", r.status_code, r.text[:150])
