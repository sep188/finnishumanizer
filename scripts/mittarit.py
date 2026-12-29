"""Kokoaa viiden moduulin mittarit yhdeksi sanakirjaksi. Nimet ovat samat kuin references/profiilit.json:ssa."""
import argumentti
import koheesio
import rakenne
import rytmi
import sanasto

MODUULIT = {"rytmi": rytmi, "argumentaatio": argumentti, "sanasto": sanasto, "kappaleet": rakenne, "ajatuskulku": koheesio}


def mittaa(osat, rajat=(5, 21)):
    if not osat:
        raise ValueError("Tekstissä ei ole analysoitavaa proosaa.")
    ulos = rytmi.mittaa(osat, rajat)
    for nimi, moduuli in MODUULIT.items():
        if nimi != "rytmi":
            ulos |= moduuli.mittaa(osat)
    return ulos
