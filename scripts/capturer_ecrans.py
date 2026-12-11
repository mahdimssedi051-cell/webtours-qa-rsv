"""Captures d'ecran des interfaces accessibles sans login (WebTours, rapport pytest, GitHub)."""
import pathlib
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

RACINE = pathlib.Path(__file__).resolve().parent.parent
SORTIE = RACINE / "docs" / "captures"
PAGES = {
    "01_webtours_accueil.png": "http://127.0.0.1:1080/WebTours/index.htm",
    "02_rapport_pytest.png": (RACINE / "reports" / "rapport.html").as_uri(),
    "03_github_depot.png": "https://github.com/mahdimssedi051-cell/webtours-qa-rsv",
}
o = Options()
o.add_argument("--headless=new")
o.add_argument("--window-size=1400,1000")
d = webdriver.Chrome(options=o)
for nom, url in PAGES.items():
    d.get(url)
    d.implicitly_wait(2)
    d.save_screenshot(str(SORTIE / nom))
    print("ok", nom)
d.quit()
