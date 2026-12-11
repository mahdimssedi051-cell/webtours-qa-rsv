# -*- coding: utf-8 -*-
"""RSVA – Authentification : 8 tests, 2 par type (FT / ET / BT / PT)."""
import time
import uuid

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE, texte

pytestmark = pytest.mark.rsva


def _frame(d, nom):
    WebDriverWait(d, 15).until(
        lambda x: [f for f in x.find_elements(By.TAG_NAME, "frame") if f.get_attribute("name") == nom])
    d.switch_to.frame([f for f in d.find_elements(By.TAG_NAME, "frame") if f.get_attribute("name") == nom][0])


def _vers(d, nom):
    d.switch_to.default_content()
    _frame(d, "body")
    _frame(d, nom)


# ---------------------------------------------------------------- FT
@pytest.mark.ft
def test_rsva_ft_01_connexion_valide_ui(navigateur):
    d = navigateur
    d.get(BASE + "/WebTours/index.htm")
    _vers(d, "navbar")
    d.find_element(By.NAME, "username").send_keys("jojo")
    d.find_element(By.NAME, "password").send_keys("bean")
    d.find_element(By.NAME, "login").click()
    time.sleep(1.5)
    _vers(d, "info")
    assert "Welcome, jojo" in d.find_element(By.TAG_NAME, "body").text


@pytest.mark.ft
def test_rsva_ft_02_creation_de_compte(anon):
    nom = "qa" + uuid.uuid4().hex[:8]
    r = anon.signup(nom, "Passw0rd!")
    assert "Thank you" in r.text


# ---------------------------------------------------------------- ET
@pytest.mark.et
def test_rsva_et_01_mot_de_passe_incorrect(anon):
    r = anon.login("jojo", "pas-le-bon")
    assert "User password was incorrect" in r.text and "Welcome" not in texte(r)


@pytest.mark.et
def test_rsva_et_02_confirmation_differente(anon):
    nom = "qa" + uuid.uuid4().hex[:8]
    r = anon.signup(nom, "Passw0rd!", confirm="Autre1234")
    assert "Thank you" not in r.text


# ---------------------------------------------------------------- BT
@pytest.mark.bt
def test_rsva_bt_01_username_14_caracteres(anon):
    nom = "qa" + uuid.uuid4().hex[:12]
    assert len(nom) == 14
    assert "Thank you" in anon.signup(nom, "Passw0rd!").text


@pytest.mark.bt
def test_rsva_bt_02_mot_de_passe_1_caractere(anon):
    """BUG-01 : aucun contrôle de longueur minimale du mot de passe."""
    nom = "qa" + uuid.uuid4().hex[:8]
    r = anon.signup(nom, "a")
    assert "Thank you" not in r.text, "BUG-01 : un mot de passe d'1 caractère est accepté"


# ---------------------------------------------------------------- PT
@pytest.mark.pt
def test_rsva_pt_01_reservations_sans_session(anon):
    """BUG-02 : le formulaire de recherche de vols s'ouvre sans être connecté."""
    r = anon.get("/cgi-bin/reservations.pl?page=welcome")
    assert "Find Flight" not in r.text, "BUG-02 : reservations.pl accessible sans login"


@pytest.mark.pt
def test_rsva_pt_02_page_admin_sans_authentification(anon):
    """BUG-03 : admin.pl ne demande aucune authentification."""
    r = anon.get("/cgi-bin/admin.pl")
    assert r.status_code in (401, 403) or "Admin Page" not in r.text, \
        "BUG-03 : la page d'administration est ouverte à tous"
