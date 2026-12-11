"""ks : test de Kolmogorov-Smirnov."""

from math import isfinite
from numbers import Real

from scipy.stats import kstwo

from random_tester.commun import verifier_alpha, verifier_entier, verifier_serie


def calculer_ks(serie):
    """calculer_ks : mesure l'écart maximal D entre la série et la loi uniforme."""
    verifier_serie(serie)
    x = sorted(serie)
    n = len(x)

    d = 0
    for i in range(1, n + 1):
        ecart1 = i / n - x[i - 1]
        ecart2 = x[i - 1] - (i - 1) / n
        d = max(d, ecart1, ecart2)

    return d


def calculer_pvalue_ks(d, n):
    """calculer_pvalue_ks : transforme D en p-value."""
    if isinstance(d, bool) or not isinstance(d, Real):
        raise ValueError("D doit être un nombre fini compris entre 0 et 1.")
    if not isfinite(d) or not 0 <= d <= 1:
        raise ValueError("D doit être un nombre fini compris entre 0 et 1.")
    verifier_entier("n", n)
    return kstwo.sf(d, n)


def analyser_ks(serie, alpha=0.05):
    """analyser_ks : teste l'uniformité de la série avec Kolmogorov-Smirnov."""
    verifier_serie(serie)
    verifier_alpha(alpha)
    d = calculer_ks(serie)
    pvalue = float(calculer_pvalue_ks(d, len(serie)))
    return {
        "statistique": d,
        "d": d,
        "pvalue": pvalue,
        "aleatoire": bool(pvalue >= alpha),
    }
