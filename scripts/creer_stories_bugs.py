# -*- coding: utf-8 -*-
"""Crée 3 user stories et 9 bugs dans le projet RSV. Sauvegarde les clés dans xray/cles_jira.json."""
import json
from jira_lib import *

STORIES = {
 "US-1": ("US-1 En tant que client, je veux me connecter et créer un compte",
          "Module RSVA – Authentification.\nCritères : login valide/invalide, inscription, accès protégés.", "RSVA"),
 "US-2": ("US-2 En tant que client, je veux rechercher et acheter un vol",
          "Module RSVF – Flight.\nCritères : recherche, validation des saisies, réservation, paiement sécurisé.", "RSVF"),
 "US-3": ("US-3 En tant que client, je veux consulter et annuler mes vols",
          "Module RSVI – Itinerary.\nCritères : affichage, annulation, isolation des données entre utilisateurs.", "RSVI"),
}

BUGS = {
 "BUG-01": ("BUG-01 [RSVA] Mot de passe d'un seul caractère accepté", "Medium", "RSVA", "RSVA-BT-02",
   "Étapes : s'inscrire avec le mot de passe « a ».\nAttendu : refus (longueur minimale).\nObservé : compte créé, aucune politique de mot de passe."),
 "BUG-02": ("BUG-02 [RSVA/RSVI] reservations.pl et itinerary.pl accessibles sans session", "High", "RSVA", "RSVA-PT-01, RSVI-PT-02",
   "Étapes : ouvrir /cgi-bin/reservations.pl?page=welcome et /cgi-bin/itinerary.pl sans être connecté.\nAttendu : redirection vers le login.\nObservé : le formulaire Find Flight et la page Itinerary s'affichent."),
 "BUG-03": ("BUG-03 [RSVA] Page d'administration accessible sans authentification", "Highest", "RSVA", "RSVA-PT-02",
   "Étapes : ouvrir /cgi-bin/admin.pl sans session.\nAttendu : 401/403 ou redirection.\nObservé : « Web Tours Admin Page » accessible, options serveur modifiables."),
 "BUG-04": ("BUG-04 [RSVF] Date de départ vide : page tronquée sans message d'erreur", "High", "RSVF", "RSVF-ET-01",
   "Étapes : vider Departure Date puis Continue.\nAttendu : message de validation.\nObservé : page incomplète, erreur Perl dans le log Apache."),
 "BUG-05": ("BUG-05 [RSVF] Départ = arrivée accepté, vols fictifs à 0 $", "Medium", "RSVF", "RSVF-ET-02",
   "Étapes : Denver -> Denver puis Continue.\nAttendu : recherche refusée.\nObservé : 4 vols Denver -> Denver proposés à 0 $."),
 "BUG-06": ("BUG-06 [RSVF] Zéro passager accepté", "High", "RSVF", "RSVF-BT-02",
   "Étapes : numPassengers = 0 puis Continue.\nAttendu : minimum 1 passager.\nObservé : les vols sont affichés normalement."),
 "BUG-07": ("BUG-07 [RSVF] Prix du vol modifiable dans la requête", "Highest", "RSVF", "RSVF-PT-01",
   "Étapes : remplacer outboundFlight 040;350;date par 040;1;date dans la requête de réservation.\nAttendu : prix serveur conservé (350 $).\nObservé : total = 1 $."),
 "BUG-08": ("BUG-08 [RSVF] Vol inexistant (999) acheté et ajouté à l'itinéraire", "Highest", "RSVF", "RSVF-PT-02",
   "Étapes : acheter outboundFlight = 999;1;01/01/2027.\nAttendu : achat refusé.\nObservé : « Flight 999 » apparaît dans l'itinéraire."),
 "BUG-09": ("BUG-09 [RSVI] IDOR : itinéraire d'un autre utilisateur lisible via cookie forgé", "Highest", "RSVI", "RSVI-PT-01",
   "Étapes : cookie MTUserInfo = username&admin&hash&78 puis /cgi-bin/itinerary.pl.\nAttendu : accès refusé.\nObservé : itinéraire et facture de admin affichés."),
}


def existe(summary):
    r = jira("POST", "/rest/api/3/search/jql", json={"jql": f'project = {KEY} AND summary ~ "{summary.split()[0]}" AND summary ~ "{summary.split()[1]}"',
                                                    "fields": ["summary"], "maxResults": 5})
    for i in r.json().get("issues", []):
        if i["fields"]["summary"] == summary:
            return i["key"]


def creer(type_, summary, desc, labels, priorite=None):
    k = existe(summary)
    if k:
        return k
    f = {"project": {"key": KEY}, "issuetype": {"name": type_}, "summary": summary,
         "description": adf(desc), "labels": labels}
    r = jira("POST", "/rest/api/3/issue", json={"fields": f})
    if not r.ok:
        raise SystemExit(f"{summary}: {r.status_code} {r.text[:300]}")
    return r.json()["key"]


cles = {"stories": {}, "bugs": {}}
for sid, (titre, desc, mod) in STORIES.items():
    cles["stories"][sid] = creer("Story", titre, desc, ["WebTours", mod])
    print(sid, "->", cles["stories"][sid])
for bid, (titre, prio, mod, tests, desc) in BUGS.items():
    d = f"Sévérité : {prio}\nTest(s) en échec : {tests}\n\n{desc}\n\nEnvironnement : WebTours 1.0, Java 8, Strawberry Perl 5.10.1.0, http://127.0.0.1:1080"
    cles["bugs"][bid] = creer("Bug", titre, d, ["WebTours", mod, prio])
    print(bid, "->", cles["bugs"][bid])
(ROOT / "xray").mkdir(exist_ok=True)
(ROOT / "xray" / "cles_jira.json").write_text(json.dumps(cles, indent=2), encoding="utf-8")
