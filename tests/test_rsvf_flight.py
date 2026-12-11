# -*- coding: utf-8 -*-
"""RSVF – Flights : 8 tests, 2 par type (FT / ET / BT / PT)."""
import re

import pytest

from conftest import texte

pytestmark = pytest.mark.rsvf


# ---------------------------------------------------------------- FT
@pytest.mark.ft
def test_rsvf_ft_01_recherche_aller_simple(jojo):
    r = jojo.chercher("Denver", "Paris")
    assert len(jojo.vols(r)) == 4


@pytest.mark.ft
def test_rsvf_ft_02_reservation_et_facture(nouveau):
    r = nouveau.reserver_un_vol()
    assert "Invoice" in texte(r)


# ---------------------------------------------------------------- ET
@pytest.mark.et
def test_rsvf_et_01_date_de_depart_vide(jojo):
    """BUG-04 : date vide -> page tronquée, sans message d'erreur."""
    r = jojo.chercher(date_dep="")
    t = texte(r).lower()
    assert "date" in t and ("invalid" in t or "error" in t or "required" in t), \
        "BUG-04 : aucune validation de la date (page incomplète)"


@pytest.mark.et
def test_rsvf_et_02_depart_egal_arrivee(jojo):
    """BUG-05 : Denver -> Denver renvoie des vols fictifs à 0 $."""
    r = jojo.chercher("Denver", "Denver")
    assert not jojo.vols(r), "BUG-05 : des vols Denver -> Denver sont proposés"


# ---------------------------------------------------------------- BT
@pytest.mark.bt
def test_rsvf_bt_01_un_passager(jojo):
    r = jojo.chercher(pax=1)
    assert len(jojo.vols(r)) == 4


@pytest.mark.bt
def test_rsvf_bt_02_zero_passager(jojo):
    """BUG-06 : 0 passager accepté (borne basse non contrôlée)."""
    r = jojo.chercher(pax=0)
    assert not jojo.vols(r), "BUG-06 : recherche acceptée avec 0 passager"


# ---------------------------------------------------------------- PT
@pytest.mark.pt
def test_rsvf_pt_01_prix_modifie_dans_la_requete(nouveau):
    """BUG-07 : le prix envoyé par le navigateur est cru par le serveur."""
    num, prix, d = nouveau.vols(nouveau.chercher())[0].split(";")
    r = nouveau.reserver(f"{num};1;{d}")
    m = re.search(r"is =\s*\$ ?([\d.]+)", texte(r))
    assert m, texte(r)
    assert float(m.group(1)) != 1.0, f"BUG-07 : vol à {prix} $ facturé 1 $"


@pytest.mark.pt
def test_rsvf_pt_02_vol_inexistant_accepte(nouveau):
    """BUG-08 : un flightID forgé (999) est réservé sans contrôle."""
    nouveau.acheter("999;1;01/01/2027")
    assert "Flight 999" not in texte(nouveau.itineraire()), \
        "BUG-08 : le vol inexistant 999 apparaît dans l'itinéraire"
