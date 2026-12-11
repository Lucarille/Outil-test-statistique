"""decision : applique tous les tests à une série et rend le verdict global."""

from random_tester.commun import verifier_alpha, verifier_serie
from random_tester.tests_stat import TESTS

CORRECTIONS = ("bonferroni", "aucune")


def appliquer_tests(serie, tests=None, alpha=0.05):
    """appliquer_tests : lance chaque test sur la série et renvoie sa p-value et son verdict."""
    verifier_serie(serie)
    verifier_alpha(alpha)
    tests = TESTS if tests is None else tests
    resultats = {}
    for nom, analyser in tests.items():
        try:
            resultat = analyser(serie, alpha=alpha)
            resultats[nom] = {
                "pvalue": resultat["pvalue"],
                "aleatoire": resultat["aleatoire"],
                "erreur": None,
            }
        except ValueError as erreur:
            resultats[nom] = {"pvalue": None, "aleatoire": None, "erreur": str(erreur)}
    return resultats


def verdict_global(resultats, alpha=0.05, correction="bonferroni"):
    """verdict_global : décide si la série est acceptée, avec ou sans correction de Bonferroni."""
    verifier_alpha(alpha)
    if correction not in CORRECTIONS:
        raise ValueError(f"correction doit valoir l'une de ces valeurs : {', '.join(CORRECTIONS)}.")
    appliques = {nom: r for nom, r in resultats.items() if r["erreur"] is None}
    if not appliques:
        raise ValueError("Aucun test n'a pu s'appliquer à cette série.")
    seuil = alpha / len(appliques) if correction == "bonferroni" else alpha
    rejete_par = sorted(nom for nom, r in appliques.items() if r["pvalue"] < seuil)
    return {
        "aleatoire": not rejete_par,
        "seuil": seuil,
        "tests_appliques": len(appliques),
        "rejete_par": rejete_par,
        "non_appliques": sorted(set(resultats) - set(appliques)),
    }
