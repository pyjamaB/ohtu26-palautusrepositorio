import unittest

from web_app import PELIMUODOT, create_app


class TestWebApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app("test-avain")
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_etusivu_nayttaa_pelimuodot(self):
        vastaus = self.client.get("/")

        self.assertEqual(vastaus.status_code, 200)
        sisalto = vastaus.get_data(as_text=True)
        for nimi in PELIMUODOT.values():
            self.assertIn(nimi, sisalto)
        self.assertIn("Valitse pelimuoto", sisalto)

    def test_kierros_toimii_kaikissa_pelimuodoissa(self):
        for pelimuoto in PELIMUODOT:
            with self.subTest(pelimuoto=pelimuoto):
                asiakas = self.app.test_client()
                aloitus = asiakas.post(
                    "/aloita",
                    data={"pelimuoto": pelimuoto},
                    follow_redirects=True,
                )
                self.assertEqual(aloitus.status_code, 200)

                siirrot = {"eka_siirto": "k"}
                if pelimuoto == "a":
                    siirrot["toka_siirto"] = "s"
                vastaus = asiakas.post("/kierros", data=siirrot, follow_redirects=True)

                self.assertEqual(vastaus.status_code, 200)
                sisalto = vastaus.get_data(as_text=True)
                self.assertIn("Kierros 2", sisalto)
                self.assertIn("Kivi", sisalto)

    def test_virheelliset_siirrot_eivat_muuta_tilannetta(self):
        self.client.post("/aloita", data={"pelimuoto": "a"})

        vastaus = self.client.post(
            "/kierros",
            data={"eka_siirto": "k", "toka_siirto": "virhe"},
            follow_redirects=True,
        )

        sisalto = vastaus.get_data(as_text=True)
        self.assertIn("Siirron pitää olla k, p tai s", sisalto)
        self.assertIn("Pelaaja 1</span>\n                        <strong>0", sisalto)

    def test_pelitilat_eristyvat_istuntojen_valilla(self):
        ensimmainen = self.app.test_client()
        toinen = self.app.test_client()
        ensimmainen.post("/aloita", data={"pelimuoto": "a"})
        ensimmainen.post(
            "/kierros",
            data={"eka_siirto": "k", "toka_siirto": "s"},
        )

        self.assertIn("<strong>1</strong>", ensimmainen.get("/").get_data(as_text=True))
        self.assertIn("Valitse pelimuoto", toinen.get("/").get_data(as_text=True))

    def test_nollaus_poistaa_pelin_tilan(self):
        self.client.post("/aloita", data={"pelimuoto": "a"})
        self.client.post(
            "/kierros",
            data={"eka_siirto": "k", "toka_siirto": "s"},
        )

        vastaus = self.client.post("/nollaa", follow_redirects=True)

        self.assertIn("Peli nollattu", vastaus.get_data(as_text=True))
        self.assertIn("Valitse pelimuoto", vastaus.get_data(as_text=True))

    def test_peli_paattyy_kolmeen_voittoon_ja_kahden_johtoon(self):
        self.client.post("/aloita", data={"pelimuoto": "a"})

        for _ in range(2):
            self.client.post("/kierros", data={"eka_siirto": "k", "toka_siirto": "s"})
        kesken = self.client.get("/").get_data(as_text=True)
        self.assertNotIn("Peli päättynyt", kesken)

        self.client.post("/kierros", data={"eka_siirto": "s", "toka_siirto": "k"})
        self.client.post("/kierros", data={"eka_siirto": "k", "toka_siirto": "s"})

        sivu = self.client.get("/").get_data(as_text=True)
        self.assertIn("Peli päättynyt", sivu)
        self.assertIn("Pelaaja 1 voitti ottelun", sivu)
        self.assertNotIn("Pelaa kierros", sivu)

        vastaus = self.client.post(
            "/kierros",
            data={"eka_siirto": "k", "toka_siirto": "s"},
            follow_redirects=True,
        )
        sisalto = vastaus.get_data(as_text=True)
        self.assertIn("Peli on jo päättynyt", sisalto)
        self.assertIn("<strong>3</strong>", sisalto)

    def test_peli_paattyy_toisen_pelaajan_kolmeen_voittoon_ja_johtoon(self):
        self.client.post("/aloita", data={"pelimuoto": "a"})
        for _ in range(2):
            self.client.post("/kierros", data={"eka_siirto": "s", "toka_siirto": "k"})

        kesken = self.client.get("/").get_data(as_text=True)
        self.assertNotIn("Peli päättynyt", kesken)

        self.client.post("/kierros", data={"eka_siirto": "k", "toka_siirto": "s"})
        self.client.post("/kierros", data={"eka_siirto": "s", "toka_siirto": "k"})

        sivu = self.client.get("/").get_data(as_text=True)
        self.assertIn("Peli päättynyt", sivu)
        self.assertIn("Pelaaja 2 voitti ottelun", sivu)
        self.assertNotIn("Pelaa kierros", sivu)

    def test_tuntematonta_pelimuotoa_ei_aloiteta(self):
        vastaus = self.client.post("/aloita", data={"pelimuoto": "x"}, follow_redirects=True)

        self.assertEqual(vastaus.status_code, 200)
        self.assertIn("Tuntematon pelimuoto", vastaus.get_data(as_text=True))
        self.assertIn("Valitse pelimuoto", vastaus.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()