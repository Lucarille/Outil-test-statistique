import random

import pytest
from scipy.stats import chisquare

from random_tester.tests_stat.courses import (
    analyser_courses,
    compter_courses,
    probabilite_course,
)


EXEMPLE_COURS = [
    valeur / 10
    for valeur in [1, 3, 8, 7, 5, 2, 6, 7, 1, 6, 4, 3, 6, 7, 9, 6]
]


def test_compter_courses_exemple_des_notes_de_cours():
    assert compter_courses(EXEMPLE_COURS, "croissante") == [2, 1, 1, 1]
    assert compter_courses(EXEMPLE_COURS, "decroissante") == [3, 2, 0, 1]


def test_premiere_observation_de_chaque_nouvelle_course_est_ignoree():
    assert compter_courses([0.3, 0.4, 0.1, 0.2], "croissante") == [1, 1]


def test_courses_lineaires_egalites_et_sequence_monotone():
    assert compter_courses([0.1, 0.2, 0.1], "croissante") == [0, 1]
    assert compter_courses([0.1, 0.2, 0.2, 0.3], "croissante") == [1, 1]
    assert compter_courses([i / 10 for i in range(10)], "croissante") == [0] * 9 + [1]


@pytest.mark.parametrize(
    ("longueur", "probabilite"),
    [(1, 1 / 2), (2, 1 / 3), (3, 1 / 8), (4, 1 / 30)],
)
def test_probabilite_exacte_d_une_course(longueur, probabilite):
    assert probabilite_course(longueur) == pytest.approx(probabilite)


def test_probabilites_de_course_somment_a_un_par_telescopage():
    assert sum(probabilite_course(r) for r in range(1, 100)) == pytest.approx(1.0)


def test_analyse_chi2_separee_pour_les_deux_directions():
    generateur = random.Random(12)
    serie = [generateur.random() for _ in range(5000)]

    resultat = analyser_courses(serie)

    assert set(resultat) == {
        "statistique", "pvalue", "aleatoire", "direction_retenue",
        "croissantes", "decroissantes",
    }
    for direction in ("croissantes", "decroissantes"):
        analyse = resultat[direction]
        assert 0 <= analyse["pvalue"] <= 1
        assert analyse["ddl"] == len(analyse["observes"]) - 1
        assert sum(analyse["observes"]) == analyse["nombre_courses"]
        assert sum(analyse["attendus"]) == pytest.approx(analyse["nombre_courses"])
        reference = chisquare(analyse["observes"], analyse["attendus"])
        assert analyse["chi2"] == pytest.approx(reference.statistic)
        assert analyse["pvalue"] == pytest.approx(reference.pvalue)


def test_pvalue_globale_corrigee_par_bonferroni():
    # Deux tests : la p-value globale vaut deux fois la plus petite des deux, au plus 1.
    for graine in range(20):
        generateur = random.Random(graine)
        serie = [generateur.random() for _ in range(5000)]

        resultat = analyser_courses(serie)

        p_croissantes = resultat["croissantes"]["pvalue"]
        p_decroissantes = resultat["decroissantes"]["pvalue"]
        assert resultat["pvalue"] == pytest.approx(min(1.0, 2 * min(p_croissantes, p_decroissantes)))
        assert resultat["aleatoire"] == (resultat["pvalue"] >= 0.05)
        retenue = resultat["direction_retenue"]
        assert resultat[retenue]["pvalue"] == min(p_croissantes, p_decroissantes)
        assert resultat["statistique"] == resultat[retenue]["chi2"]


def test_serie_monotone_par_morceaux_rejetee():
    # Des montées régulières de 10 valeurs : bien trop de longues courses croissantes.
    serie = [((i % 10) + 0.5) / 10 for i in range(10000)]
    assert analyser_courses(serie)["aleatoire"] is False


def test_analyse_refuse_un_nombre_insuffisant_de_courses():
    with pytest.raises(ValueError, match="trop courte"):
        analyser_courses([0.2] * 10)


def test_direction_invalide_refusee():
    with pytest.raises(ValueError, match="direction"):
        compter_courses([0.1, 0.2], "stable")


def test_taux_de_fausses_alarmes():
    # Grâce à la correction de Bonferroni, le verdict global reste près de 5 %.
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(5000)]
        if not analyser_courses(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10
