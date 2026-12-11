import base64, json
from jira_lib import *
me = jira("GET", "/rest/api/3/myself").json()
p = xray_token().split(".")[1]
p += "=" * (-len(p) % 4)
acc = json.loads(base64.urlsafe_b64decode(p))["accountId"]
print("compte de la clé Xray == compte du token Jira :", acc == me["accountId"])
u = jira("GET", f"/rest/api/3/user?accountId={acc}").json()
print("utilisateur de la clé Xray :", u.get("displayName"), "| actif:", u.get("active"))
print("types visibles Xray dans le projet RSV : voir RSV settings")
