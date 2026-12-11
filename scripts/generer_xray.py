# -*- coding: utf-8 -*-
"""Génère xray/tests_xray.csv (24 tests) et xray/user_stories.csv.

Usage : python scripts/generer_xray.py
Import : Jira > Paramètres système > Import externe > CSV (voir README).
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "xray"
OUT.mkdir(exist_ok=True)

MOD = {"RSVA": "RSVA - Authentification", "RSVF": "RSVF - Flight", "RSVI": "RSVI - Itinerary"}
TYP = {"FT": "FT - Functional Testing", "ET": "ET - Error Testing",
       "BT": "BT - Boundary Testing", "PT": "PT - Permission Testing"}
US = {"RSVA": "US-1", "RSVF": "US-2", "RSVI": "US-3"}

# id, titre, priorité, [(action, donnée, attendu)], bug
T = [
 ("RSVA-FT-01", "Connexion avec jojo / bean", "High",
  [("Ouvrir /WebTours/index.htm", "", "Formulaire de login affiché"),
   ("Saisir les identifiants et cliquer Login", "jojo / bean", "Message « Welcome, jojo » et menu Flights/Itinerary")], None),
 ("RSVA-FT-02", "Création d'un nouveau compte", "High",
  [("Cliquer « sign up now »", "", "Formulaire Customer Profile"),
   ("Remplir le profil et valider", "username unique, Passw0rd!", "Message « Thank you ... for registering »")], None),
 ("RSVA-ET-01", "Connexion avec un mot de passe incorrect", "High",
  [("Saisir jojo et un mauvais mot de passe puis Login", "jojo / pas-le-bon", "Message « password was incorrect », pas de session")], None),
 ("RSVA-ET-02", "Inscription avec confirmation différente", "Medium",
  [("Saisir deux mots de passe différents puis valider", "Passw0rd! / Autre1234", "Inscription refusée")], None),
 ("RSVA-BT-01", "Username de 14 caractères (limite haute)", "Medium",
  [("S'inscrire avec un username de 14 caractères", "qa + 12 caractères", "Compte créé")], None),
 ("RSVA-BT-02", "Mot de passe d'un seul caractère", "Medium",
  [("S'inscrire avec le mot de passe « a »", "a / a", "Inscription refusée (longueur minimale)")], "BUG-01"),
 ("RSVA-PT-01", "reservations.pl sans être connecté", "Critical",
  [("Ouvrir /cgi-bin/reservations.pl?page=welcome sans session", "", "Redirection vers le login / accès refusé")], "BUG-02"),
 ("RSVA-PT-02", "Page admin sans authentification", "Critical",
  [("Ouvrir /cgi-bin/admin.pl sans session", "", "401/403 ou redirection vers le login")], "BUG-03"),
 ("RSVF-FT-01", "Recherche d'un vol aller simple Denver -> Paris", "High",
  [("Menu Flights, choisir Denver / Paris, date de demain, 1 passager", "", "Formulaire rempli"),
   ("Cliquer Continue", "", "4 vols proposés (040 à 043)")], None),
 ("RSVF-FT-02", "Réservation et paiement d'un vol", "High",
  [("Choisir le 1er vol et réserver", "", "Page Payment Details"),
   ("Saisir carte 4111111111111111 exp 12/28 et acheter", "", "Facture « Invoice » affichée")], None),
 ("RSVF-ET-01", "Recherche avec date de départ vide", "High",
  [("Vider Departure Date puis Continue", "departDate = vide", "Message d'erreur, formulaire utilisable")], "BUG-04"),
 ("RSVF-ET-02", "Ville de départ = ville d'arrivée", "Medium",
  [("Choisir Denver / Denver puis Continue", "", "Recherche refusée avec message")], "BUG-05"),
 ("RSVF-BT-01", "Un passager (borne basse valide)", "Medium",
  [("Rechercher avec 1 passager", "numPassengers = 1", "4 vols proposés")], None),
 ("RSVF-BT-02", "Zéro passager", "High",
  [("Rechercher avec 0 passager", "numPassengers = 0", "Recherche refusée (minimum 1)")], "BUG-06"),
 ("RSVF-PT-01", "Prix du vol modifié dans la requête", "Critical",
  [("Intercepter la réservation et remplacer le prix 350 par 1", "outboundFlight = 040;1;date", "Prix serveur conservé (350 $)")], "BUG-07"),
 ("RSVF-PT-02", "Identifiant de vol inexistant", "Critical",
  [("Envoyer un achat avec le vol 999", "outboundFlight = 999;1;01/01/2027", "Achat refusé")], "BUG-08"),
 ("RSVI-FT-01", "Vol visible dans l'itinéraire après achat", "High",
  [("Acheter un vol puis ouvrir Itinerary", "", "Flight Transaction Summary avec 1 vol")], None),
 ("RSVI-FT-02", "Annulation d'un vol sur deux", "High",
  [("Avec 2 vols, cocher le 1er et Cancel Reservation", "", "Il reste 1 vol")], None),
 ("RSVI-ET-01", "Annulation avec un flightID invalide", "High",
  [("Envoyer une annulation avec flightID = ID-INVALIDE", "", "Réservation conservée")], None),
 ("RSVI-ET-02", "Itinéraire d'un compte sans réservation", "Medium",
  [("Ouvrir Itinerary avec un compte neuf", "", "« No flights have been reserved »")], None),
 ("RSVI-BT-01", "Réservation pour 8 passagers", "Medium",
  [("Acheter un vol pour 8 passagers puis ouvrir Itinerary", "numPassengers = 8", "Vol affiché avec 8 passagers")], None),
 ("RSVI-BT-02", "Double annulation de tous les vols", "Low",
  [("Cliquer deux fois Cancel All Reservations", "", "Itinéraire vide, pas d'erreur")], None),
 ("RSVI-PT-01", "Itinéraire d'un autre utilisateur (IDOR)", "Critical",
  [("Forger le cookie MTUserInfo = username&admin&hash&78", "", "Accès refusé")], "BUG-09"),
 ("RSVI-PT-02", "itinerary.pl sans session", "High",
  [("Ouvrir /cgi-bin/itinerary.pl sans session", "", "Redirection vers le login")], "BUG-02"),
]

with open(OUT / "tests_xray.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Issue Id", "Issue Type", "Summary", "Test Type", "Test Repository Path",
                "Priority", "Labels", "Action", "Data", "Expected Result"])
    for n, (tid, titre, prio, steps, bug) in enumerate(T, 1):
        mod, typ = tid.split("-")[0], tid.split("-")[1]
        path = f"/WebTours/{MOD[mod]}/{TYP[typ]}"
        labels = f"WebTours {mod} {typ}" + (f" {bug}" if bug else "")
        for i, (a, d, e) in enumerate(steps):
            if i == 0:
                w.writerow([n, "Test", f"{tid} - {titre}", "Manual", path, prio, labels, a, d, e])
            else:
                w.writerow([n, "", "", "", "", "", "", a, d, e])

with open(OUT / "user_stories.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Issue Type", "Summary", "Description", "Labels"])
    w.writerow(["Story", "US-1 En tant que client, je veux me connecter et créer un compte",
                "Module RSVA : login, inscription, sécurité des accès.", "RSVA"])
    w.writerow(["Story", "US-2 En tant que client, je veux rechercher et acheter un vol",
                "Module RSVF : recherche, réservation, paiement.", "RSVF"])
    w.writerow(["Story", "US-3 En tant que client, je veux consulter et annuler mes vols",
                "Module RSVI : itinéraire.", "RSVI"])
print(len(T), "tests ->", OUT)
