# -*- coding: utf-8 -*-
"""RSVI – Itinerary : 8 tests, 2 par type (FT / ET / BT / PT)."""
import pytest

from conftest import texte

pytestmark = pytest.mark.rsvi


# ---------------------------------------------------------------- FT
@pytest.mark.ft
def test_rsvi_ft_01_vol_visible_apres_achat(nouveau):
    nouveau.reserver_un_vol()
    r = nouveau.itineraire()
    assert "Flight Transaction Summary" in texte(r)
    assert len(nouveau.ids_vols(r)) == 1


@pytest.mark.ft
def test_rsvi_ft_02_annulation_d_un_vol(nouveau):
    nouveau.reserver_un_vol()
    nouveau.reserver_un_vol()
    ids = nouveau.ids_vols(nouveau.itineraire())
    assert len(ids) == 2
    nouveau.annuler(ids, cases=("1",))
    assert len(nouveau.ids_vols(nouveau.itineraire())) == 1


# ---------------------------------------------------------------- ET
@pytest.mark.et
def test_rsvi_et_01_annulation_avec_id_invalide(nouveau):
    nouveau.reserver_un_vol()
    nouveau.annuler(["ID-INVALIDE"])
    assert len(nouveau.ids_vols(nouveau.itineraire())) == 1


@pytest.mark.et
def test_rsvi_et_02_itineraire_vide(nouveau):
    assert "No flights have been reserved" in texte(nouveau.itineraire())


# ---------------------------------------------------------------- BT
@pytest.mark.bt
def test_rsvi_bt_01_huit_passagers(nouveau):
    nouveau.reserver_un_vol(pax=8)
    t = texte(nouveau.itineraire())
    assert "Flight Transaction Summary" in t and "8" in t


@pytest.mark.bt
def test_rsvi_bt_02_double_annulation_totale(nouveau):
    nouveau.reserver_un_vol()
    nouveau.annuler_tout()
    nouveau.annuler_tout()
    assert "No flights have been reserved" in texte(nouveau.itineraire())


# ---------------------------------------------------------------- PT
@pytest.mark.pt
def test_rsvi_pt_01_itineraire_d_un_autre_utilisateur(anon):
    """BUG-09 (IDOR) : un cookie forgé donne accès à l'itinéraire de 'admin'."""
    anon.s.cookies.set("MTUserInfo", "username&admin&hash&78", domain="127.0.0.1", path="/")
    assert "admin" not in texte(anon.itineraire()).lower(), \
        "BUG-09 : itinéraire de admin lisible avec un cookie forgé"


@pytest.mark.pt
def test_rsvi_pt_02_itineraire_sans_session(anon):
    """BUG-02 : itinerary.pl répond sans session ouverte."""
    r = anon.itineraire()
    assert "Flight Transaction Summary" not in r.text and "No flights" not in r.text, \
        "BUG-02 : itinerary.pl accessible sans login"
