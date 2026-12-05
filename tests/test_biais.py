import pytest

from random_tester.sources import BIAIS
from random_tester.sources.biais import motif_periodique, repetitions, valeurs_inegales
from random_tester.sources.generateurs import python_random


@pytest.fixture
def serie():
    return python_random(20000, 1)


@pytest.mark.parametrize("nom", sorted(BIAIS))
def test_intensite_nulle_rend_la_serie_intacte(nom, serie):
    assert BIAIS[nom](serie, 0, 3) == serie


@pytest.mark.parametrize("nom", sorted(BIAIS))
def test_serie_d_origine_non_modifiee(nom, serie):
    copie = list(serie)
    BIAIS[nom](serie, 0.5, 3)
    assert serie == copie


@pytest.mark.parametrize("nom", sorted(BIAIS))
def test_resultat_reste_dans_l_intervalle(nom, serie):
    resultat = BIAIS[nom](serie, 0.7, 3)
    assert len(resultat) == len(serie)
    assert all(0 <= x < 1 for x in resultat)


@pytest.mark.parametrize("nom", sorted(BIAIS))
def test_reproductible_avec_la_meme_graine(nom, serie):
    assert BIAIS[nom](serie, 0.3, 9) == BIAIS[nom](serie, 0.3, 9)


@pytest.mark.parametrize("nom", sorted(BIAIS))
@pytest.mark.parametrize("intensite", [-0.1, 1.5, float("nan"), True, "0.5"])
def test_intensite_invalide_refusee(nom, serie, intensite):
    with pytest.raises(ValueError):
        BIAIS[nom](serie, intensite, 0)


def test_valeurs_inegales_proportion_de_la_moitie_basse(serie):
    # Avec une intensité e, la moitié basse reçoit environ (1 + e) / 2 des valeurs.
    resultat = valeurs_inegales(serie, 0.4, 2)
    proportion = sum(x < 0.5 for x in resultat) / len(resultat)
    assert proportion == pytest.approx(0.7, abs=0.02)


def test_valeurs_inegales_intensite_maximale(serie):
    assert all(x < 0.5 for x in valeurs_inegales(serie, 1, 2))


def test_repetitions_intensite_maximale_donne_une_serie_constante(serie):
    assert set(repetitions(serie, 1, 2)) == {serie[0]}


def test_repetitions_proportion_de_valeurs_repetees(serie):
    resultat = repetitions(serie, 0.3, 2)
    repetees = sum(resultat[i] == resultat[i - 1] for i in range(1, len(resultat)))
    assert repetees / (len(resultat) - 1) == pytest.approx(0.3, abs=0.02)


def test_motif_periodique_intensite_maximale(serie):
    resultat = motif_periodique(serie, 1, 2, periode=7)
    assert resultat[:7] == resultat[7:14] == resultat[14:21]
    assert len(set(resultat)) == 7


def test_motif_periodique_refuse_une_periode_trop_courte(serie):
    with pytest.raises(ValueError):
        motif_periodique(serie, 0.5, 2, periode=1)
