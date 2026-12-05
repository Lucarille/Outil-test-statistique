import random
from fractions import Fraction

import pytest
from scipy.stats import chisquare

from random_tester.tests_stat.chi2 import analyser_chi2
from random_tester.tests_stat.equidistribution import analyser_equidistribution


# Exemple dont on peut vérifier les comptes à la main.

def test_equidistribution_exemple_main():
    effectifs = [5, 2, 8, 5]
    serie = [
        (classe + 0.5) / 4
        for classe, effectif in enumerate(effectifs)
        for _ in range(effectif)
    ]
    resultat = analyser_equidistribution(serie, d=4)

    assert resultat["compteur"] == effectifs
    assert resultat["chi2"] == pytest.approx(3.6)
    assert resultat["ddl"] == 3
    assert resultat["aleatoire"] == True


def test_equidistribution_parfaite():
    serie = [(classe + 0.5) / 10 for classe in range(10) for _ in range(5)]
    resultat = analyser_equidistribution(serie, d=10)
    assert resultat["compteur"] == [5] * 10
    assert resultat["chi2"] == 0.0


def test_limites_de_classes_sont_affectees_a_la_classe_superieure():
    serie = [Fraction(i, 10) for i in range(10) for _ in range(5)]

    resultat = analyser_equidistribution(serie, d=10)

    assert resultat["compteur"] == [5] * 10


def test_equidistribution_refuse_un_effectif_attendu_inferieur_a_cinq():
    with pytest.raises(ValueError, match="inférieur à 5"):
        analyser_equidistribution([0.1] * 19, d=4)


# Les résultats doivent correspondre à ceux de SciPy.

@pytest.mark.parametrize("graine", [1, 2, 3, 4, 5])
def test_resultats_identiques_a_scipy(graine):
    generateur = random.Random(graine)
    serie = [generateur.random() for _ in range(2000)]
    resultat = analyser_equidistribution(serie, d=10)
    reference = chisquare(resultat["compteur"])

    assert resultat["chi2"] == pytest.approx(reference.statistic)
    assert resultat["pvalue"] == pytest.approx(reference.pvalue)


# L'équidistribution revient ici au même calcul que le chi carré.

def test_meme_resultat_que_le_chi2():
    generateur = random.Random(7)
    serie = [generateur.random() for _ in range(1000)]
    equi = analyser_equidistribution(serie, d=10)
    chi2 = analyser_chi2(serie, k=10)
    assert equi["chi2"] == pytest.approx(chi2["chi2"])
    assert equi["pvalue"] == pytest.approx(chi2["pvalue"])


# Vérifie qu'un biais de distribution est détecté.

def test_serie_biaisee_est_rejetee():
    generateur = random.Random(42)
    serie = [generateur.random() ** 2 for _ in range(2000)]
    assert analyser_equidistribution(serie)["aleatoire"] == False


def test_serie_uniforme_passe():
    generateur = random.Random(42)
    serie = [generateur.random() for _ in range(2000)]
    assert analyser_equidistribution(serie)["aleatoire"] == True


def test_serie_parfaitement_reguliere_passe():
    # Ce test ne tient pas compte de l'ordre des valeurs.
    serie = [(i + 0.5) / 2000 for i in range(2000)]
    assert analyser_equidistribution(serie)["aleatoire"] == True


# Le taux de rejet reste proche du seuil choisi.

def test_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(2000)]
        if not analyser_equidistribution(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10
