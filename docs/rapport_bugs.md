# Rapport de bugs – Web Tours 1.0

Environnement : Windows, Java 8, Strawberry Perl 5.10.1.0, http://127.0.0.1:1080/WebTours/index.htm
Campagne : 24 tests (2 par type × 4 types × 3 modules) → **14 réussis, 10 échoués, 9 bugs distincts**.

| Bug | Module | Anomalie | Sévérité | Test(s) en échec |
|---|---|---|---|---|
| BUG-01 | RSVA | Mot de passe d'1 caractère accepté à l'inscription | Medium | RSVA-BT-02 |
| BUG-02 | RSVA / RSVI | `reservations.pl` et `itinerary.pl` répondent sans session | High | RSVA-PT-01, RSVI-PT-02 |
| BUG-03 | RSVA | `admin.pl` accessible sans authentification | Critical | RSVA-PT-02 |
| BUG-04 | RSVF | Date de départ vide : page tronquée, aucun message (erreur Perl côté serveur) | High | RSVF-ET-01 |
| BUG-05 | RSVF | Denver → Denver : vols fictifs à 0 $ proposés | Medium | RSVF-ET-02 |
| BUG-06 | RSVF | 0 passager accepté | High | RSVF-BT-02 |
| BUG-07 | RSVF | Prix modifiable dans la requête (vol à 350 $ facturé 1 $) | Critical | RSVF-PT-01 |
| BUG-08 | RSVF | Vol inexistant (999) acheté et ajouté à l'itinéraire | Critical | RSVF-PT-02 |
| BUG-09 | RSVI | IDOR : cookie `MTUserInfo` forgé → itinéraire de `admin` lisible | Critical | RSVI-PT-01 |

Chaque test en échec contient le numéro du bug dans son message d'assertion.
Reproduction : `python -m pytest` (rapport dans `reports/rapport.html`).
