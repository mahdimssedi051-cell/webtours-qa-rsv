from jira_lib import *
r = jira("GET", "/rest/plugins/1.0/?os_authType=basic")
print("plugins UPM :", r.status_code)
r = jira("GET", "/rest/atlassian-connect/1/addons/com.xpandit.plugins.xray")
print("addon Xray :", r.status_code, r.text[:400])
