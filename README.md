# Mini-projet Qualité – WebTours (Jira / Xray / Jenkins)

Jira : https://mahdimessdi01.atlassian.net/jira

## Contenu
| Dossier | Rôle |
|---|---|
| `tests/` | 24 tests pytest (Selenium + HTTP), 2 par type FT/ET/BT/PT × RSVA/RSVF/RSVI |
| `xray/` | `tests_xray.csv` (24 tests manuels avec arborescence) et `user_stories.csv` |
| `docs/rapport_bugs.md` | 9 bugs réels détectés |
| `Jenkinsfile` | Pipeline : dépendances → WebTours → tests → rapports JUnit/HTML → Xray |
| `scripts/` | génération des CSV, démarrage WebTours, envoi des résultats à Xray |

## Arborescence Xray (Test Repository)
```
WebTours
├─ RSVA - Authentification : FT / ET / BT / PT (2 tests chacun)
├─ RSVF - Flight           : FT / ET / BT / PT (2 tests chacun)
└─ RSVI - Itinerary        : FT / ET / BT / PT (2 tests chacun)
```

## Lancer
```
pip install -r requirements.txt
scripts\start_webtours.bat
python -m pytest
```

## Jira / Xray
1. Créer un projet Jira (ex. clé `WT`) sur mahdimessdi01.atlassian.net.
2. Importer `xray/user_stories.csv` puis `xray/tests_xray.csv` (Import externe CSV, mapper « Test Repository Path » et « Issue Id »).
3. Créer le Test Plan, y ajouter les 24 tests, lier chaque test à sa User Story (US-1 RSVA, US-2 RSVF, US-3 RSVI).
4. Créer les bugs de `docs/rapport_bugs.md` et les lier aux tests en échec.

## Jenkins
Job pipeline pointant sur ce dossier (Pipeline script from SCM). Pour pousser les résultats dans Xray, définir les
identifiants `XRAY_CLIENT_ID`, `XRAY_CLIENT_SECRET`, `JIRA_PROJECT_KEY` ; sans eux l'étape est ignorée.
Un build **UNSTABLE** est normal : il reflète les bugs détectés.
