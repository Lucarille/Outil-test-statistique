import random

import pytest
from scipy.stats import kstest

from random_tester.tests_stat.ks import calculer_ks, calculer_pvalue_ks, analyser_ks


# Quelques exemples pour vérifier le calcul de D.

def test_ks_exemple_main():
    assert calculer_ks([0.1, 0.4, 0.5, 0.9]) == pytest.approx(0.25)


def test_ks_une_seule_valeur():
    assert calculer_ks([0.5]) == pytest.approx(0.5)


def test_ks_une_valeur_a_zero_atteint_la_borne_superieure():
    assert calculer_ks([0.0]) == pytest.approx(1.0)


def test_ks_avec_valeurs_identiques():
    assert calculer_ks([0.5, 0.5]) == pytest.approx(0.5)


def test_ks_serie_parfaitement_reguliere():
    # Ces valeurs sont régulièrement espacées : D vaut alors 1/(2n).
    assert calculer_ks([0.125, 0.375, 0.625, 0.875]) == pytest.approx(0.125)


def test_ks_ordre_des_valeurs_sans_importance():
    assert calculer_ks([0.9, 0.1, 0.5, 0.4]) == pytest.approx(0.25)


# Vérifie le comportement de la p-value.

def test_pvalue_ecart_nul():
    # Sans écart entre les distributions, la p-value vaut 1.
    assert calculer_pvalue_ks(0.0, 100) == pytest.approx(1.0)


def test_pvalue_ecart_enorme():
    assert calculer_pvalue_ks(0.5, 1000) < 1e-10


def test_pvalue_diminue_quand_d_augmente():
    assert calculer_pvalue_ks(0.10, 100) < calculer_pvalue_ks(0.05, 100)


# Compare le résultat à celui de SciPy.

@pytest.mark.parametrize("graine", [1, 2, 3, 4, 5])
def test_resultats_identiques_a_scipy(graine):
    generateur = random.Random(graine)
    serie = [generateur.random() for _ in range(1000)]
    resultat = analyser_ks(serie)
    reference = kstest(serie, "uniform")

    assert resultat["d"] == pytest.approx(reference.statistic)
    assert resultat["pvalue"] == pytest.approx(reference.pvalue)


# Le test doit repérer une distribution déformée.

def test_serie_biaisee_est_rejetee():
    generateur = random.Random(42)
    serie = [generateur.random() ** 2 for _ in range(1000)]
    assert analyser_ks(serie)["aleatoire"] == False


def test_serie_uniforme_passe():
    generateur = random.Random(42)
    serie = [generateur.random() for _ in range(1000)]
    assert analyser_ks(serie)["aleatoire"] == True


def test_seuil_alpha_est_respecte():
    generateur = random.Random(42)
    serie = [generateur.random() for _ in range(1000)]
    pvalue = analyser_ks(serie)["pvalue"]
    assert analyser_ks(serie, alpha=pvalue + 0.01)["aleatoire"] == False


# Le taux de rejet d'une série uniforme doit rester proche de 5 %.

def test_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(1000)]
        if not analyser_ks(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10
