# Rapport – Mini-projet qualité WebTours (RSV)

Application testée : **WebTours 1.0** (réservation de vols). Modules : **RSVA** (authentification), **RSVF** (flights), **RSVI** (itinerary).
Campagne : 24 tests (2 par type FT / ET / BT / PT × 3 modules) → **14 PASSED, 10 FAILED, 9 bugs**.

## 1. Comment accéder à chaque outil

| Outil | Adresse | Connexion |
|---|---|---|
| WebTours | http://127.0.0.1:1080/WebTours/index.htm | `jojo` / `bean` (démarrer avec `scripts\start_webtours.bat`) |
| Jira (projet RSV) | https://mahdimessdi01.atlassian.net/jira/software/projects/RSV | compte Atlassian de Mahdi MSEDDI |
| Testing Board | https://mahdimessdi01.atlassian.net/jira/software/projects/RSV/boards/5 | idem |
| Xray (onglet « Xray » du projet) | Jira > RSV > Xray > Test Repository / Test Plans / Test Executions | idem |
| GitHub | https://github.com/mahdimssedi051-cell/webtours-qa-rsv | dépôt public (lecture libre) |
| Jenkins | http://localhost:8080 puis job `WebTours-RSV` | utilisateur `admin`, mot de passe dans `D:\web tours\jenkins\admin-password.txt` |

**Démarrer Jenkins** (PowerShell) :
```
$env:JENKINS_HOME="D:\web tours\jenkins\home"
& "D:\web tours\jenkins\jdk21\jdk-21.0.13+9\bin\java.exe" -jar "D:\web tours\jenkins\jenkins.war" --httpPort=8080
```
**Lancer le build** : Jenkins > `WebTours-RSV` > *Build with Parameters*. Paramètre `FILTRE_TEST` : `rsva_ft_01` (test automatisé choisi, connexion Selenium), ou vide pour les 24 tests. Résultat attendu avec les 24 tests : build **UNSTABLE** (14 réussis, 10 échoués = bugs réels).

**Lancer les tests à la main** : `pip install -r requirements.txt` puis `python -m pytest` → `reports/rapport.html` et `reports/junit.xml`.

## 2. Éléments Jira (projet RSV)

- Stories : RSV-1 (US-1 authentification), RSV-2 (US-2 recherche/réservation de vols), RSV-3 (US-3 consulter/annuler ses vols).
- Bugs : RSV-4 à RSV-12 (voir `rapport_bugs.md`), chacun lié au test échoué correspondant dans l'exécution.
- Tests : RSV-13 à RSV-36 (24 tests), rangés dans le Test Repository Xray :
  `WebTours > RSVA / RSVF / RSVI > FT / ET / BT / PT` (12 dossiers × 2 tests).
- Test Plan : **RSV-37** (24 tests). Test Execution : **RSV-38** (14 PASSED / 10 FAILED, défauts liés).

## 3. Captures d'écran

Générées automatiquement (`python scripts/capturer_ecrans.py`) :

| Fichier | Contenu |
|---|---|
| `captures/01_webtours_accueil.png` | Application WebTours |
| `captures/02_rapport_pytest.png` | Rapport pytest : 14 réussis / 10 échoués |
| `captures/03_github_depot.png` | Dépôt GitHub |

À prendre à la main (écrans protégés par une connexion, donc non capturables par script) et à enregistrer dans `docs/captures/` :

| Fichier | Où |
|---|---|
| `04_jira_backlog_stories.png` | Jira > RSV > Backlog (stories, bugs, tests) |
| `05_testing_board.png` | Boards/5 |
| `06_xray_test_repository.png` | Xray > Test Repository (arborescence, 2 tests par dossier) |
| `07_xray_test_plan_RSV-37.png` | Ticket RSV-37 |
| `08_xray_execution_RSV-38.png` | Ticket RSV-38 (PASSED/FAILED) |
| `09_xray_test_run_defaut.png` | Détail d'un test run FAILED avec son défaut lié |
| `10_jenkins_job.png` | Jenkins > WebTours-RSV (build, Test Result Trend) |

## 4. État de l'intégration Jenkins

- Job `WebTours-RSV` créé, qui lit le `Jenkinsfile` du dépôt GitHub (branche master).
- **Le build #1 n'a pas pu s'exécuter** : le disque D: n'a que 34 Mo libres et Jenkins met son nœud hors ligne sous 1 Go. Après libération d'espace, relancer le build.
- L'envoi automatique des résultats vers Xray (`scripts/envoyer_resultats_xray.py`) est prêt mais **non validé** : l'API Xray répond 403 avec la clé actuelle. Il faut une nouvelle clé (Xray > Paramètres > Clés API, utilisateur Mahdi MSEDDI), à mettre dans `.env.local` ou dans les variables `XRAY_CLIENT_ID` / `XRAY_CLIENT_SECRET` de Jenkins. Les résultats de RSV-38 ont donc été saisis via l'interface Xray.

## 5. Bugs trouvés

Voir `docs/rapport_bugs.md` (9 bugs : 4 critiques, 3 hauts, 2 moyens).
