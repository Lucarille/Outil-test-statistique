import random

import pytest

from random_tester import TESTS
from random_tester.tests_stat import TESTS as TESTS_DU_SOUS_PAQUET


def test_registre_contient_les_huit_tests_du_plan_et_l_extension_3d():
    assert set(TESTS) == {
        "chi2", "ks", "equidistribution", "serial", "serial_3d",
        "poker", "ecarts", "courses", "coupons",
    }


def test_registre_accessible_depuis_le_paquet_principal():
    assert TESTS is TESTS_DU_SOUS_PAQUET


@pytest.mark.parametrize("nom", sorted(TESTS))
def test_chaque_test_du_registre_accepte_alpha(nom):
    generateur = random.Random(7)
    serie = [generateur.random() for _ in range(30000)]

    souple = TESTS[nom](serie, alpha=0.01)
    strict = TESTS[nom](serie, alpha=0.99)

    assert souple["pvalue"] == strict["pvalue"]
    assert strict["aleatoire"] == (strict["pvalue"] >= 0.99)


@pytest.mark.parametrize("nom", sorted(TESTS))
def test_chaque_test_du_registre_refuse_une_serie_vide(nom):
    with pytest.raises(ValueError):
        TESTS[nom]([])
