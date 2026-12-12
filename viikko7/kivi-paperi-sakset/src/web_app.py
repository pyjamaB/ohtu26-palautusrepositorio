import os
import secrets

from flask import Flask, flash, redirect, render_template, request, session, url_for

from luo_peli import luo_peli
from tuomari import Tuomari


PELIMUODOT = {
    "a": "Ihminen vastaan ihminen",
    "b": "Ihminen vastaan tekoäly",
    "c": "Ihminen vastaan parannettu tekoäly",
}


class SelaimenPeli:
    def __init__(self, pelimuoto):
        self.pelimuoto = pelimuoto
        self.peli = luo_peli(pelimuoto)
        self.tuomari = Tuomari()
        self.viimeisin_kierros = None

    def pelaa_kierros(self, ekan_siirto, tokan_siirto=None):
        if self.peli.voittaja(self.tuomari) is not None:
            raise ValueError("Peli on jo päättynyt")

        self.peli.varmista_siirto(ekan_siirto)

        if self.pelimuoto == "a":
            self.peli.varmista_siirto(tokan_siirto)
        else:
            tokan_siirto = self.peli.anna_toisen_siirto(ekan_siirto)

        tulos = self.peli.kirjaa_kierros(ekan_siirto, tokan_siirto, self.tuomari)
        self.viimeisin_kierros = {
            "eka_siirto": ekan_siirto,
            "toka_siirto": tokan_siirto,
            "tulos": tulos,
        }
        return self.tiedot()

    def tiedot(self):
        voittaja = self.peli.voittaja(self.tuomari)
        return {
            "pelimuoto": self.pelimuoto,
            "pelimuodon_nimi": PELIMUODOT[self.pelimuoto],
            "paattynyt": voittaja is not None,
            "voittaja": voittaja,
            "pisteet": {
                "eka": self.tuomari.ekan_pisteet,
                "toka": self.tuomari.tokan_pisteet,
                "tasapelit": self.tuomari.tasapelit,
            },
            "viimeisin_kierros": self.viimeisin_kierros,
        }


def create_app(secret_key=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=secret_key or os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    pelit = {}

    def istunnon_peli():
        pelitunnus = session.get("pelitunnus")
        return pelit.get(pelitunnus)

    @app.get("/")
    def index():
        peli = istunnon_peli()
        return render_template(
            "index.html",
            pelimuodot=PELIMUODOT,
            peli=peli.tiedot() if peli else None,
        )

    @app.post("/aloita")
    def aloita():
        pelimuoto = request.form.get("pelimuoto")
        if pelimuoto not in PELIMUODOT:
            flash("Tuntematon pelimuoto.", "error")
            return redirect(url_for("index"))

        vanha_pelitunnus = session.get("pelitunnus")
        if vanha_pelitunnus:
            pelit.pop(vanha_pelitunnus, None)

        pelitunnus = secrets.token_urlsafe(24)
        pelit[pelitunnus] = SelaimenPeli(pelimuoto)
        session["pelitunnus"] = pelitunnus
        return redirect(url_for("index"))

    @app.post("/kierros")
    def pelaa_kierros():
        peli = istunnon_peli()
        if peli is None:
            flash("Aloita ensin uusi peli.", "error")
            return redirect(url_for("index"))

        try:
            tiedot = peli.pelaa_kierros(
                request.form.get("eka_siirto"),
                request.form.get("toka_siirto"),
            )
        except ValueError as virhe:
            flash(str(virhe), "error")
            return redirect(url_for("index"))

        return redirect(url_for("index"))

    @app.post("/nollaa")
    def nollaa():
        pelitunnus = session.pop("pelitunnus", None)
        if pelitunnus:
            pelit.pop(pelitunnus, None)
        flash("Peli nollattu.", "notice")
        return redirect(url_for("index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001)