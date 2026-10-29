import random

import pytest
from scipy.stats import chisquare

from random_tester.tests_stat.serial import compter_paires, analyser_serial


def test_compter_paires_exemple_main():
    # On obtient ici chacune des quatre paires possibles une fois.
    assert compter_paires([0, 0, 0, 1, 1, 0, 1, 1], 2) == [1, 1, 1, 1]


def test_serial_refuse_un_effectif_attendu_inferieur_a_cinq():
    serie_trop_courte = [0.1, 0.1] * 19
    with pytest.raises(ValueError, match="Effectif attendu trop petit"):
        analyser_serial(serie_trop_courte, d=2)


def test_serial_accepte_le_minimum_de_paires():
    serie = []
    for paire in ((0.1, 0.1), (0.1, 0.6), (0.6, 0.1), (0.6, 0.6)):
        serie.extend(paire * 5)

    resultat = analyser_serial(serie, d=2)

    assert resultat["observes"] == [5, 5, 5, 5]
    assert resultat["attendus"] == [5.0] * 4
    assert resultat["ddl"] == 3


@pytest.mark.parametrize("graine", [1, 2, 3, 4, 5])
def test_identique_a_scipy(graine):
    random.seed(graine)
    serie = [random.random() for _ in range(5000)]
    res = analyser_serial(serie, d=8)
    ref = chisquare(res["observes"])
    assert res["chi2"] == pytest.approx(ref.statistic)
    assert res["pvalue"] == pytest.approx(ref.pvalue)
    assert res["ddl"] == 63


def test_valeurs_repetees_par_deux_rejetees():
    # En répétant chaque valeur, on ne forme que des paires identiques.
    random.seed(42)
    serie = []
    for _ in range(2500):
        u = random.random()
        serie += [u, u]
    assert analyser_serial(serie)["aleatoire"] == False


def test_taux_de_fausses_alarmes():
    random.seed(2026)
    rejets = 0
    for _ in range(300):
        serie = [random.random() for _ in range(5000)]
        if not analyser_serial(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10
