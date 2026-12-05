import random

import pytest
from scipy.stats import chisquare

from random_tester.tests_stat.ecarts import calculer_ecarts, analyser_ecarts


def test_calculer_ecarts_exemple_main():
    serie = [0.1, 0.9, 0.1, 0.1, 0.9, 0.9, 0.1]
    assert calculer_ecarts(serie, 0.0, 0.5) == [1, 0, 2]


def test_calculer_ecarts_ignore_les_intervalles_incomplets():
    assert calculer_ecarts([0.9, 0.9, 0.1, 0.9], 0.0, 0.5) == []


def test_calculer_ecarts_ignore_le_dernier_ecart_incomplet():
    assert calculer_ecarts([0.1, 0.9, 0.1, 0.9, 0.9], 0.0, 0.5) == [1]


def test_borne_haute_est_exclue_de_l_intervalle():
    assert calculer_ecarts([0.5, 0.0, 0.9, 0.0], 0.0, 0.5) == [1]


@pytest.mark.parametrize("graine", [1, 2, 3, 4, 5])
def test_identique_a_scipy(graine):
    generateur = random.Random(graine)
    serie = [generateur.random() for _ in range(5000)]
    res = analyser_ecarts(serie)
    ref = chisquare(res["observes"], res["attendus"])
    assert res["chi2"] == pytest.approx(ref.statistic)
    assert res["pvalue"] == pytest.approx(ref.pvalue)


def test_alternance_reguliere_rejetee():
    serie = [0.1, 0.9] * 2500
    assert analyser_ecarts(serie)["aleatoire"] == False


def test_intervalle_invalide_refuse():
    with pytest.raises(ValueError):
        analyser_ecarts([0.1, 0.2], 0.0, 1.0)


def test_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(5000)]
        if not analyser_ecarts(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10
