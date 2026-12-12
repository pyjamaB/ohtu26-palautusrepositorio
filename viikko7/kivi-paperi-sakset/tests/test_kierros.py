import unittest
from unittest.mock import patch

from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from tuomari import Tuomari


class TestKierros(unittest.TestCase):
    def setUp(self):
        self.peli = KPSPelaajaVsPelaaja()
        self.tuomari = Tuomari()

    def test_eka_pelaaja_voittaa(self):
        tulos = self.peli.kirjaa_kierros("k", "s", self.tuomari)

        self.assertEqual(tulos, "eka")
        self.assertEqual(self.tuomari.ekan_pisteet, 1)

    def test_tasapeli(self):
        tulos = self.peli.kirjaa_kierros("p", "p", self.tuomari)

        self.assertEqual(tulos, "tasapeli")
        self.assertEqual(self.tuomari.tasapelit, 1)

    def test_toka_pelaaja_voittaa(self):
        tulos = self.peli.kirjaa_kierros("s", "k", self.tuomari)

        self.assertEqual(tulos, "toka")
        self.assertEqual(self.tuomari.tokan_pisteet, 1)

    def test_virheelliset_siirrot_eivat_muuta_pisteita(self):
        for ekan_siirto, tokan_siirto in (("x", "k"), ("k", "x")):
            with self.subTest(ekan_siirto=ekan_siirto, tokan_siirto=tokan_siirto):
                with self.assertRaises(ValueError):
                    self.peli.kirjaa_kierros(ekan_siirto, tokan_siirto, self.tuomari)

        self.assertEqual(self.tuomari.ekan_pisteet, 0)
        self.assertEqual(self.tuomari.tokan_pisteet, 0)
        self.assertEqual(self.tuomari.tasapelit, 0)

    def test_peli_paattyy_ensimmaisen_pelaajan_viidenteen_voittoon(self):
        for _ in range(5):
            self.peli.kirjaa_kierros("k", "s", self.tuomari)

        self.assertEqual(self.peli.voittaja(self.tuomari), "eka")

    def test_peli_paattyy_toisen_pelaajan_viidenteen_voittoon(self):
        for _ in range(5):
            self.peli.kirjaa_kierros("s", "k", self.tuomari)

        self.assertEqual(self.peli.voittaja(self.tuomari), "toka")

    def test_komentorivipeli_ei_kysy_siirtoja_viidennen_voiton_jalkeen(self):
        syotteet = [siirto for _ in range(5) for siirto in ("k", "s")]

        with patch("builtins.input", side_effect=syotteet) as syote, patch("builtins.print"):
            self.peli.pelaa()

        self.assertEqual(syote.call_count, 10)


if __name__ == "__main__":
    unittest.main()