# -*- coding: utf-8 -*-
"""Utilitaires communs Jira / Xray (lit .env.local, n'affiche jamais les secrets)."""
import os
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent


def charger_env():
    f = ROOT / ".env.local"
    for l in f.read_text(encoding="utf-8").splitlines():
        if "=" in l and not l.lstrip().startswith("#"):
            k, v = l.split("=", 1)
            if v.strip():
                os.environ[k.strip()] = v.strip()


charger_env()
BASE = os.environ["JIRA_BASE_URL"].rstrip("/")
KEY = os.environ["JIRA_PROJECT_KEY"]
AUTH = (os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"])
XBASE = os.getenv("XRAY_BASE_URL", "https://xray.cloud.getxray.app")


def jira(method, path, **kw):
    r = requests.request(method, BASE + path, auth=AUTH, timeout=60,
                         headers={"Accept": "application/json"}, **kw)
    return r


def adf(texte):
    """Texte brut -> document Atlassian (ADF), un paragraphe par ligne."""
    paras = [{"type": "paragraph", "content": [{"type": "text", "text": l}]} if l else
             {"type": "paragraph"} for l in texte.split("\n")]
    return {"type": "doc", "version": 1, "content": paras}


def xray_token():
    r = requests.post(f"{XBASE}/api/v2/authenticate", timeout=30,
                      json={"client_id": os.environ["XRAY_CLIENT_ID"],
                            "client_secret": os.environ["XRAY_CLIENT_SECRET"]})
    r.raise_for_status()
    return r.json()


def xray_graphql(query, variables=None):
    r = requests.post(f"{XBASE}/api/v2/graphql", timeout=60,
                      headers={"Authorization": f"Bearer {xray_token()}"},
                      json={"query": query, "variables": variables or {}})
    r.raise_for_status()
    j = r.json()
    if j.get("errors"):
        raise RuntimeError(j["errors"])
    return j["data"]
