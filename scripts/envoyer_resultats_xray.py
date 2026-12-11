# -*- coding: utf-8 -*-
"""Envoie reports/junit.xml à Xray Cloud (création d'une Test Execution).

Variables : XRAY_CLIENT_ID, XRAY_CLIENT_SECRET, JIRA_PROJECT_KEY
(Xray > Paramètres > API Keys). Exécuté par Jenkins après les tests.
"""
import os
import sys
from pathlib import Path

import requests

env = Path(__file__).resolve().parent.parent / ".env.local"
if env.exists():
    for ligne in env.read_text(encoding="utf-8").splitlines():
        if "=" in ligne and not ligne.lstrip().startswith("#"):
            k, v = ligne.split("=", 1)
            if v.strip():
                os.environ.setdefault(k.strip(), v.strip())

cid, secret = os.getenv("XRAY_CLIENT_ID"), os.getenv("XRAY_CLIENT_SECRET")
projet = os.getenv("JIRA_PROJECT_KEY")
if not (cid and secret and projet):
    sys.exit("XRAY_CLIENT_ID / XRAY_CLIENT_SECRET / JIRA_PROJECT_KEY manquants")

base = os.getenv("XRAY_BASE_URL", "https://xray.cloud.getxray.app")
tok = requests.post(f"{base}/api/v2/authenticate",
                    json={"client_id": cid, "client_secret": secret}, timeout=30)
tok.raise_for_status()
xml = Path(__file__).resolve().parent.parent / "reports" / "junit.xml"
r = requests.post(f"{base}/api/v2/import/execution/junit",
                  params={"projectKey": projet},
                  headers={"Authorization": f"Bearer {tok.json()}", "Content-Type": "text/xml"},
                  data=xml.read_bytes(), timeout=60)
print(r.status_code, r.text)
r.raise_for_status()
