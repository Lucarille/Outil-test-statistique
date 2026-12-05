"""Campagnes de tests : on répète une expérience beaucoup de fois et on compte les rejets.

Trois campagnes répondent aux trois questions du plan de travail :

1. faux_positifs           : un bon générateur est-il rarement rejeté ?
2. generateurs_defectueux  : les mauvais générateurs connus sont-ils détectés ?
3. puissance               : à partir de quelle intensité chaque défaut est-il détecté ?

Toutes les séries sont produites avec des graines fixes : relancer une campagne avec
les mêmes paramètres redonne exactement les mêmes résultats.
"""

from random_tester.banc.decision import appliquer_tests, verdict_global
from random_tester.commun import verifier_alpha, verifier_entier
from random_tester.sources import BIAIS, BONS, DEFECTUEUX
from random_tester.tests_stat import TESTS

INTENSITES = (0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2)
INTENSITE_MATRICE = 0.05


def mesurer(fabriquer_serie, repetitions, alpha=0.05, tests=None):
    """Applique les tests à `repetitions` séries et compte les rejets.

    `fabriquer_serie(r)` doit renvoyer la série de la répétition r. Le résultat donne,
    pour chaque test, le nombre de rejets et le nombre de séries où il a pu s'appliquer,
    ainsi que le taux de rejet global avec et sans correction de Bonferroni.
    """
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
    """Taux de rejet à tort pour chaque bon générateur (objectif : environ alpha par test)."""
    generateurs = {nom: g for nom, g in BONS.items() if inclure_secrets or nom != "secrets"}
    return {
        nom: mesurer(lambda r, g=g: g(n, 1000 + r), repetitions, alpha)
        for nom, g in generateurs.items()
    }


def generateurs_defectueux(n=30000, repetitions=20, alpha=0.05):
    """Taux de détection de chaque générateur défectueux, sur plusieurs graines."""
    return {
        nom: mesurer(lambda r, g=g: g(n, 1 + r), repetitions, alpha)
        for nom, g in DEFECTUEUX.items()
    }


def puissance(n=30000, repetitions=100, alpha=0.05, intensites=INTENSITES):
    """Taux de détection de chaque biais, pour chaque intensité.

    Chaque série part d'une bonne série (générateur de Python), à laquelle on ajoute le
    biais avec l'intensité voulue. Pour une même répétition, toutes les intensités
    partent de la même série de départ : seules les intensités diffèrent.
    """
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
    """Matrice test x biais : taux de détection de chaque test pour chaque biais, à une intensité donnée."""
    return {
        nom_biais: {nom: c["taux"] for nom, c in par_intensite[intensite]["par_test"].items()}
        for nom_biais, par_intensite in resultats_puissance.items()
    }


def intensite_minimale(resultats_puissance, objectif=0.8):
    """Pour chaque biais et chaque test, la plus petite intensité détectée au moins `objectif` du temps.

    None signifie que le test n'atteint jamais cet objectif dans les intensités essayées.
    """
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
