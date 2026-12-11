import base64, json
from jira_lib import *
tok = xray_token()
p = tok.split(".")[1]
p += "=" * (-len(p) % 4)
d = json.loads(base64.urlsafe_b64decode(p))
d.pop("sub", None)
print({k: v for k, v in d.items()})
print("clientKey de ce site :", jira("GET", "/rest/atlassian-connect/1/addons/com.xpandit.plugins.xray").json().get("license", {}).get("entitlementId"))
print("cloudId du site : 9b394693-2464-4c5b-a339-248c0c934317")
