"""
Kahvilatilaus: tekstipohjainen kahvilan tilaussimulaattori.

Ohjelma lukee kahvilan menun JSON-tiedostosta, antaa käyttäjän koota tilauksen,
laskee hinnan ja alennukset, tulostaa kuitin ja tallentaa tilaushistorian.
Kanta-asiakkaalle kertyy kahvipapuja: 20 papua = yksi ilmainen juoma.
"""

import json
import os
from datetime import datetime

# Tiedostojen polut määritellään ohjelmatiedoston sijainnin mukaan,
# jotta ohjelma toimii riippumatta siitä, mistä kansiosta se käynnistetään.
KANSIO = os.path.dirname(os.path.abspath(__file__))
MENU_TIEDOSTO = os.path.join(KANSIO, "menu.json")
HISTORIA_TIEDOSTO = os.path.join(KANSIO, "tilaushistoria.json")
PAPU_TIEDOSTO = os.path.join(KANSIO, "kahvipavut.json")

# Vakioita, joita on helppo muuttaa yhdestä paikasta
ALENNUSRAJA = 15.0       # tilauksen summa, jonka jälkeen saa alennuksen
ALENNUS_PROSENTTI = 10   # alennuksen suuruus prosentteina
ILMAINEN_PAPUJA = 20     # papujen määrä ilmaiseen juomaan


class Tuote:
    """Yksi menun tuote: nimi, hinta, kategoria ja tieto vegaanisuudesta."""

    def __init__(self, nimi, hinta, vegaaninen, kategoria):
        self.nimi = nimi
        self.hinta = hinta
        self.vegaaninen = vegaaninen
        self.kategoria = kategoria

    def __str__(self):
        # Vegaaniset tuotteet merkitään (V)-merkillä
        merkki = " (V)" if self.vegaaninen else ""
        return f"{self.nimi}{merkki} - {self.hinta:.2f} €"


class Tilaus:
    """Asiakkaan tilaus: sanakirja, jossa avaimena tuote ja arvona kappalemäärä."""

    def __init__(self):
        self.rivit = {}

    def lisaa(self, tuote, maara=1):
        """Lisää tuotteen tilaukseen. Jos tuote on jo tilauksessa, kasvattaa määrää."""
        self.rivit[tuote] = self.rivit.get(tuote, 0) + maara

    def poista(self, tuote, maara=1):
        """Poistaa tuotteita tilauksesta. Jos määrä menee nollaan, rivi poistetaan."""
        if tuote not in self.rivit:
            return False
        self.rivit[tuote] -= maara
        if self.rivit[tuote] <= 0:
            del self.rivit[tuote]
        return True

    def on_tyhja(self):
        return len(self.rivit) == 0

    def välisumma(self):
        """Laskee tilauksen summan ilman alennuksia."""
        return sum(tuote.hinta * maara for tuote, maara in self.rivit.items())

    def juomien_maara(self):
        """Laskee juomien kappalemäärän (jokaisesta juomasta saa yhden kahvipavun)."""
        return sum(maara for tuote, maara in self.rivit.items() if tuote.kategoria == "juomat")

    def halvin_juoma(self):
        """Palauttaa tilauksen halvimman juoman tai None, jos juomia ei ole."""
        juomat = [tuote for tuote in self.rivit if tuote.kategoria == "juomat"]
        if not juomat:
            return None
        return min(juomat, key=lambda tuote: tuote.hinta)


def lataa_menu(tiedosto):
    """Lukee menun JSON-tiedostosta ja palauttaa tuotteet listana."""
    try:
        with open(tiedosto, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Menu-tiedostoa ei löytynyt:", tiedosto)
        return []
    except json.JSONDecodeError:
        print("Menu-tiedoston muoto on virheellinen.")
        return []

    # Listakoostetta käyttäen tehdään jokaisesta JSON-rivistä Tuote-olio
    return [
        Tuote(rivi["nimi"], rivi["hinta"], rivi["vegaaninen"], kategoria)
        for kategoria, rivit in data.items()
        for rivi in rivit
    ]


def lue_json(tiedosto, oletus):
    """Lukee JSON-tiedoston. Jos tiedostoa ei ole, palauttaa oletusarvon."""
    try:
        with open(tiedosto, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return oletus


def tallenna_json(tiedosto, data):
    """Tallentaa datan JSON-tiedostoon."""
    with open(tiedosto, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def nayta_menu(menu, vain_vegaaniset=False):
    """Tulostaa menun numeroituna. Palauttaa näytetyt tuotteet listana."""
    nayta = [t for t in menu if t.vegaaninen or not vain_vegaaniset]
    edellinen_kategoria = None
    print()
    for numero, tuote in enumerate(nayta, start=1):
        # Tulostetaan kategorian otsikko aina, kun kategoria vaihtuu
        if tuote.kategoria != edellinen_kategoria:
            print(f"--- {tuote.kategoria.upper()} ---")
            edellinen_kategoria = tuote.kategoria
        print(f"{numero}. {tuote}")
    print("(V) = vegaaninen")
    return nayta


def kysy_kokonaisluku(kehote, minimi, maksimi):
    """Kysyy käyttäjältä kokonaislukua väliltä minimi-maksimi, kunnes syöte on kelvollinen."""
    while True:
        syote = input(kehote)
        try:
            luku = int(syote)
        except ValueError:
            print("Anna kokonaisluku.")
            continue
        if minimi <= luku <= maksimi:
            return luku
        print(f"Luvun pitää olla välillä {minimi}-{maksimi}.")


def lisaa_tuote(menu, tilaus):
    """Antaa käyttäjän valita tuotteen menusta ja lisätä sen tilaukseen."""
    nayta = nayta_menu(menu)
    valinta = kysy_kokonaisluku("Valitse tuotteen numero (0 = peruuta): ", 0, len(nayta))
    if valinta == 0:
        return
    maara = kysy_kokonaisluku("Montako kappaletta (1-10): ", 1, 10)
    tuote = nayta[valinta - 1]
    tilaus.lisaa(tuote, maara)
    print(f"Lisätty: {maara} x {tuote.nimi}")


def nayta_tilaus(tilaus):
    """Tulostaa tilauksen rivit ja välisumman."""
    if tilaus.on_tyhja():
        print("Tilaus on tyhjä.")
        return
    print("\n--- TILAUKSESI ---")
    for tuote, maara in tilaus.rivit.items():
        print(f"{maara} x {tuote.nimi:<28} {tuote.hinta * maara:>6.2f} €")
    print(f"{'Välisumma':<32} {tilaus.välisumma():>6.2f} €")


def poista_tuote(tilaus):
    """Antaa käyttäjän poistaa yhden tuotteen tilauksesta."""
    if tilaus.on_tyhja():
        print("Tilaus on tyhjä.")
        return
    tuotteet = list(tilaus.rivit.keys())
    for numero, tuote in enumerate(tuotteet, start=1):
        print(f"{numero}. {tilaus.rivit[tuote]} x {tuote.nimi}")
    valinta = kysy_kokonaisluku("Minkä tuotteen poistat (0 = peruuta): ", 0, len(tuotteet))
    if valinta == 0:
        return
    tuote = tuotteet[valinta - 1]
    tilaus.poista(tuote)
    print(f"Poistettu yksi: {tuote.nimi}")


def laske_alennus(summa):
    """Palauttaa alennuksen euroina. Alennus annetaan, jos summa ylittää rajan."""
    if summa >= ALENNUSRAJA:
        return summa * ALENNUS_PROSENTTI / 100
    return 0.0


def maksa(tilaus):
    """Käsittelee maksun: alennus, kahvipavut, kuitti ja historian tallennus."""
    if tilaus.on_tyhja():
        print("Tilaus on tyhjä, ei voi maksaa.")
        return False

    summa = tilaus.välisumma()
    alennus = laske_alennus(summa)

    # Kahvipapujen tilanne luetaan tiedostosta
    pavut = lue_json(PAPU_TIEDOSTO, {"pavut": 0})["pavut"]
    ilmainen = None
    halvin = tilaus.halvin_juoma()
    if pavut >= ILMAINEN_PAPUJA and halvin is not None:
        vastaus = input(f"Sinulla on {pavut} kahvipapua. Käytetäänkö {ILMAINEN_PAPUJA} papua ja saat "
                        f"halvimman juoman ({halvin.nimi}) ilmaiseksi? (k/e): ").strip().lower()
        if vastaus == "k":
            ilmainen = halvin
            pavut -= ILMAINEN_PAPUJA

    ilmaisen_arvo = ilmainen.hinta if ilmainen else 0.0
    loppusumma = summa - alennus - ilmaisen_arvo

    # Uudet kahvipavut: yksi per ostettu juoma
    ansaitut = tilaus.juomien_maara()
    pavut += ansaitut

    # Kuitti
    aika = datetime.now().strftime("%d.%m.%Y %H:%M")
    print("\n==============================")
    print("      KAHVILA - KUITTI")
    print(f"      {aika}")
    print("==============================")
    for tuote, maara in tilaus.rivit.items():
        print(f"{maara} x {tuote.nimi:<24} {tuote.hinta * maara:>6.2f} €")
    print("------------------------------")
    print(f"{'Välisumma':<28} {summa:>6.2f} €")
    if alennus > 0:
        print(f"{'Alennus ' + str(ALENNUS_PROSENTTI) + ' %':<28} -{alennus:>5.2f} €")
    if ilmainen:
        print(f"{'Kahvipavuilla: ' + ilmainen.nimi:<28} -{ilmaisen_arvo:>5.2f} €")
    print(f"{'YHTEENSÄ':<28} {loppusumma:>6.2f} €")
    print(f"Ansaitsit {ansaitut} kahvipapua. Papuja yhteensä: {pavut}")
    print("==============================\n")

    # Tallennus: papujen tilanne ja tilaushistoria
    tallenna_json(PAPU_TIEDOSTO, {"pavut": pavut})
    historia = lue_json(HISTORIA_TIEDOSTO, [])
    historia.append({
        "aika": aika,
        "tuotteet": {tuote.nimi: maara for tuote, maara in tilaus.rivit.items()},
        "summa": round(loppusumma, 2),
    })
    tallenna_json(HISTORIA_TIEDOSTO, historia)
    return True


def nayta_historia():
    """Tulostaa aiemmat tilaukset ja niiden yhteissumman."""
    historia = lue_json(HISTORIA_TIEDOSTO, [])
    if not historia:
        print("Ei aiempia tilauksia.")
        return
    print("\n--- TILAUSHISTORIA ---")
    for numero, tilaus in enumerate(historia, start=1):
        tuotteet = ", ".join(f"{m} x {nimi}" for nimi, m in tilaus["tuotteet"].items())
        print(f"{numero}. {tilaus['aika']}: {tuotteet} = {tilaus['summa']:.2f} €")
    yhteensa = sum(tilaus["summa"] for tilaus in historia)
    print(f"Yhteensä {len(historia)} tilausta, {yhteensa:.2f} €")


def tulosta_valikko():
    """Tulostaa päävalikon."""
    print("\n===== KAHVILATILAUS =====")
    print("1. Näytä menu")
    print("2. Näytä vain vegaaniset tuotteet")
    print("3. Lisää tuote tilaukseen")
    print("4. Poista tuote tilauksesta")
    print("5. Näytä tilaus")
    print("6. Maksa ja tulosta kuitti")
    print("7. Näytä tilaushistoria")
    print("0. Lopeta")


def main():
    """Pääohjelma: lukee menun ja pyörittää päävalikkoa, kunnes käyttäjä lopettaa."""
    menu = lataa_menu(MENU_TIEDOSTO)
    if not menu:
        print("Ohjelmaa ei voi käyttää ilman menua.")
        return

    tilaus = Tilaus()
    print("Tervetuloa kahvilaan!")

    # Päävalikon silmukka
    while True:
        tulosta_valikko()
        valinta = kysy_kokonaisluku("Valinta: ", 0, 7)

        if valinta == 1:
            nayta_menu(menu)
        elif valinta == 2:
            nayta_menu(menu, vain_vegaaniset=True)
        elif valinta == 3:
            lisaa_tuote(menu, tilaus)
        elif valinta == 4:
            poista_tuote(tilaus)
        elif valinta == 5:
            nayta_tilaus(tilaus)
        elif valinta == 6:
            if maksa(tilaus):
                tilaus = Tilaus()  # Aloitetaan uusi tilaus maksun jälkeen
        elif valinta == 7:
            nayta_historia()
        elif valinta == 0:
            print("Kiitos käynnistä, näkemiin!")
            break


if __name__ == "__main__":
    main()
