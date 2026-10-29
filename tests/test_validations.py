import random

import pytest

from random_tester.tests_stat.chi2 import analyser_chi2, calculer_chi2_general
from random_tester.tests_stat.coupons import analyser_coupons
from random_tester.tests_stat.courses import analyser_courses
from random_tester.tests_stat.ecarts import analyser_ecarts
from random_tester.tests_stat.equidistribution import analyser_equidistribution
from random_tester.tests_stat.ks import analyser_ks, calculer_pvalue_ks
from random_tester.tests_stat.poker import analyser_poker
from random_tester.tests_stat.serial import analyser_serial
from random_tester.tests_stat.chi2 import analyser_chi2


@pytest.mark.parametrize("valeur", [float("nan"), float("inf"), -float("inf"), True, "0.5"])
def test_serie_refuse_valeurs_non_finies_ou_non_numeriques(valeur):
    with pytest.raises(ValueError):
        analyser_ks([valeur])


@pytest.mark.parametrize("serie", [[], [-0.1], [1.0], [0.2, float("nan")]])
def test_ks_refuse_serie_vide_ou_hors_intervalle(serie):
    with pytest.raises(ValueError):
        analyser_ks(serie)


def test_ks_refuse_seuil_invalide():
    with pytest.raises(ValueError):
        analyser_ks([0.2, 0.8], alpha=1)
    with pytest.raises(ValueError):
        calculer_pvalue_ks(0.2, 0)


def test_chi2_refuse_parametres_invalides():
    with pytest.raises(ValueError):
        analyser_chi2([0.2, 0.8], k=1)
    with pytest.raises(ValueError):
        analyser_chi2([0.2, 0.8], alpha=0)
    with pytest.raises(ValueError):
        calculer_chi2_general([1, 2], [1, 0])


def test_equidistribution_refuse_nombre_de_classes_invalide():
    with pytest.raises(ValueError):
        analyser_equidistribution([0.2, 0.8], d=1)


def test_serial_refuse_serie_sans_paire_complete():
    with pytest.raises(ValueError):
        analyser_serial([0.2])


def test_serial_ignore_la_derniere_valeur_sans_paire():
    serie = []
    for paire in ((0.1, 0.1), (0.1, 0.6), (0.6, 0.1), (0.6, 0.6)):
        serie.extend(paire * 5)
    serie.append(0.3)

    resultat = analyser_serial(serie, d=2)

    assert sum(resultat["observes"]) == 20


def test_poker_refuse_une_main_incomplete():
    with pytest.raises(ValueError):
        analyser_poker([0.2], d=2, taille_main=2)


def test_poker_ignore_les_valeurs_ne_completant_pas_une_main():
    serie = [0.1, 0.1] * 5 + [0.1, 0.6] * 5 + [0.8]

    resultat = analyser_poker(serie, d=2, taille_main=2)

    assert resultat["observes"] == [5, 5]


def test_ecarts_refuse_bornes_et_seuil_invalides():
    with pytest.raises(ValueError):
        analyser_ecarts([0.2, 0.8], -0.1, 0.5)
    with pytest.raises(ValueError):
        analyser_ecarts([0.2, 0.8], 0.0, 0.5, t=0)


def test_courses_refuse_seuil_invalide():
    with pytest.raises(ValueError):
        analyser_courses([0.2] * 4000, alpha=1)


def test_coupons_refuse_parametres_invalides():
    with pytest.raises(ValueError):
        analyser_coupons([0.2, 0.8], d=1)
    with pytest.raises(ValueError):
        analyser_coupons([0.2, 0.8], d=2, t=2)


def test_analyses_partagent_les_champs_de_decision():
    generateur = random.Random(2026)
    serie = [generateur.random() for _ in range(5000)]
    analyses = (
        analyser_chi2(serie),
        analyser_ks(serie),
        analyser_equidistribution(serie),
        analyser_serial(serie),
        analyser_poker(serie),
        analyser_ecarts(serie),
        analyser_courses(serie),
        analyser_coupons(serie),
    )

    for resultat in analyses[:-2]:
        assert 0 <= resultat["pvalue"] <= 1
        assert type(resultat["aleatoire"]) is bool

    resultat_courses = analyses[-2]
    assert type(resultat_courses["aleatoire"]) is bool
    for direction in ("croissantes", "decroissantes"):
        assert 0 <= resultat_courses[direction]["pvalue"] <= 1
        assert type(resultat_courses[direction]["aleatoire"]) is bool

    resultat_coupons = analyses[-1]
    assert 0 <= resultat_coupons["pvalue"] <= 1
    assert type(resultat_coupons["aleatoire"]) is bool
