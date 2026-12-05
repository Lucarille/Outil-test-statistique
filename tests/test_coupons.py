import random

import pytest
from scipy.stats import chisquare

from random_tester.tests_stat.coupons import longueurs_segments, probabilite_segment, analyser_coupons


def test_longueurs_segments_exemple_main():
    # Chaque segment s'arrête dès que les trois valeurs sont apparues.
    chiffres = [0, 1, 1, 2, 0, 0, 1, 2, 2, 1, 0]
    assert longueurs_segments(chiffres, 3) == [4, 4, 3]


def test_segment_incomplet_ignore():
    assert longueurs_segments([0, 1, 0, 1, 0], 3) == []


def test_probabilites_d2():
    assert probabilite_segment(2, 2) == pytest.approx(0.5)
    assert probabilite_segment(2, 3) == pytest.approx(0.25)
    assert probabilite_segment(2, 4) == pytest.approx(0.125)
    assert sum(probabilite_segment(2, r) for r in range(2, 40)) == pytest.approx(1.0)


def test_probabilites_segments_d3_totalisent_un():
    assert sum(probabilite_segment(3, r) for r in range(3, 60)) == pytest.approx(1.0)


@pytest.mark.parametrize("graine", [1, 2, 3, 4, 5])
def test_identique_a_scipy(graine):
    generateur = random.Random(graine)
    serie = [generateur.random() for _ in range(5000)]
    res = analyser_coupons(serie)
    ref = chisquare(res["observes"], res["attendus"])
    assert res["chi2"] == pytest.approx(ref.statistic)
    assert res["pvalue"] == pytest.approx(ref.pvalue)


def test_cycle_regulier_rejete():
    serie = [(c + 0.5) / 5 for c in [0, 1, 2, 3, 4] * 1000]
    assert analyser_coupons(serie)["aleatoire"] == False


def test_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(5000)]
        if not analyser_coupons(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10


def test_serie_qui_n_atteint_jamais_toutes_les_valeurs_rejetee():
    serie = [0.1, 0.9] * 2500  # Il manque trois valeurs sur les cinq possibles.
    assert analyser_coupons(serie)["aleatoire"] == False


def test_serie_trop_courte_refusee():
    with pytest.raises(ValueError, match="série est trop courte"):
        analyser_coupons([0.1, 0.9, 0.1], d=5)


def test_absence_de_segment_renvoie_une_borne_conservatrice():
    serie = [0.1, 0.3, 0.5, 0.7] * 10  # La cinquième classe n'apparaît jamais.

    resultat = analyser_coupons(serie, d=5)

    assert resultat["chi2"] is None
    assert resultat["ddl"] is None
    assert resultat["observes"] == []
    assert resultat["attendus"] == []
    assert resultat["pvalue"] == pytest.approx(5 * (1 - 1 / 5) ** len(serie))
    assert resultat["pvalue"] < 0.05
    assert resultat["aleatoire"] is False


def test_un_seul_segment_complet_est_insuffisant_pour_le_chi2():
    serie = [(c + 0.5) / 5 for c in range(5)]

    with pytest.raises(ValueError, match="série est trop courte"):
        analyser_coupons(serie, d=5)


def test_seize_segments_complets_permettent_un_test_apres_regroupement():
    segment = [(c + 0.5) / 5 for c in range(5)]
    serie = segment * 16

    resultat = analyser_coupons(serie, d=5)

    assert sum(resultat["observes"]) == 16
    assert len(resultat["observes"]) == 2
    assert all(effectif >= 5 for effectif in resultat["attendus"])


def test_segment_incomplet_final_ne_change_pas_l_analyse():
    segment = [(c + 0.5) / 5 for c in range(5)]
    serie = segment * 16

    resultat_sans_queue = analyser_coupons(serie, d=5)
    resultat_avec_queue = analyser_coupons(serie + [0.1, 0.1, 0.1], d=5)

    assert resultat_avec_queue == resultat_sans_queue


def test_probabilite_des_longueurs_regroupees_est_affectee_a_la_queue():
    segments = [[0, 1]] * 10 + [[0, 0, 1]] * 5 + [[0, 0, 0, 1]] * 5
    serie = [(chiffre + 0.5) / 2 for segment in segments for chiffre in segment]

    resultat = analyser_coupons(serie, d=2, t=4)

    assert resultat["observes"] == [10, 5, 5]
    assert resultat["attendus"] == pytest.approx([10, 5, 5])
