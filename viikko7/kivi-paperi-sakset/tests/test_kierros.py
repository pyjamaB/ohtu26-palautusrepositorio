import unittest
from unittest.mock import patch

from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from tuomari import Tuomari


class TestKierros(unittest.TestCase):
    def setUp(self):
        self.peli = KPSPelaajaVsPelaaja()
        self.tuomari = Tuomari()

    def aseta_tilanne(self, ekan_voittoja, tokan_voittoja):
        for _ in range(ekan_voittoja):
            self.peli.kirjaa_kierros("k", "s", self.tuomari)
        for _ in range(tokan_voittoja):
            self.peli.kirjaa_kierros("s", "k", self.tuomari)

    def test_kaikki_siirtoparit(self):
        siirtoparit = (
            ("k", "k", "tasapeli"),
            ("k", "p", "toka"),
            ("k", "s", "eka"),
            ("p", "k", "eka"),
            ("p", "p", "tasapeli"),
            ("p", "s", "toka"),
            ("s", "k", "toka"),
            ("s", "p", "eka"),
            ("s", "s", "tasapeli"),
        )

        for ekan_siirto, tokan_siirto, odotettu_tulos in siirtoparit:
            with self.subTest(eka=ekan_siirto, toka=tokan_siirto):
                tuomari = Tuomari()
                tulos = self.peli.kirjaa_kierros(ekan_siirto, tokan_siirto, tuomari)

                self.assertEqual(tulos, odotettu_tulos)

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

    def test_eka_pelaaja_voittaa_tilanteessa_3_1(self):
        self.aseta_tilanne(3, 1)
        self.assertEqual(self.peli.voittaja(self.tuomari), "eka")

    def test_toka_pelaaja_voittaa_tilanteessa_1_3(self):
        self.aseta_tilanne(1, 3)
        self.assertEqual(self.peli.voittaja(self.tuomari), "toka")

    def test_peli_ei_paaty_ennen_kolmea_voittoa(self):
        self.aseta_tilanne(2, 0)
        self.assertIsNone(self.peli.voittaja(self.tuomari))

    def test_peli_ei_paaty_kolmen_voiton_jalkeen_ilman_kahta_johtoa(self):
        self.aseta_tilanne(3, 2)
        self.assertIsNone(self.peli.voittaja(self.tuomari))

    def test_peli_ei_paaty_yhden_voiton_johdolla(self):
        self.aseta_tilanne(4, 3)
        self.assertIsNone(self.peli.voittaja(self.tuomari))

    def test_peli_paattyy_kun_kolme_voittoa_ja_kahden_johto_tayttyvat(self):
        self.aseta_tilanne(4, 2)
        self.assertEqual(self.peli.voittaja(self.tuomari), "eka")

    def test_komentorivipeli_paattyy_kun_johto_on_kaksi_voittoa(self):
        syotteet = ["k", "s", "k", "s", "s", "k", "k", "s"]

        with patch("builtins.input", side_effect=syotteet) as syote, patch("builtins.print"):
            self.peli.pelaa()

        self.assertEqual(syote.call_count, 8)


if __name__ == "__main__":
    unittest.main()