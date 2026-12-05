import random

import pytest
from scipy.stats import chisquare

from random_tester.tests_stat.serial import (
    analyser_serial,
    analyser_serial_3d,
    compter_paires,
    compter_tuples,
)


def randu(n, graine):
    """Générateur RANDU d'IBM : x(k+1) = 65539 x(k) mod 2^31, célèbre pour ses triplets sur 15 plans."""
    valeurs = []
    x = graine
    for _ in range(n):
        x = (65539 * x) % 2 ** 31
        valeurs.append(x / 2 ** 31)
    return valeurs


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
    generateur = random.Random(graine)
    serie = [generateur.random() for _ in range(5000)]
    res = analyser_serial(serie, d=8)
    ref = chisquare(res["observes"])
    assert res["chi2"] == pytest.approx(ref.statistic)
    assert res["pvalue"] == pytest.approx(ref.pvalue)
    assert res["ddl"] == 63


def test_valeurs_repetees_par_deux_rejetees():
    # En répétant chaque valeur, on ne forme que des paires identiques.
    generateur = random.Random(42)
    serie = []
    for _ in range(2500):
        u = generateur.random()
        serie += [u, u]
    assert analyser_serial(serie)["aleatoire"] == False


def test_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(5000)]
        if not analyser_serial(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10


# Test des séries en trois dimensions (triplets).

def test_compter_tuples_en_paires_identique_a_compter_paires():
    chiffres = [0, 0, 0, 1, 1, 0, 1, 1, 1]
    assert compter_tuples(chiffres, 2, dimension=2) == compter_paires(chiffres, 2)


def test_compter_tuples_triplets_exemple_main():
    # Triplets (0,0,1) -> case 1, (1,1,0) -> case 6 ; la valeur finale isolée est ignorée.
    assert compter_tuples([0, 0, 1, 1, 1, 0, 1], 2, dimension=3) == [0, 1, 0, 0, 0, 0, 1, 0]


def test_serial_3d_identique_a_scipy():
    generateur = random.Random(3)
    serie = [generateur.random() for _ in range(30000)]
    res = analyser_serial_3d(serie)
    ref = chisquare(res["observes"])
    assert res["chi2"] == pytest.approx(ref.statistic)
    assert res["pvalue"] == pytest.approx(ref.pvalue)
    assert res["ddl"] == 12 ** 3 - 1
    assert res["dimension"] == 3


def test_serial_3d_refuse_une_serie_trop_courte():
    generateur = random.Random(3)
    serie = [generateur.random() for _ in range(20000)]
    with pytest.raises(ValueError, match="Effectif attendu trop petit"):
        analyser_serial_3d(serie)


@pytest.mark.parametrize("graine", [123456789, 987654321, 4053])
def test_randu_echoue_aux_triplets(graine):
    serie = randu(30000, graine)
    assert analyser_serial_3d(serie)["aleatoire"] is False


def test_serial_3d_bon_generateur_passe():
    generateur = random.Random(11)
    serie = [generateur.random() for _ in range(30000)]
    assert analyser_serial_3d(serie)["aleatoire"] is True


def test_serial_3d_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(150):
        serie = [generateur.random() for _ in range(26000)]
        if not analyser_serial_3d(serie)["aleatoire"]:
            rejets += 1
    assert rejets / 150 <= 0.12
