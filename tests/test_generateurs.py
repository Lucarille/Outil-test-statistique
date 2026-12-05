import pytest

from random_tester.sources import BONS, DEFECTUEUX, REPRODUCTIBLES
from random_tester.sources.generateurs import (
    carre_du_milieu,
    congruentiel_bits_faibles,
    congruentiel_courte_periode,
    randu,
)
from random_tester.tests_stat.serial import analyser_serial_3d

TOUS = {**BONS, **DEFECTUEUX}


@pytest.mark.parametrize("nom", sorted(TOUS))
def test_valeurs_dans_l_intervalle(nom):
    serie = TOUS[nom](5000, 3)
    assert len(serie) == 5000
    assert all(type(x) is float and 0 <= x < 1 for x in serie)


@pytest.mark.parametrize("nom", sorted(REPRODUCTIBLES))
def test_meme_graine_meme_serie(nom):
    assert REPRODUCTIBLES[nom](1000, 7) == REPRODUCTIBLES[nom](1000, 7)


@pytest.mark.parametrize("nom", ["python_random", "numpy_pcg64", "randu"])
def test_autre_graine_autre_serie(nom):
    assert TOUS[nom](1000, 7) != TOUS[nom](1000, 8)


def test_secrets_n_est_pas_reproductible():
    assert "secrets" not in REPRODUCTIBLES
    assert BONS["secrets"](1000) != BONS["secrets"](1000)


@pytest.mark.parametrize("nom", sorted(TOUS))
def test_parametres_invalides_refuses(nom):
    with pytest.raises(ValueError):
        TOUS[nom](0, 1)
    with pytest.raises(ValueError):
        TOUS[nom](10, -1)


def test_randu_premieres_valeurs_calculees_a_la_main():
    # Graine 0 -> départ x0 = 1 ; x1 = 65539, x2 = 65539^2 mod 2^31 = 393225.
    assert randu(2, 0) == [65539 / 2 ** 31, 393225 / 2 ** 31]


def test_randu_relation_entre_trois_valeurs_successives():
    # Le défaut de RANDU : x(k+2) = 6 x(k+1) - 9 x(k) (mod 2^31).
    m = 2 ** 31
    x = [round(v * m) for v in randu(100, 5)]
    assert all(x[k + 2] == (6 * x[k + 1] - 9 * x[k]) % m for k in range(98))


def test_randu_detecte_par_le_test_en_trois_dimensions():
    assert analyser_serial_3d(randu(30000, 4))["aleatoire"] is False


def test_courte_periode_se_repete_tous_les_4096_nombres():
    serie = congruentiel_courte_periode(10000, 5)
    assert serie[:4096] == serie[4096:8192]
    assert len(set(serie)) == 4096


def test_bits_faibles_se_repete_tous_les_256_nombres():
    serie = congruentiel_bits_faibles(1000, 5)
    assert serie[:256] == serie[256:512]


def test_carre_du_milieu_exemple_calcule_a_la_main():
    # Graine 0 -> x0 = 100000 ; 100000^2 = 010000000000, chiffres du milieu 000000.
    assert carre_du_milieu(3, 0) == [0.0, 0.0, 0.0]


def test_carre_du_milieu_finit_par_tourner_en_rond():
    serie = carre_du_milieu(30000, 1)
    assert len(set(serie)) < 1000
