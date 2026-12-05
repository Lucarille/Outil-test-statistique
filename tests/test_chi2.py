import random
import pytest
from scipy.stats import chisquare
from random_tester.tests_stat.chi2 import (
    analyser_chi2,
    calculer_chi2,
    calculer_chi2_general,
    calculer_pvalue,
    compter_classes,
    evaluer_classes,
    fusionner_petites_classes,
)

def test_compter_classes_exemple_main():
    assert compter_classes([0.05, 0.15, 0.17, 0.95], 10) == [1, 2, 0, 0, 0, 0, 0, 0, 0, 1]


def test_compter_classes_tout_dans_la_premiere_boite():
    assert compter_classes([0.01, 0.02, 0.03, 0.04], 10) == [4, 0, 0, 0, 0, 0, 0, 0, 0, 0]


def test_compter_classes_total_conserve():
    generateur = random.Random(1)
    serie = [generateur.random() for _ in range(500)]
    assert sum(compter_classes(serie, 10)) == 500


# Quelques résultats faciles à vérifier à la main.

def test_chi2_exemple_main():
    assert calculer_chi2([8, 12, 9, 11]) == pytest.approx(1.0)


def test_chi2_cas_truque():
    assert calculer_chi2([25, 5, 5, 5]) == pytest.approx(30.0)


def test_chi2_parfait():
    assert calculer_chi2([10, 10, 10, 10]) == 0.0


# Vérifie quelques valeurs de p-value.

def test_pvalue_ecart_banal():
    # Avec un chi carré de 1 et 3 degrés de liberté, la p-value reste élevée.
    assert calculer_pvalue(1.0, 3) == pytest.approx(0.8013, abs=1e-3)


def test_pvalue_ecart_enorme():
    # Un chi carré de 30 est très improbable avec 3 degrés de liberté.
    assert calculer_pvalue(30, 3) < 1e-5


def test_fusion_petites_classes():
    obs, att = fusionner_petites_classes([1, 2, 30, 40], [1.0, 2.0, 30.0, 40.0])
    assert att == [33.0, 40.0]
    assert obs == [33, 40]
    assert sum(obs) == 73


def test_fusion_petites_classes_ne_modifie_pas_les_entrees():
    observes = [1, 2, 30, 40]
    attendus = [1.0, 2.0, 30.0, 40.0]

    fusionner_petites_classes(observes, attendus)

    assert observes == [1, 2, 30, 40]
    assert attendus == [1.0, 2.0, 30.0, 40.0]


def test_evaluer_classes_renvoie_degres_de_liberte_apres_fusion():
    resultat = evaluer_classes([1, 2, 30, 40], [1.0, 2.0, 30.0, 40.0])

    assert resultat["observes"] == [33, 40]
    assert resultat["attendus"] == [33.0, 40.0]
    assert resultat["ddl"] == 1


def test_evaluer_classes_refuse_effectifs_trop_petits():
    with pytest.raises(ValueError):
        evaluer_classes([1, 1, 1], [1, 1, 1], fusionner=False)


def test_chi2_general_refuse_des_totaux_differents():
    with pytest.raises(ValueError, match="somme"):
        calculer_chi2_general([4, 6], [5, 6])


def test_analyser_chi2_refuse_un_effectif_attendu_trop_petit():
    with pytest.raises(ValueError, match="inférieur à 5"):
        analyser_chi2([0.1, 0.2, 0.3, 0.4], k=2)


# On vérifie aussi les résultats de SciPy sur plusieurs séries.

@pytest.mark.parametrize("graine", [1, 2, 3, 4, 5])
def test_resultats_identiques_a_scipy(graine):
    generateur = random.Random(graine)
    serie = [generateur.random() for _ in range(1000)]
    resultat = analyser_chi2(serie, k=10)
    reference = chisquare(resultat["compteur"])

    assert resultat["chi2"] == pytest.approx(reference.statistic)
    assert resultat["pvalue"] == pytest.approx(reference.pvalue)


# Une série fortement biaisée doit être rejetée.

def test_serie_biaisee_est_rejetee():
    generateur = random.Random(42)
    serie = [generateur.random() ** 2 for _ in range(1000)]  # Cette transformation favorise les petites valeurs.
    assert analyser_chi2(serie)["aleatoire"] == False


def test_serie_uniforme_passe():
    generateur = random.Random(42)
    serie = [generateur.random() for _ in range(1000)]
    assert analyser_chi2(serie)["aleatoire"] == True


def test_seuil_alpha_est_respecte():
    generateur = random.Random(42)
    serie = [generateur.random() for _ in range(1000)]
    pvalue = analyser_chi2(serie)["pvalue"]
    # En plaçant alpha au-dessus de la p-value, le test doit rejeter la série.
    assert analyser_chi2(serie, alpha=pvalue + 0.01)["aleatoire"] == False


# Sur des séries uniformes, le taux de rejet doit rester proche de 5 %.

def test_taux_de_fausses_alarmes():
    generateur = random.Random(2026)
    rejets = 0
    for _ in range(300):
        serie = [generateur.random() for _ in range(1000)]
        if not analyser_chi2(serie)["aleatoire"]:
            rejets += 1
    assert 0.01 <= rejets / 300 <= 0.10
