"""coupons : test du collectionneur de coupons."""

from math import factorial

from random_tester.commun import en_chiffres, stirling2, verifier_alpha, verifier_entier
from random_tester.tests_stat.chi2 import evaluer_classes


def longueurs_segments(chiffres, d):
    """longueurs_segments : mesure combien de valeurs il faut pour voir les d valeurs possibles."""
    verifier_entier("d", d, minimum=2)
    if any(isinstance(c, bool) or not isinstance(c, int) or not 0 <= c < d for c in chiffres):
        raise ValueError("Chaque chiffre doit être un entier compris entre 0 et d - 1.")
    longueurs = []
    vus = set()
    longueur = 0
    for c in chiffres:
        longueur += 1
        vus.add(c)
        if len(vus) == d:
            longueurs.append(longueur)
            vus = set()
            longueur = 0
    return longueurs


def probabilite_segment(d, r):
    """probabilite_segment : calcule la probabilité qu'il faille exactement r valeurs."""
    verifier_entier("d", d, minimum=2)
    verifier_entier("r", r, minimum=d)
    return factorial(d) / d ** r * stirling2(r - 1, d - 1)


def analyser_coupons(serie, d=5, t=None, alpha=0.05):
    """analyser_coupons : teste le nombre de valeurs nécessaires pour voir les d valeurs."""
    verifier_entier("d", d, minimum=2)
    verifier_alpha(alpha)
    if t is None:
        t = 3 * d
    verifier_entier("t", t, minimum=d + 1)
    chiffres = en_chiffres(serie, d)
    longueurs = longueurs_segments(chiffres, d)
    n = len(longueurs)
    if n == 0:
        # Si cette probabilité est déjà faible, l'absence de segment complet est suspecte.
        pvalue = min(1.0, d * (1 - 1 / d) ** len(chiffres))
        if pvalue >= alpha:
            raise ValueError("Aucun segment complet : la série est trop courte.")
        return {
            "statistique": None,
            "chi2": None,
            "ddl": None,
            "pvalue": pvalue,
            "aleatoire": False,
            "observes": [],
            "attendus": [],
        }

    observes = [0] * (t - d + 1)  # Les longueurs au-delà de t sont regroupées.
    for r in longueurs:
        observes[min(r, t) - d] += 1
    probas = [probabilite_segment(d, r) for r in range(d, t)]
    probas.append(1 - sum(probas))
    attendus = [n * p for p in probas]
    return evaluer_classes(observes, attendus, alpha)
