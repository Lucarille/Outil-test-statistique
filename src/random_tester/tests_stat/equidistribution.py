from random_tester.tests_stat.chi2 import compter_classes, calculer_chi2, calculer_pvalue
from random_tester.commun import verifier_alpha, verifier_entier


def analyser_equidistribution(serie, d=10, alpha=0.05):
    """Teste si les valeurs occupent uniformément les d classes.

    C'est le test d'équidistribution de Knuth : chaque valeur est ramenée à un
    chiffre de 0 à d-1, puis on vérifie avec le chi carré que les d chiffres sont
    aussi fréquents les uns que les autres. Le calcul est donc le même que
    analyser_chi2 avec k = d ; ce module sert à présenter le test sous sa forme
    de Knuth, en réutilisant le moteur du module chi2.
    """
    verifier_entier("d", d, minimum=2)
    verifier_alpha(alpha)
    compteur = compter_classes(serie, d)
    if sum(compteur) / d < 5:
        raise ValueError(
            "L'effectif attendu par classe est inférieur à 5 : "
            "la série est trop courte pour l'approximation du chi carré."
        )
    chi2 = calculer_chi2(compteur)
    pvalue = float(calculer_pvalue(chi2, d - 1))
    return {
        "statistique": chi2,
        "compteur": compteur,
        "chi2": chi2,
        "ddl": d - 1,
        "pvalue": pvalue,
        "aleatoire": bool(pvalue >= alpha),
    }
