from tuomari import Tuomari

class KiviPaperiSakset:
    VOITTOON_TARVITTAVAT_PISTEET = 3
    VOITTOON_TARVITTAVA_ERO = 2

    def pelaa(self):
        tuomari = Tuomari()

        ekan_siirto = self._ensimmaisen_siirto()
        tokan_siirto = self._toisen_siirto(ekan_siirto)

        while self._onko_ok_siirto(ekan_siirto) and self._onko_ok_siirto(tokan_siirto):
            self.kirjaa_kierros(ekan_siirto, tokan_siirto, tuomari)
            print(tuomari)

            voittaja = self.voittaja(tuomari)
            if voittaja is not None:
                nimi = "Ensimmäinen" if voittaja == "eka" else "Toinen"
                print(f"{nimi} pelaaja voitti ottelun kahden voiton johdolla!")
                break

            ekan_siirto = self._ensimmaisen_siirto()
            tokan_siirto = self._toisen_siirto(ekan_siirto)

        print("Kiitos!")
        print(tuomari)

    def _ensimmaisen_siirto(self):
        return input("Ensimmäisen pelaajan siirto: ")

    def kirjaa_kierros(self, ekan_siirto, tokan_siirto, tuomari):
        self.varmista_siirto(ekan_siirto)
        self.varmista_siirto(tokan_siirto)

        ekan_pisteet = tuomari.ekan_pisteet
        tokan_pisteet = tuomari.tokan_pisteet
        tasapelit = tuomari.tasapelit
        tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)

        if tuomari.tasapelit > tasapelit:
            return "tasapeli"
        if tuomari.ekan_pisteet > ekan_pisteet:
            return "eka"
        if tuomari.tokan_pisteet > tokan_pisteet:
            return "toka"

    def voittaja(self, tuomari):
        if tuomari.ekan_pisteet >= self.VOITTOON_TARVITTAVAT_PISTEET and tuomari.ekan_pisteet - tuomari.tokan_pisteet >= self.VOITTOON_TARVITTAVA_ERO:
            return "eka"
        if tuomari.tokan_pisteet >= self.VOITTOON_TARVITTAVAT_PISTEET and tuomari.tokan_pisteet - tuomari.ekan_pisteet >= self.VOITTOON_TARVITTAVA_ERO:
            return "toka"
        return None

    def varmista_siirto(self, siirto):
        if not self._onko_ok_siirto(siirto):
            raise ValueError("Siirron pitää olla k, p tai s")

    # tämän metodin toteutus vaihtelee eri pelityypeissä
    def _toisen_siirto(self, ensimmaisen_siirto):
        raise Exception("Tämä metodi pitää korvata aliluokassa")

    def anna_toisen_siirto(self, ensimmaisen_siirto):
        return self._toisen_siirto(ensimmaisen_siirto)

    def _onko_ok_siirto(self, siirto):
        return siirto == "k" or siirto == "p" or siirto == "s"