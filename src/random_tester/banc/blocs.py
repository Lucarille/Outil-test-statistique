"""Appliquer un test à plusieurs morceaux d'une même série.

Le plan de travail prévoit que « chaque test est appliqué à plusieurs parties de la
série ». On découpe la série en morceaux de même taille, on applique le test à chacun,
puis on compte les morceaux rejetés.

Pour un bon générateur, chaque morceau est rejeté à tort avec une probabilité alpha
(5 %) : sur 10 morceaux, on s'attend à environ 0,5 rejet. Si beaucoup plus de morceaux
sont rejetés, c'est suspect. La loi binomiale donne la probabilité d'obtenir au moins
autant de rejets par hasard : c'est la p-value de l'analyse par morceaux.

Cette méthode reste prudente même pour un test qui rejette moins souvent que alpha
(comme celui des courses, corrigé par Bonferroni) : elle ne crée pas de fausses alarmes.
"""

from scipy.stats import binom

from random_tester.commun import verifier_alpha, verifier_entier, verifier_serie


def decouper(serie, nb_blocs):
    """Découpe la série en nb_blocs morceaux de même taille ; les dernières valeurs en trop sont ignorées."""
    verifier_serie(serie)
    verifier_entier("nb_blocs", nb_blocs, minimum=2)
    taille = len(serie) // nb_blocs
    if taille == 0:
        raise ValueError("La série est trop courte pour ce nombre de morceaux.")
    return [serie[i * taille:(i + 1) * taille] for i in range(nb_blocs)]


def analyser_par_blocs(serie, analyser, nb_blocs=10, alpha=0.05):
    """Applique la fonction d'analyse `analyser` à chaque morceau et combine les verdicts."""
    verifier_alpha(alpha)
    pvalues = []
    for bloc in decouper(serie, nb_blocs):
        pvalues.append(analyser(bloc, alpha=alpha)["pvalue"])
    rejets = sum(p < alpha for p in pvalues)
    # Probabilité d'au moins `rejets` rejets sur nb_blocs morceaux, si chacun l'est avec la probabilité alpha.
    pvalue = float(binom.sf(rejets - 1, nb_blocs, alpha))
    return {
        "statistique": rejets,
        "pvalue": pvalue,
        "aleatoire": bool(pvalue >= alpha),
        "nb_blocs": nb_blocs,
        "taille_bloc": len(serie) // nb_blocs,
        "pvalues_blocs": pvalues,
    }
