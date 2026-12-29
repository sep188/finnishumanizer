import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyysi
import argumentti
import koheesio
import profiili
import rakenne
import rytmi
import juoni  # noqa: E402
import runko
import sanasto
from mittarit import mittaa
from morfologia import jasennin
from teksti import jasenna, kappaleet, lauseet

J = jasennin()
VOIKKO = unittest.skipUnless(J, "Voikko ei ole käytössä")


def lue(polku):
    return (ROOT / polku).read_text(encoding="utf-8")


NOKIA = lue("examples/before.md")
AHO = lue("tests/tekstit/aho.txt")
LAKI = lue("tests/tekstit/perustuslaki.txt")
HUONO = ("Kesätyö oli kiva. Kesätyö oli kaupassa. Kesätyö oli kesällä. Siellä oli paljon asiakkaita ja se oli kiireinen ja aina piti "
         "tehdä kaikkea ja pomo sanoi että pitää tehdä nopeammin ja me tehtiin ja sit se loppu.\n\n"
         "Kaikki nuoret tarvitsevat kesätyön. Siksi kunnan pitää maksaa enemmän.\n\n"
         "Kesätyö oli kaupassa ja siellä oli kiva olla kesällä.")


def tunnukset(teksti, moduuli, *args):
    return {x[2] for x in moduuli.loydokset(jasenna(teksti, J), *args)}


class Teksti(unittest.TestCase):
    def test_virkkeet_ja_kappaleet(self):
        self.assertEqual(len(lauseet("Hinta oli esim. 5,5 euroa. Se nousi 3.4.2025 klo 12.30. Miksi?")), 3)
        s = "---\ntitle: moi\n---\n# Otsikko\nAlku on aina\nhankala.\n\n> Lainaus\n\n```\nkoodi\n```\n\nLoppu."
        self.assertEqual([k for _, k in kappaleet(s)], ["Alku on aina hankala.", "Loppu."])
        self.assertEqual([r for r, _ in kappaleet(s)], [5, 14])


class Moduulit(unittest.TestCase):
    def test_rytmi(self):
        tasainen = mittaa(jasenna("Koira juoksi eilen pihalla. " * 8, J))
        vaihteleva = mittaa(jasenna("Koira juoksi. Se juoksi pihan poikki, hyppäsi aidan yli ja katosi naapurin metsään ennen kuin ehdin huutaa. Hiljaista. " * 4, J))
        self.assertEqual(tasainen["virke, vaihtelukerroin"], 0)
        self.assertGreater(vaihteleva["virke, vaihtelukerroin"], 0.5)
        self.assertGreater(vaihteleva["virke, peräkkäisero"], tasainen["virke, peräkkäisero"])
        self.assertIn("52", tunnukset("Koira juoksi. Koira haukkui. Koira nukkui. Koira söi.", rytmi))

    def test_argumentit(self):
        self.assertIn("54", tunnukset("Kaikki nuoret vihaavat lukemista. Kirjat ovat kalliita.", argumentti))
        self.assertIn("58", tunnukset("Tutkimusten mukaan kahvi piristää. Juon sitä itse.", argumentti))
        self.assertNotIn("58", tunnukset("Tutkimusten mukaan kahvi piristää (Laine 2020). Juon sitä itse.", argumentti))

    def test_koheesio(self):
        self.assertIn("61", tunnukset("Kaupunki korjaa vanhan sillan ensi kesänä.\n\nKoirat haukkuvat pihalla aamulla.\n\nEnsi kesänä kaupunki korjaa vanhan sillan.", koheesio))
        self.assertIn("60", tunnukset("Kaupunki korjaa sillan.\n\nHän osti leivän ja lähti…", koheesio))

    def test_kappalerakenne(self):
        self.assertIn("53", tunnukset("Hinta nousi eilen. Siksi myynti laski.\n\nSade alkoi. Siksi ottelu peruttiin.\n\nJuna myöhästyi. Siksi kokous siirtyi.", rakenne))

    @VOIKKO
    def test_sanasto(self):
        d = mittaa(jasenna("Talossa asutaan. Taloon muutetaan. Talosta lähdettiin, ja minä itkin. " * 4, J))
        self.assertGreater(d["passiivi, % persoonamuodoista"], 50)
        self.assertGreater(d["1. persoona, % persoonamuodoista"], 0)

    @VOIKKO
    def test_perusmuodot_monimuotoisuudessa(self):
        lemmat = [v.muodot for k in jasenna("Talossa talosta taloon talolla.", J) for v in k][0]
        self.assertEqual({m.lemma for m in lemmat if m}, {"talo"})
        self.assertEqual(sanasto.mattr(["a", "b"] * 60), sanasto.mattr(["a", "b"] * 600))


class Profiilit(unittest.TestCase):
    def test_profiilit(self):
        p = profiili.profiilit()
        self.assertIn("yleinen", p["lajit"])
        self.assertEqual(p["raja"], "2023-01-01")
        for d in p["lajit"].values():
            self.assertGreaterEqual(d["tekstejä"], 40)
            for q in d["arvot"].values():
                self.assertEqual(q, sorted(q))
        for laji, d in json.loads(lue("aineisto/lahteet.json"))["lajit"].items():
            self.assertLess(d["loppu"], "2023-01-01", laji)


class Rungot(unittest.TestCase):
    def test_runko(self):
        for sanoja in (130, 300, 900):
            r = runko.valitse(sanoja, 1)
            self.assertEqual(r, runko.valitse(sanoja, 1))
            self.assertLess(abs(runko.pituus(r) - sanoja), 0.25 * sanoja)
            self.assertIn(f"{len(r)} kappaletta", runko.kuvaa(r))


class Juoni(unittest.TestCase):
    YHTENAINEN = ("Karl Fazer perusti tehtaan Punavuoreen. Tehtaan tontilla oli Karlin veljen Maxin tukkuliike. Max takasi Karlin lainan. "
                  "Laina maksettiin takaisin, kun tehdas alkoi viedä makeisia. Makeisia ostettiin Marokossa. Marokon jälkeen Karl myi niitä Ceyloniin.")
    HAJANAINEN = ("Koiran ehtii ulkoiluttaa lounaalla. Hissi maksoi 15, 20 ja 35 markkaa. Uuden työntekijän voi olla vaikea päästä porukkaan. "
                  "Vuonna 1908 satoi 14 kertaa. Läppäri odottaa pöydällä. Niska kipeytyy helposti.")

    def osat(self, teksti):
        return analyysi.analysoi_teksti(teksti)[0]

    def test_yhtenainen_ja_hajanainen(self):
        if not self.osat("Talo.")[0][0].muodot:
            self.skipTest("Voikko puuttuu")
        self.assertEqual(juoni.irralliset(self.osat(self.YHTENAINEN)), [])
        self.assertGreaterEqual(len(juoni.irralliset(self.osat(self.HAJANAINEN))), 5)
        self.assertIn("lukulista", "\n".join(juoni.raportti(self.osat(self.HAJANAINEN))))

    def test_yleispuhe_alkuperaisesta(self):
        if not self.osat("Talo.")[0][0].muodot:
            self.skipTest("Voikko puuttuu")
        uusi = "Uuden työntekijän on vaikea päästä porukkaan. Max takasi Karlin lainan."
        self.assertEqual([v.teksti for v in juoni.kierratetyt(self.osat(self.HAJANAINEN), self.osat(uusi))], [uusi.split(". ")[0] + "."])

    def test_luku(self):
        self.assertEqual(juoni.LUKU.findall("191 000 ihmistä, 28,5 prosenttia, 1945–1947"), ["191 000", "28,5", "1945–1947"])


class Raportti(unittest.TestCase):
    def raportti(self, teksti, **k):
        return analyysi.raportti(teksti, profiili=k.pop("profiili", "yleinen"), **k)

    def test_nokia(self):
        r = self.raportti(NOKIA)
        for odotettu in ("K5 euromerkki", "#23 täytefraasi", "#24 geneerinen lopetus", "#20 mainossävy", "K3 r5"):
            self.assertIn(odotettu, r)
        self.assertLess(len(r), 2500)

    def test_hyva_ihmisteksti_menee_lapi(self):
        for teksti in (AHO, lue("examples/after.md")):
            r = self.raportti(teksti)
            self.assertNotIn("Vahvat kaavat", r)
            self.assertNotIn("Kirjoitusasu", r)
        self.assertNotIn("Tarkista kohdat", self.raportti(AHO))
        self.assertIn("tavallisella alueella", self.raportti(AHO))

    def test_heikko_ihmisteksti(self):
        r = self.raportti(HUONO)
        self.assertIn("Tarkista kohdat", r)
        for tunnus in ("#52", "#54"):
            self.assertIn(tunnus, r)

    def test_tekoalyteksti(self):
        osumia = [self.raportti(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "benchmark/before").iterdir())]
        self.assertEqual(len(osumia), 24)
        self.assertGreater(sum("Poikkeaa" in r or "Tarkista kohdat" in r or "kaavat" in r for r in osumia), 20)
        self.assertLess(max(map(len, osumia)), 4500)

    def test_viitteinen_essee(self):
        essee = ("Suomalaisten lukutaito on heikentynyt (Leino ym. 2019). Koska koulu ei yksin riitä, kodin merkitys korostuu "
                 "(Virtanen 2020, 14). ”Lukeminen alkaa kotona”, Virtanen kirjoittaa. Tulos ei kuitenkaan todista syytä, sillä "
                 "aineistossa oli vain 312 vastaajaa. Mielestäni tutkimusta pitää siis jatkaa.\n\n") * 3
        r = self.raportti(essee)
        self.assertNotIn("#58", r)

    def test_pitka_ja_lyhyt(self):
        self.assertIn("Lyhyt teksti", self.raportti("Tämä on testi."))
        pitka = "\n\n".join([AHO] * 20)
        self.assertLess(len(self.raportti(pitka)), 6000)

    def test_tyhja(self):
        for s in ("", "  \n", "123", "# Otsikko", "```\nkoodi\n```"):
            with self.assertRaises(ValueError):
                self.raportti(s)

    def test_ilman_voikkoa(self):
        r = self.raportti(AHO, voikko=False)
        self.assertIn("Voikko", r)
        self.assertIn("Kartta", r)


class Vertailu(unittest.TestCase):
    def test_ennallaan(self):
        self.assertEqual(analyysi.vertailu(NOKIA, NOKIA), "Teksti on täysin ennallaan.")

    def test_faktat_ja_heikennykset(self):
        r = analyysi.vertailu(lue("examples/after.md"), lue("examples/error.md"))
        self.assertIn("luvut, lisätty: 1981", r)
        r = analyysi.vertailu("Yhtiö voi luopua hankkeesta. Hinta on 5 euroa. | a |", "Yhtiö luopuu hankkeesta, ja siksi on syytä huomata, että se tekee sen pian ihan varmasti. Hinta on 5 euroa. | a |")
        for odotettu in ("varmuussanoja 1 → 0", "syysanoja 0 → 1", "piteni", "uusi osuma 23", "ennallaan 1"):
            self.assertIn(odotettu, r)
        self.assertIn("lainaukset, kadonnut", analyysi.vertailu("Hän sanoi: ”En tule.” Se riitti.", "Hän sanoi: ”En ehkä tule.” Se riitti."))

    def test_esimerkki_pysyy_juonessa(self):
        osat = analyysi.analysoi_teksti(lue("examples/after.md"))[0]
        if not osat[0][0].muodot:
            self.skipTest("Voikko puuttuu")
        self.assertEqual(juoni.irralliset(osat), [])


class Ohjeet(unittest.TestCase):
    def test_kaikki_kohdat_loytyvat(self):
        for n in [*map(str, range(1, 64)), *(f"K{i}" for i in range(1, 11))]:
            t = analyysi.ohjeet([n])
            self.assertRegex(t.split("\n")[0], rf"^#+ {n}\b")
            self.assertEqual(len(re.findall(r"^#{2,3} K?\d+\b", t, re.M)), 1, n)
        with self.assertRaises(ValueError):
            analyysi.ohjeet(["99"])

    def test_raportin_viittaukset(self):
        viitatut = {n for pari in analyysi.VIHJEET.values() for v in pari if v for n in re.findall(r"\b(K?\d+)(?=[,)])", v)}
        analyysi.ohjeet(sorted(viitatut))


class OmaProfiili(unittest.TestCase):
    def setUp(self):
        koti = tempfile.TemporaryDirectory()
        self.addCleanup(koti.cleanup)
        self.koti = Path(koti.name)
        self.kanta = self.koti / ".finnishumanizer" / "profiili.sqlite3"

    def aja(self, *args, skripti="profiili", teksti="", ok=True, ilman_kirjastoja=False):
        cmd = [sys.executable, "-IB", "-X", "utf8", *(["-S"] if ilman_kirjastoja else [])]
        r = subprocess.run([*cmd, str(ROOT / f"scripts/{skripti}.py"), *args], env=dict(os.environ, HOME=str(self.koti), USERPROFILE=str(self.koti)),
                           input=teksti, capture_output=True, encoding="utf-8", cwd=self.koti)
        self.assertEqual(r.returncode, 0 if ok else 2, r.stderr)
        return r.stdout if ok else r.stderr

    def naytteet(self, n):
        osat = AHO.split("\n\n")
        polut = []
        for i in range(n):
            p = self.koti / f"oma {i}.md"
            p.write_text("\n\n".join(osat[i % len(osat):] + osat[:i % len(osat)]) + f"\n\nTämä on näyte {i}.", encoding="utf-8")
            polut.append(str(p))
        return polut

    def test_ilman_profiilia(self):
        self.assertIn("Ei tyyliprofiilia", self.aja("näytä"))
        self.assertIn("Teksti:", self.aja("-", skripti="analyysi", teksti="Tämä on testi.", ilman_kirjastoja=True))
        self.assertFalse(self.kanta.exists())
        self.assertNotIn("Profiili:", self.aja("-", "--ilman", skripti="analyysi", teksti=AHO))

    def test_yksi_ja_kymmenen_naytetta(self):
        polut = self.naytteet(11)
        self.aja("lisää", polut[0])
        yksi = self.aja("-", skripti="analyysi", teksti=AHO)
        self.assertIn("1 omaa näytettä", yksi)
        self.assertIn("epävarma", self.aja("näytä"))
        self.assertNotIn("omaa näytettä", self.aja("-", "--yleinen", skripti="analyysi", teksti=AHO))
        self.aja("lisää", *polut[1:10], "--piirre", "suora")
        kymmenen = self.aja("-", skripti="analyysi", teksti=AHO)
        paino = [int(re.search(r"paino (\d+) %", t)[1]) for t in (yksi, kymmenen)]
        self.assertLess(paino[0] + 15, paino[1])
        self.assertIn("suora", kymmenen)
        self.aja("lisää", polut[10], ok=False)
        self.aja("poista", "2")
        self.aja("poista", "2", ok=False)
        self.aja("lisää", polut[10])
        self.assertIn("#11 ", self.aja("listaa"))
        self.aja("nollaa")
        self.assertIn("Ei tyyliprofiilia", self.aja("näytä"))

    def test_yksityisyys(self):
        self.aja("lisää", "-", teksti="Salainenesimerkki on täällä.")
        self.assertNotIn(b"Salainenesimerkki", self.kanta.read_bytes())
        self.aja("-", skripti="analyysi", teksti="Salainenesimerkki toimii.")
        if os.name == "posix":
            self.assertEqual(self.kanta.stat().st_mode & 0o777, 0o600)
            for p in (self.koti / ".cache/finnishumanizer").iterdir():
                self.assertEqual(p.stat().st_mode & 0o777, 0o600)
        self.kanta.write_bytes(b"rikki")
        self.aja("-", "--yleinen", skripti="analyysi", teksti="Tämä toimii.")
        self.assertIn("error", self.aja("-", skripti="analyysi", teksti="Tämä toimii.", ok=False))

    def test_duplikaatti_ja_tyhja(self):
        for s in ("", "123", "# Otsikko\n```\nkoodi\n```"):
            self.aja("lisää", "-", teksti=s, ok=False)
        self.aja("lisää", "-", teksti="Tämä on oma teksti.")
        self.aja("lisää", "-", teksti="TÄMÄ on  oma teksti!", ok=False)
        self.assertIn("1/10", self.aja("näytä"))

    def test_vanha_kanta_ja_komento(self):
        import sqlite3
        self.kanta.parent.mkdir()
        with closing(sqlite3.connect(self.kanta)) as db, db:
            db.execute("CREATE TABLE nayte (id INTEGER PRIMARY KEY AUTOINCREMENT, tunnus TEXT UNIQUE, data TEXT)")
            db.execute("INSERT INTO nayte(tunnus,data) VALUES ('x', ?)", (json.dumps({"sanat": 200, "arvot": {}, "piirteet": ["suora"]}),))
        self.assertIn("Versiossa 5", self.aja("näytä"))
        r = self.aja("analysoi", "-", teksti=AHO)
        self.assertIn("Kartta", r)
        self.assertNotIn("omaa näytettä", r)

    def test_kutistus(self):
        yleinen = profiili.yleinen()["arvot"]["virke, keskipituus"]
        def oma(n, sanat=400):
            d = {i: {"sanat": sanat, "arvot": {"virke, keskipituus": 30.0}} for i in range(n)}
            return profiili.yhdista(d)[0]["virke, keskipituus"]
        keskit = [yleinen[2], oma(1, 100)[2], oma(1)[2], oma(3)[2], oma(10)[2], 30.0]
        self.assertEqual(keskit, sorted(keskit))
        self.assertLess(oma(10)[4] - oma(10)[0], yleinen[4] - yleinen[0])


if __name__ == "__main__":
    unittest.main()
