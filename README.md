# Kahvilatilaus

Tekstipohjainen kahvilan tilaussimulaattori Pythonilla. Ohjelmistoprojekti, Laurea, Python-kurssi.

Tekijä: Pavel Raskostov

## 1. Idea

Ohjelma on kuvitteellinen kahvila, jossa asiakas tekee tilauksen komentoriviltä. Idea tuli ryhmätyöstä, jossa vertailimme kahvilaketjuja. Siinä huomasimme, että vegaanisten tuotteiden löytäminen ja nopea tilaaminen ovat asiakkaalle tärkeitä. Siksi ohjelmassa voi katsoa myös vain vegaaniset tuotteet.

### Mitä ohjelma tekee

- Lukee kahvilan menun `menu.json`-tiedostosta.
- Näyttää koko menun tai vain vegaaniset tuotteet.
- Antaa käyttäjän lisätä tuotteita tilaukseen, poistaa niitä ja katsoa tilauksen.
- Laskee hinnan. Jos summa on vähintään 15 €, asiakas saa 10 % alennuksen.
- Kerää kanta-asiakkaalle kahvipapuja: yksi papu jokaisesta juomasta. 20 papua = yksi ilmainen juoma.
- Tulostaa kuitin ja tallentaa tilaushistorian `tilaushistoria.json`-tiedostoon.
- Näyttää aiemmat tilaukset.

### Miten ohjelma toteutetaan

| Kurssilla opittu asia | Missä käytetään |
|---|---|
| Aliohjelmat | Jokainen toiminto on oma funktionsa, esim. `lisaa_tuote`, `maksa`, `nayta_menu` |
| Luokat | `Tuote` ja `Tilaus` |
| Silmukat | Päävalikon `while`-silmukka ja tulostukset |
| Listat ja sanakirjat | Menun tuotteet ovat listassa, tilaus on sanakirja (tuote → määrä) |
| Listakoosteet, `sum`, `min`, `lambda` | Menun lataus, summan lasku, halvimman juoman haku |
| JSON-tiedostot | Menu, tilaushistoria ja kahvipavut |
| Poikkeusten käsittely | `try/except` virheellisille syötteille ja puuttuville tiedostoille |

## 2. Suunnittelu: vuokaavio

![Ohjelman vuokaavio](vuokaavio.png)

Vuokaavion lähdekoodi on tiedostossa `vuokaavio.mmd` (Mermaid).

## 3. Käynnistysohje

Tarvitset Python 3:n (versio 3.8 tai uudempi). Muita kirjastoja ei tarvita.

1. Lataa tai kloonaa tämä repository.
2. Avaa kansio terminaalissa tai Visual Studio Codessa.
3. Käynnistä ohjelma komennolla:

```
python kahvila.py
```

Jos `python` ei toimi, kokeile `python3 kahvila.py`.

### Käyttö

Valitse päävalikosta numero ja paina Enter:

```
1. Näytä menu
2. Näytä vain vegaaniset tuotteet
3. Lisää tuote tilaukseen
4. Poista tuote tilauksesta
5. Näytä tilaus
6. Maksa ja tulosta kuitti
7. Näytä tilaushistoria
0. Lopeta
```

### Esimerkkiajo

```
===== KAHVILATILAUS =====
Valinta: 3
Valitse tuotteen numero (0 = peruuta): 3
Montako kappaletta (1-10): 2
Lisätty: 2 x Caffe Latte

==============================
      KAHVILA - KUITTI
==============================
2 x Caffe Latte                 9.80 €
------------------------------
Välisumma                       9.80 €
YHTEENSÄ                        9.80 €
Ansaitsit 2 kahvipapua. Papuja yhteensä: 2
==============================
```

## 4. Videodemo

Video: https://youtu.be/ocWpm-Ctfjo

## 5. Tiedostot

| Tiedosto | Sisältö |
|---|---|
| `kahvila.py` | Ohjelman koodi |
| `menu.json` | Kahvilan menu (hinnat ovat esimerkkihintoja) |
| `vuokaavio.png`, `vuokaavio.mmd` | Vuokaavio |
| `tilaushistoria.json`, `kahvipavut.json` | Syntyvät ohjelman käytössä |

## 6. Tekoälyn käyttö

Ohjelman ideoinnissa, koodin luonnostelussa ja README-tiedoston kirjoittamisessa käytettiin apuna Claude-tekoälyä (Anthropic). Tekijä on käynyt koodin läpi ja testannut sen.
