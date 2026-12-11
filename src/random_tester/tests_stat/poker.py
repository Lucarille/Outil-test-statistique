"""poker : test du poker."""

from math import prod

from random_tester.commun import en_chiffres, stirling2, verifier_alpha, verifier_entier
from random_tester.tests_stat.chi2 import evaluer_classes


def classer_mains(chiffres, taille_main=5):
    """classer_mains : classe les mains selon leur nombre de chiffres différents."""
    verifier_entier("taille_main", taille_main)
    if any(isinstance(c, bool) or not isinstance(c, int) or c < 0 for c in chiffres):
        raise ValueError("Les chiffres doivent être des entiers positifs ou nuls.")
    observes = [0] * taille_main
    for i in range(0, len(chiffres) - taille_main + 1, taille_main):
        r = len(set(chiffres[i:i + taille_main]))
        observes[r - 1] += 1
    return observes


def probabilites_poker(d, taille_main=5):
    """probabilites_poker : calcule la probabilité d'avoir r chiffres différents dans une main."""
    verifier_entier("d", d, minimum=2)
    verifier_entier("taille_main", taille_main)
    probas = []
    for r in range(1, min(taille_main, d) + 1):
        arrangements = prod(d - i for i in range(r))
        probas.append(arrangements * stirling2(taille_main, r) / d ** taille_main)
    return probas


def analyser_poker(serie, d=10, taille_main=5, alpha=0.05):
    """analyser_poker : teste la fréquence des mains selon leur nombre de chiffres différents."""
    verifier_entier("d", d, minimum=2)
    verifier_entier("taille_main", taille_main)
    verifier_alpha(alpha)
    chiffres = en_chiffres(serie, d)
    observes = classer_mains(chiffres, taille_main)[:min(taille_main, d)]
    n_mains = len(chiffres) // taille_main
    if n_mains == 0:
        raise ValueError("La série ne contient pas une main complète.")
    attendus = [n_mains * p for p in probabilites_poker(d, taille_main)]
    return evaluer_classes(observes, attendus, alpha)
