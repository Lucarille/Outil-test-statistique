import pytest

from random_tester.commun import en_chiffres, stirling2


def test_en_chiffres():
    assert en_chiffres([0.05, 0.15, 0.95], 10) == [0, 1, 9]


def test_en_chiffres_refuse_valeur_hors_intervalle():
    with pytest.raises(ValueError):
        en_chiffres([0.5, 1.0], 10)
    with pytest.raises(ValueError):
        en_chiffres([-0.1], 10)


def test_en_chiffres_refuse_serie_vide():
    with pytest.raises(ValueError):
        en_chiffres([], 10)


def test_stirling2_valeurs_connues():
    assert stirling2(5, 1) == 1
    assert stirling2(5, 2) == 15
    assert stirling2(5, 3) == 25
    assert stirling2(5, 4) == 10
    assert stirling2(5, 5) == 1


def test_stirling2_cas_limites():
    assert stirling2(0, 0) == 1
    assert stirling2(5, 0) == 0
    assert stirling2(3, 4) == 0


@pytest.mark.parametrize(("n", "k"), [(-1, 0), (3, -1), (True, 1), (3, 1.5)])
def test_stirling2_refuse_parametres_invalides(n, k):
    with pytest.raises(ValueError):
        stirling2(n, k)
