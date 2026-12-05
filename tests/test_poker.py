import random

import pytest
from scipy.stats import chisquare

from random_tester.tests_stat.poker import classer_mains, probabilites_poker, analyser_poker


def test_classer_mains_exemple_main():
    mains = [1, 2, 3, 4, 5,   1, 1, 2, 3, 4,   7, 7, 7, 7, 7]
    # Les trois mains ont respectivement 5, 4 et 1 valeurs distinctes.
    assert classer_mains(mains, 5) == [1, 0, 0, 1, 1]


def test_probabilites_poker_valeurs_connues():
    p = probabilites_poker(10, 5)
    assert sum(p) == pytest.approx(1.0)
    assert p[4] == pytest.approx(0.3024)  # Les cinq valeurs sont différentes.
    assert p[0] == pytest.approx(0.0001)  # Les cinq valeurs sont identiques.


def test_poker_avec_moins_de_classes_que_de_cartes():
    probas = probabilites_poker(2, 5)

    assert len(probas) == 2
    assert probas == pytest.approx([1 / 16, 15 / 16])


def test_classer_mains_ignore_la_main_incomplete():
    assert classer_mains([0, 1, 2, 2, 3, 99], taille_main=5) == [0, 0, 0, 1, 0]


def test_poker_refuse_un_effectif_attendu_trop_petit_apres_regroupement():
    serie = [0.1] * (5 * 5)

    with pytest.raises(ValueError, match="Effectif attendu trop petit"):
        analyser_poker(serie, d=2, taille_main=5)


@pytest.mark.parametrize(("d", "taille_main"), [(2, 5), (3, 5), (5, 3), (10, 5)])
def test_probabilites_poker_totalisent_un(d, taille_main):
    assert sum(probabilites_poker(d, taille_main)) == pytest.approx(1.0)


@pytest.mark.parametrize("graine", [1, 2, 3, 4, 5])
def test_identique_a_scipy(graine):
    generateur = random.Random(graine)
    serie = [generateur.random() for _ in range(10000)]
    res = analyser_poker(serie)
    ref = chisquare(res["observes"], res["attendus"])
    assert res["chi2"] == pytest.approx(ref.statistic)
    assert res["pvalue"] == pytest.approx(ref.pvalue)


def test_mains_toutes_differentes_rejetees():
    serie = [(c + 0.5) / 10 for c in [0, 1, 2, 3, 4] * 2000]
    assert analyser_poker(serie)["aleatoire"] == False


def test_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(5000)]
        if not analyser_poker(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10
