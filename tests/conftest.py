# -*- coding: utf-8 -*-
"""Fixtures communes : client HTTP WebTours + navigateur Selenium."""
import os
import re
import uuid
from datetime import date, timedelta

import pytest
import requests
from bs4 import BeautifulSoup

BASE = os.getenv("WEBTOURS_URL", "http://127.0.0.1:1080")


def demain() -> str:
    return (date.today() + timedelta(days=1)).strftime("%m/%d/%Y")


def texte(resp) -> str:
    return BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True)


class WT:
    """Client minimal des scripts CGI de WebTours."""

    def __init__(self):
        self.s = requests.Session()

    def get(self, path, **kw):
        return self.s.get(BASE + path, timeout=20, **kw)

    def post(self, path, data=None, **kw):
        return self.s.post(BASE + path, data=data, timeout=20, **kw)

    # --- compte -------------------------------------------------------
    def _session_id(self):
        self.get("/cgi-bin/welcome.pl?signOff=true")
        nav = self.get("/cgi-bin/nav.pl?in=home").text
        return re.search(r'name="userSession" value="([^"]+)"', nav).group(1)

    def login(self, user="jojo", pwd="bean"):
        return self.post("/cgi-bin/login.pl", {
            "username": user, "password": pwd, "userSession": self._session_id(),
            "login.x": "5", "login.y": "5", "JSFormSubmit": "off"})

    def signup(self, user, pwd, confirm=None):
        return self.post("/cgi-bin/login.pl", {
            "username": user, "password": pwd, "passwordConfirm": confirm or pwd,
            "firstName": "Test", "lastName": "Qa", "address1": "1 rue Test",
            "address2": "Tunis", "register.x": "5", "register.y": "5"})

    # --- vols ---------------------------------------------------------
    def chercher(self, dep="Denver", arr="Paris", date_dep=None, pax="1"):
        return self.post("/cgi-bin/reservations.pl", {
            "depart": dep, "arrive": arr,
            "departDate": demain() if date_dep is None else date_dep,
            "returnDate": demain(), "numPassengers": str(pax),
            "seatPref": "None", "seatType": "Coach", "advanceDiscount": "0",
            "findFlights.x": "5", "findFlights.y": "5"})

    @staticmethod
    def vols(resp):
        soup = BeautifulSoup(resp.text, "html.parser")
        return [i.get("value") for i in soup.find_all("input", {"name": "outboundFlight"})]

    def reserver(self, vol, pax=1):
        return self.post("/cgi-bin/reservations.pl", {
            "outboundFlight": vol, "returnFlight": "", "numPassengers": str(pax),
            "seatType": "Coach", "seatPref": "None", "advanceDiscount": "0",
            "reserveFlights.x": "5", "reserveFlights.y": "5"})

    def acheter(self, vol, pax=1):
        d = {"firstName": "Test", "lastName": "Qa", "address1": "1 rue Test",
             "address2": "Tunis", "creditCard": "4111111111111111", "expDate": "12/28",
             "saveCC": "on", "oldCCOption": "on", "numPassengers": str(pax),
             "seatType": "Coach", "seatPref": "None", "outboundFlight": vol,
             "returnFlight": "", "advanceDiscount": "0", "JSFormSubmit": "off",
             "buyFlights.x": "5", "buyFlights.y": "5"}
        for i in range(1, pax + 1):
            d[f"pass{i}"] = f"Passager {i}"
        return self.post("/cgi-bin/reservations.pl", d)

    def reserver_un_vol(self, pax=1):
        vol = self.vols(self.chercher(pax=pax))[0]
        self.reserver(vol, pax)
        return self.acheter(vol, pax)

    # --- itinéraire ---------------------------------------------------
    def itineraire(self):
        return self.get("/cgi-bin/itinerary.pl")

    def annuler(self, ids, cases=("1",)):
        data = [("flightID", i) for i in ids] + [(c, "on") for c in cases]
        data += [("removeFlights.x", "5"), ("removeFlights.y", "5")]
        return self.post("/cgi-bin/itinerary.pl", data)

    def annuler_tout(self):
        """Reproduit le formulaire complet (flightID cachés + .cgifields)."""
        ids = self.ids_vols(self.itineraire())
        data = [("flightID", i) for i in ids] + [(".cgifields", "1")]
        data += [("removeAllFlights.x", "5"), ("removeAllFlights.y", "5")]
        return self.post("/cgi-bin/itinerary.pl", data)

    @staticmethod
    def ids_vols(resp):
        soup = BeautifulSoup(resp.text, "html.parser")
        return [i.get("value") for i in soup.find_all("input", {"name": "flightID"})]


@pytest.fixture
def anon():
    return WT()


@pytest.fixture
def jojo():
    c = WT()
    c.login()
    return c


@pytest.fixture
def nouveau():
    """Compte neuf et connecté, pour isoler les données de chaque test."""
    c = WT()
    nom = "qa" + uuid.uuid4().hex[:8]
    assert "Thank you" in c.signup(nom, "Passw0rd!").text
    c.login(nom, "Passw0rd!")
    c.nom = nom
    return c


@pytest.fixture
def navigateur():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    o = Options()
    for a in ("--headless=new", "--window-size=1366,900", "--no-sandbox", "--disable-gpu"):
        o.add_argument(a)
    d = webdriver.Chrome(options=o)
    d.set_page_load_timeout(30)
    yield d
    d.quit()
