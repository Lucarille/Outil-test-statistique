"""Appliquer tous les tests à une série et rendre un verdict global."""

from random_tester.commun import verifier_alpha, verifier_serie
from random_tester.tests_stat import TESTS

CORRECTIONS = ("bonferroni", "aucune")


def appliquer_tests(serie, tests=None, alpha=0.05):
    """Applique chaque test à la série et renvoie, pour chacun, sa p-value et son verdict.

    Une série invalide (vide, ou avec une valeur hors de [0, 1[) est refusée tout de suite.
    Un test qui ne peut pas s'appliquer à une série valide (série trop courte pour lui,
    par exemple) ne fait pas échouer les autres : il est noté avec son message d'erreur et
    sans verdict.
    """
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
    """Décide si la série est acceptée, à partir des résultats de tous les tests.

    - correction="aucune" : la règle du plan de départ ; la série est rejetée dès qu'un
      test a une p-value sous alpha. Avec beaucoup de tests, un bon générateur est alors
      souvent rejeté à tort.
    - correction="bonferroni" : chaque test est comparé à alpha / m, où m est le nombre de
      tests appliqués. Le risque de rejeter à tort un bon générateur, tous tests
      confondus, reste alors sous alpha.

    Les tests qui n'ont pas pu s'appliquer ne comptent pas dans m.
    """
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
