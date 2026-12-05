import pytest

from random_tester.banc import analyser_par_blocs, appliquer_tests, verdict_global
from random_tester.banc import campagnes, export
from random_tester.sources.generateurs import congruentiel_courte_periode, python_random, randu
from random_tester.tests_stat import TESTS
from random_tester.tests_stat.chi2 import analyser_chi2


def resultat(pvalue):
    return {"pvalue": pvalue, "aleatoire": pvalue >= 0.05, "erreur": None}


# Verdict global

def test_bonferroni_divise_le_seuil_par_le_nombre_de_tests():
    resultats = {f"t{i}": resultat(0.5) for i in range(9)}
    assert verdict_global(resultats)["seuil"] == pytest.approx(0.05 / 9)


def test_une_pvalue_de_2_pourcent_rejette_sans_correction_mais_pas_avec_bonferroni():
    resultats = {f"t{i}": resultat(0.5) for i in range(8)}
    resultats["t8"] = resultat(0.02)
    assert verdict_global(resultats, correction="aucune")["aleatoire"] is False
    assert verdict_global(resultats, correction="bonferroni")["aleatoire"] is True


def test_une_pvalue_minuscule_rejette_dans_les_deux_cas():
    resultats = {f"t{i}": resultat(0.5) for i in range(8)}
    resultats["t8"] = resultat(1e-6)
    for correction in ("aucune", "bonferroni"):
        verdict = verdict_global(resultats, correction=correction)
        assert verdict["aleatoire"] is False
        assert verdict["rejete_par"] == ["t8"]


def test_les_tests_non_appliques_ne_comptent_pas():
    resultats = {"a": resultat(0.5), "b": {"pvalue": None, "aleatoire": None, "erreur": "trop court"}}
    verdict = verdict_global(resultats)
    assert verdict["tests_appliques"] == 1
    assert verdict["seuil"] == pytest.approx(0.05)
    assert verdict["non_appliques"] == ["b"]


def test_aucun_test_applique_refuse():
    with pytest.raises(ValueError):
        verdict_global({"a": {"pvalue": None, "aleatoire": None, "erreur": "trop court"}})


def test_correction_inconnue_refusee():
    with pytest.raises(ValueError):
        verdict_global({"a": resultat(0.5)}, correction="holm")


# Appliquer les tests

def test_appliquer_tests_sur_une_bonne_serie():
    resultats = appliquer_tests(python_random(30000, 1))
    assert set(resultats) == set(TESTS)
    assert all(r["erreur"] is None and 0 <= r["pvalue"] <= 1 for r in resultats.values())


def test_un_test_inapplicable_ne_bloque_pas_les_autres():
    resultats = appliquer_tests(python_random(1000, 1))     # trop court pour les triplets
    assert resultats["serial_3d"]["erreur"] is not None
    assert resultats["chi2"]["erreur"] is None


@pytest.mark.parametrize("serie", [[], [0.5, 1.5], [0.2, -0.1]])
def test_serie_invalide_refusee_tout_de_suite(serie):
    with pytest.raises(ValueError):
        appliquer_tests(serie)


def test_randu_rejete_par_le_verdict_global():
    verdict = verdict_global(appliquer_tests(randu(30000, 3)))
    assert verdict["aleatoire"] is False
    assert "serial_3d" in verdict["rejete_par"]


# Analyse par morceaux

def test_par_blocs_bonne_serie_acceptee():
    resultat_blocs = analyser_par_blocs(python_random(20000, 4), analyser_chi2, nb_blocs=10)
    assert resultat_blocs["aleatoire"] is True
    assert len(resultat_blocs["pvalues_blocs"]) == 10
    assert resultat_blocs["taille_bloc"] == 2000


def test_par_blocs_pvalue_calculee_a_la_main():
    # 0 rejet sur 10 morceaux : probabilité d'au moins 0 rejet = 1.
    # Sinon : P(au moins 1 rejet) = 1 - 0,95^10.
    def faux_test(bloc, alpha):
        return {"pvalue": 0.01 if bloc[0] < 0.5 else 0.9}
    serie = [0.1] * 100 + [0.9] * 900                       # 1 morceau sur 10 « rejeté »
    resultat_blocs = analyser_par_blocs(serie, faux_test, nb_blocs=10)
    assert resultat_blocs["statistique"] == 1
    assert resultat_blocs["pvalue"] == pytest.approx(1 - 0.95 ** 10)


def test_par_blocs_generateur_a_courte_periode_rejete():
    from random_tester.tests_stat.serial import analyser_serial
    serie = congruentiel_courte_periode(40000, 1)
    assert analyser_par_blocs(serie, analyser_serial, nb_blocs=10)["aleatoire"] is False


def test_par_blocs_serie_trop_courte_refusee():
    with pytest.raises(ValueError):
        analyser_par_blocs([0.5], analyser_chi2, nb_blocs=10)


# Campagnes (petites, pour rester rapides)

def test_mesurer_compte_les_rejets():
    mesure = campagnes.mesurer(lambda r: randu(30000, r), repetitions=3)
    assert mesure["repetitions"] == 3
    assert mesure["par_test"]["serial_3d"] == {"rejets": 3, "appliques": 3, "taux": 1.0}
    assert mesure["global"]["bonferroni"]["taux"] == 1.0


def test_campagne_reproductible():
    a = campagnes.faux_positifs(n=5000, repetitions=3)
    b = campagnes.faux_positifs(n=5000, repetitions=3)
    assert a == b


def test_bonferroni_reduit_les_fausses_alarmes():
    mesure = campagnes.faux_positifs(n=30000, repetitions=40)["python_random"]
    assert mesure["global"]["bonferroni"]["taux"] <= mesure["global"]["aucune"]["taux"]
    assert mesure["global"]["bonferroni"]["taux"] <= 0.10


def test_puissance_matrice_et_intensite_minimale():
    resultats = campagnes.puissance(n=30000, repetitions=3, intensites=(0.0, 0.2))
    assert set(resultats) == {"valeurs_inegales", "repetitions", "motif_periodique"}
    matrice = campagnes.matrice(resultats, 0.2)
    assert matrice["valeurs_inegales"]["chi2"] == 1.0          # défaut énorme, toujours vu
    assert matrice["repetitions"]["poker"] == 1.0
    minimale = campagnes.intensite_minimale(resultats)
    assert minimale["valeurs_inegales"]["chi2"] == 0.2


def test_export_ecrit_tous_les_fichiers(tmp_path):
    faux = campagnes.faux_positifs(n=30000, repetitions=2)
    defectueux = campagnes.generateurs_defectueux(n=30000, repetitions=1)
    puissance = campagnes.puissance(n=30000, repetitions=2, intensites=(0.0, 0.05))
    matrice = campagnes.matrice(puissance, 0.05)
    export.ecrire_csv(tmp_path, faux, defectueux, puissance, matrice, campagnes.intensite_minimale(puissance))
    export.graphique_faux_positifs(tmp_path / "fp.png", faux)
    export.graphique_puissance(tmp_path / "p.png", puissance)
    export.graphique_matrice(tmp_path / "m.png", matrice, defectueux, 0.05)
    noms = {f.name for f in tmp_path.iterdir()}
    assert {"faux_positifs.csv", "generateurs_defectueux.csv", "puissance.csv",
            "matrice_test_biais.csv", "intensite_minimale.csv", "fp.png", "p.png", "m.png"} <= noms
