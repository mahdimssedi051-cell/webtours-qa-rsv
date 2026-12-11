# -*- coding: utf-8 -*-
"""Crée dans RSV : 24 tests (étapes + dossiers), liens US/bugs, Test Plan, Test Execution (résultats réels)."""
import json
import re
import xml.etree.ElementTree as ET
from jira_lib import *
import generer_xray as G   # réutilise la liste T des 24 tests

cles = json.loads((ROOT / "xray" / "cles_jira.json").read_text(encoding="utf-8"))
PRIO = {"Critical": "Highest", "High": "High", "Medium": "Medium", "Low": "Low"}
TITRE_MOD = G.MOD
TITRE_TYP = G.TYP


def q(s):  # chaîne GraphQL
    return json.dumps(s, ensure_ascii=False)


# ---- résultats réels (junit) -------------------------------------------------
res = {}
for tc in ET.parse(ROOT / "reports" / "junit.xml").getroot().iter("testcase"):
    m = re.match(r"test_(rs\w+?)_(ft|et|bt|pt)_(\d\d)", tc.get("name"))
    tid = f"{m.group(1)}-{m.group(2)}-{m.group(3)}".upper()
    f = tc.find("failure")
    res[tid] = ("FAILED", (f.get("message") or "")[:600]) if f is not None else ("PASSED", "")
assert len(res) == 24, len(res)

# ---- 1. tests ----------------------------------------------------------------
tests = {}
for tid, titre, prio, steps, bug in G.T:
    mod, typ = tid.split("-")[0], tid.split("-")[1]
    summary = f"{tid} - {titre}"
    ex = jira("POST", "/rest/api/3/search/jql", json={"jql": f'project={KEY} AND issuetype=Test AND summary ~ "{tid}"', "fields": ["summary"]}).json().get("issues", [])
    ex = [i for i in ex if i["fields"]["summary"] == summary]
    if ex:
        tests[tid] = {"key": ex[0]["key"], "id": ex[0]["id"]}
        continue
    st = ",".join('{action:%s, data:%s, result:%s}' % (q(a), q(d), q(e)) for a, d, e in steps)
    desc = f"Module : {TITRE_MOD[mod]}\\nType : {TITRE_TYP[typ]}\\nUser story : {cles['stories'][G.US[mod]]}" + (f"\\nBug associé : {cles['bugs'][bug]}" if bug else "")
    fields = '{summary:%s, project:{key:%s}, priority:{name:%s}, labels:%s, description:%s}' % (
        q(summary), q(KEY), q(PRIO[prio]), q(["WebTours", mod, typ]), q(desc.replace("\\n", "\n")))
    d = xray_graphql('''mutation { createTest(testType:{name:"Manual"}, steps:[%s],
        folderPath:%s, jira:{fields:%s}) { test { issueId jira(fields:["key"]) } warnings } }'''
        % (st, q(f"/WebTours/{TITRE_MOD[mod]}/{TITRE_TYP[typ]}"), fields))
    t = d["createTest"]["test"]
    tests[tid] = {"key": t["jira"]["key"], "id": t["issueId"]}
    print("test", tid, "->", tests[tid]["key"])

# ---- 2. liens test -> user story, bug -> test ---------------------------------
lt = {l["name"]: l for l in jira("GET", "/rest/api/3/issueLinkType").json()["issueLinkTypes"]}
print("types de lien :", list(lt))
ltest = "Test" if "Test" in lt else None
lbug = "Blocks" if "Blocks" in lt else list(lt)[0]


def lier(type_, inward, outward):
    r = jira("POST", "/rest/api/3/issueLink", json={"type": {"name": type_}, "inwardIssue": {"key": inward}, "outwardIssue": {"key": outward}})
    return r.status_code


for tid, titre, prio, steps, bug in G.T:
    mod = tid.split("-")[0]
    if ltest:
        lier(ltest, cles["stories"][G.US[mod]], tests[tid]["key"])   # story "is tested by" test
    if bug:
        # le bug est lié au test ; type "Relates" si disponible
        lier("Relates" if "Relates" in lt else lbug, cles["bugs"][bug], tests[tid]["key"])
print("liens créés")

ids = [tests[t]["id"] for t in tests]

# ---- 3. Test Plan et Test Execution ------------------------------------------
d = xray_graphql('''mutation { createTestPlan(testIssueIds:%s, jira:{fields:{summary:"Plan de test WebTours - Sprint 1", project:{key:%s}, labels:["WebTours"]}}) { testPlan { issueId jira(fields:["key"]) } } }''' % (q(ids), q(KEY)))
plan = d["createTestPlan"]["testPlan"]
d = xray_graphql('''mutation { createTestExecution(testIssueIds:%s, testEnvironments:["Local"], jira:{fields:{summary:"Exécution WebTours - Campagne 1", project:{key:%s}, labels:["WebTours"]}}) { testExecution { issueId jira(fields:["key"]) } } }''' % (q(ids), q(KEY)))
ex = d["createTestExecution"]["testExecution"]
xray_graphql('''mutation { addTestExecutionsToTestPlan(issueId:%s, testExecIssueIds:[%s]) { addedTestExecutions } }''' % (q(plan["issueId"]), q(ex["issueId"])))
print("Test Plan :", plan["jira"]["key"], "| Test Execution :", ex["jira"]["key"])

# ---- 4. statuts réels + détails ----------------------------------------------
runs = xray_graphql('''{ getTestExecution(issueId:%s) { testRuns(limit:100) { results { id test { issueId } } } } }''' % q(ex["issueId"]))["getTestExecution"]["testRuns"]["results"]
par_issue = {t["id"]: tid for tid, t in tests.items()}
bug_de = {tid: bug for tid, _, _, _, bug in G.T}
nb = {"PASSED": 0, "FAILED": 0}
for run in runs:
    tid = par_issue[run["test"]["issueId"]]
    statut, msg = res[tid]
    xray_graphql('''mutation { updateTestRunStatus(id:%s, status:%s) }''' % (q(run["id"]), q(statut)))
    comment = "Résultat automatisé (pytest) : " + statut + (f"\n{msg}" if msg else "")
    xray_graphql('''mutation { updateTestRunComment(id:%s, comment:%s) }''' % (q(run["id"]), q(comment)))
    if statut == "FAILED" and bug_de[tid]:
        xray_graphql('''mutation { addDefectsToTestRun(id:%s, issues:[%s]) { addedDefects } }''' % (q(run["id"]), q(cles["bugs"][bug_de[tid]])))
    nb[statut] += 1
print("statuts :", nb)
cles.update({"tests": {k: v["key"] for k, v in tests.items()}, "plan": plan["jira"]["key"], "execution": ex["jira"]["key"]})
(ROOT / "xray" / "cles_jira.json").write_text(json.dumps(cles, indent=2, ensure_ascii=False), encoding="utf-8")
