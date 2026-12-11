# -*- coding: utf-8 -*-
"""Repli sans API Xray : crée dans RSV les tickets Test / Test Plan / Test Execution via l'API Jira."""
import json
import re
import xml.etree.ElementTree as ET
from jira_lib import *
import generer_xray as G

cles = json.loads((ROOT / "xray" / "cles_jira.json").read_text(encoding="utf-8"))
PRIO = {"Critical": "Highest", "High": "High", "Medium": "Medium", "Low": "Low"}

res = {}
for tc in ET.parse(ROOT / "reports" / "junit.xml").getroot().iter("testcase"):
    m = re.match(r"test_(rs\w+?)_(ft|et|bt|pt)_(\d\d)", tc.get("name"))
    tid = f"{m.group(1)}-{m.group(2)}-{m.group(3)}".upper()
    f = tc.find("failure")
    res[tid] = ("FAILED", (f.get("message") or "").split("\n")[0][:300]) if f is not None else ("PASSED", "")
assert len(res) == 24


def trouver(type_, summary):
    r = jira("POST", "/rest/api/3/search/jql", json={"jql": f'project={KEY} AND issuetype="{type_}"', "fields": ["summary"], "maxResults": 100})
    for i in r.json().get("issues", []):
        if i["fields"]["summary"] == summary:
            return i["key"]


def creer(type_, summary, desc, labels, prio=None):
    k = trouver(type_, summary)
    if k:
        return k
    f = {"project": {"key": KEY}, "issuetype": {"name": type_}, "summary": summary, "description": adf(desc), "labels": labels}
    if prio:
        f["priority"] = {"name": prio}
    r = jira("POST", "/rest/api/3/issue", json={"fields": f})
    if not r.ok:
        raise SystemExit(f"{summary}: {r.status_code} {r.text[:300]}")
    return r.json()["key"]


tests = {}
for tid, titre, prio, steps, bug in G.T:
    mod, typ = tid.split("-")[0], tid.split("-")[1]
    d = [f"Module : {G.MOD[mod]}", f"Type : {G.TYP[typ]}", f"Dossier Xray : /WebTours/{G.MOD[mod]}/{G.TYP[typ]}",
         f"User story : {cles['stories'][G.US[mod]]}"]
    if bug:
        d.append(f"Bug associé : {cles['bugs'][bug]}")
    d.append("")
    d.append("Étapes :")
    for n, (a, dn, e) in enumerate(steps, 1):
        d.append(f"{n}. Action : {a}")
        if dn:
            d.append(f"    Données : {dn}")
        d.append(f"    Résultat attendu : {e}")
    d += ["", f"Résultat de la dernière exécution : {res[tid][0]}"] + ([f"Constat : {res[tid][1]}"] if res[tid][1] else [])
    tests[tid] = creer("Test", f"{tid} - {titre}", "\n".join(d), ["WebTours", mod, typ], PRIO[prio])
    print(tid, "->", tests[tid])

lt = {l["name"] for l in jira("GET", "/rest/api/3/issueLinkType").json()["issueLinkTypes"]}
print("types de lien :", lt)


def lier(type_, inward, outward):
    return jira("POST", "/rest/api/3/issueLink", json={"type": {"name": type_}, "inwardIssue": {"key": inward}, "outwardIssue": {"key": outward}}).status_code


for tid, _, _, _, bug in G.T:
    mod = tid.split("-")[0]
    lier("Test" if "Test" in lt else "Relates", cles["stories"][G.US[mod]], tests[tid])
    if bug:
        lier("Relates", cles["bugs"][bug], tests[tid])

ok = sum(1 for v in res.values() if v[0] == "PASSED")
ko = 24 - ok
plan_d = ["Campagne WebTours – Sprint 1 : 24 tests (2 par type FT/ET/BT/PT × 3 modules).", ""] + \
         [f"{tests[t]} {t}" for t in tests]
plan = creer("Test Plan", "Plan de test WebTours - Sprint 1", "\n".join(plan_d), ["WebTours"])
ex_d = [f"Exécution automatisée (pytest) le 2026-12-11 : {ok} PASSED, {ko} FAILED.", "Environnement : Local – WebTours 1.0, Java 8, Perl 5.10.1.0", ""]
for t in tests:
    bug = next(b for i, _, _, _, b in G.T if i == t)
    ex_d.append(f"{tests[t]} {t} : {res[t][0]}" + (f" – {cles['bugs'][bug]}" if res[t][0] == 'FAILED' and bug else ""))
ex = creer("Test Execution", "Exécution WebTours - Campagne 1", "\n".join(ex_d), ["WebTours"])
for t in tests.values():
    lier("Relates", plan, t)
    lier("Relates", ex, t)
lier("Relates", plan, ex)
print("Test Plan :", plan, "| Test Execution :", ex, "| PASSED", ok, "FAILED", ko)
cles.update({"tests": tests, "plan": plan, "execution": ex})
(ROOT / "xray" / "cles_jira.json").write_text(json.dumps(cles, indent=2, ensure_ascii=False), encoding="utf-8")
