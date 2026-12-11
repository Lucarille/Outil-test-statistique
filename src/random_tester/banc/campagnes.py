"""campagnes : répète les expériences et compte les rejets des tests."""

from random_tester.banc.decision import appliquer_tests, verdict_global
from random_tester.commun import verifier_alpha, verifier_entier
from random_tester.sources import BIAIS, BONS, DEFECTUEUX
from random_tester.tests_stat import TESTS

INTENSITES = (0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2)
INTENSITE_MATRICE = 0.05


def mesurer(fabriquer_serie, repetitions, alpha=0.05, tests=None):
    """mesurer : applique les tests à plusieurs séries et compte les rejets."""
    verifier_entier("repetitions", repetitions, minimum=1)
    verifier_alpha(alpha)
    tests = TESTS if tests is None else tests
    par_test = {nom: {"rejets": 0, "appliques": 0} for nom in tests}
    globaux = {"aucune": 0, "bonferroni": 0}
    for r in range(repetitions):
        resultats = appliquer_tests(fabriquer_serie(r), tests, alpha)
        for nom, res in resultats.items():
            if res["erreur"] is None:
                par_test[nom]["appliques"] += 1
                par_test[nom]["rejets"] += not res["aleatoire"]
        for correction in globaux:
            globaux[correction] += not verdict_global(resultats, alpha, correction)["aleatoire"]
    for compte in par_test.values():
        compte["taux"] = compte["rejets"] / compte["appliques"] if compte["appliques"] else None
    return {
        "repetitions": repetitions,
        "par_test": par_test,
        "global": {c: {"rejets": v, "taux": v / repetitions} for c, v in globaux.items()},
    }


def faux_positifs(n=30000, repetitions=300, alpha=0.05, inclure_secrets=False):
    """faux_positifs : mesure combien de bonnes séries sont rejetées à tort."""
    generateurs = {nom: g for nom, g in BONS.items() if inclure_secrets or nom != "secrets"}
    return {
        nom: mesurer(lambda r, g=g: g(n, 1000 + r), repetitions, alpha)
        for nom, g in generateurs.items()
    }


def generateurs_defectueux(n=30000, repetitions=20, alpha=0.05):
    """generateurs_defectueux : mesure combien de fois chaque générateur défectueux est détecté."""
    return {
        nom: mesurer(lambda r, g=g: g(n, 1 + r), repetitions, alpha)
        for nom, g in DEFECTUEUX.items()
    }


def puissance(n=30000, repetitions=100, alpha=0.05, intensites=INTENSITES):
    """puissance : mesure la détection de chaque biais selon son intensité."""
    bon = BONS["python_random"]
    resultats = {}
    for nom, biais in BIAIS.items():
        resultats[nom] = {}
        for intensite in intensites:
            resultats[nom][intensite] = mesurer(
                lambda r, b=biais, e=intensite: b(bon(n, 20000 + r), e, r),
                repetitions,
                alpha,
            )
    return resultats


def matrice(resultats_puissance, intensite=INTENSITE_MATRICE):
    """matrice : donne le taux de détection de chaque test pour chaque biais."""
    return {
        nom_biais: {nom: c["taux"] for nom, c in par_intensite[intensite]["par_test"].items()}
        for nom_biais, par_intensite in resultats_puissance.items()
    }


def intensite_minimale(resultats_puissance, objectif=0.8):
    """intensite_minimale : donne la plus petite intensité que chaque test détecte de façon fiable."""
    tableau = {}
    for nom_biais, par_intensite in resultats_puissance.items():
        tableau[nom_biais] = {}
        for nom in next(iter(par_intensite.values()))["par_test"]:
            atteintes = [
                e for e, mesure in sorted(par_intensite.items())
                if e > 0 and (mesure["par_test"][nom]["taux"] or 0) >= objectif
            ]
            tableau[nom_biais][nom] = atteintes[0] if atteintes else None
    return tableau
