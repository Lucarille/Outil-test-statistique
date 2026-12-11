"""blocs : applique un test à plusieurs morceaux d'une même série."""

from scipy.stats import binom

from random_tester.commun import verifier_alpha, verifier_entier, verifier_serie


def decouper(serie, nb_blocs):
    """decouper : coupe la série en nb_blocs morceaux de même taille."""
    verifier_serie(serie)
    verifier_entier("nb_blocs", nb_blocs, minimum=2)
    taille = len(serie) // nb_blocs
    if taille == 0:
        raise ValueError("La série est trop courte pour ce nombre de morceaux.")
    return [serie[i * taille:(i + 1) * taille] for i in range(nb_blocs)]


def analyser_par_blocs(serie, analyser, nb_blocs=10, alpha=0.05):
    """analyser_par_blocs : applique un test à chaque morceau et compte les morceaux rejetés."""
    verifier_alpha(alpha)
    pvalues = []
    for bloc in decouper(serie, nb_blocs):
        pvalues.append(analyser(bloc, alpha=alpha)["pvalue"])
    rejets = sum(p < alpha for p in pvalues)
    # Probabilité d'avoir au moins autant de rejets par hasard.
    pvalue = float(binom.sf(rejets - 1, nb_blocs, alpha))
    return {
        "statistique": rejets,
        "pvalue": pvalue,
        "aleatoire": bool(pvalue >= alpha),
        "nb_blocs": nb_blocs,
        "taille_bloc": len(serie) // nb_blocs,
        "pvalues_blocs": pvalues,
    }
