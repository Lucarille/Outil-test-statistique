"""chi2 : test du chi carré et outils de calcul utilisés par les autres tests."""

from math import isclose, isfinite
from numbers import Real

from scipy.stats import chi2 as loi_chi2

from random_tester.commun import verifier_alpha, verifier_entier, verifier_serie


def _verifier_effectifs(observes, attendus):
    """_verifier_effectifs : vérifie les listes d'effectifs observés et attendus."""
    if len(observes) != len(attendus):
        raise ValueError("Les listes d'observations et d'attendus doivent avoir la même taille.")
    if len(observes) < 2:
        raise ValueError("Il faut au moins deux classes.")
    if any(
        isinstance(observe, bool)
        or not isinstance(observe, Real)
        or not isfinite(observe)
        or observe < 0
        for observe in observes
    ):
        raise ValueError("Les effectifs observés doivent être des nombres finis positifs ou nuls.")
    if any(
        isinstance(attendu, bool)
        or not isinstance(attendu, Real)
        or not isfinite(attendu)
        or attendu <= 0
        for attendu in attendus
    ):
        raise ValueError("Les effectifs attendus doivent être des nombres finis strictement positifs.")
    if not isclose(sum(observes), sum(attendus), rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("La somme des effectifs observés doit être égale à celle des effectifs attendus.")


def calculer_chi2_general(observes, attendus):
    """calculer_chi2_general : calcule le chi carré avec un effectif attendu propre à chaque classe."""
    _verifier_effectifs(observes, attendus)

    chi2 = 0
    for obtenu, attendu in zip(observes, attendus):
        chi2 += ((obtenu - attendu) ** 2) / attendu
    return chi2


def compter_classes(serie, k):
    """compter_classes : compte les valeurs dans chacune des k classes."""
    verifier_entier("k", k, minimum=2)
    verifier_serie(serie)
    compteur = [0] * k
    for valeur in serie:
        numero = int(valeur * k)
        compteur[numero] += 1
    return compteur


def calculer_chi2(compteur):
    """calculer_chi2 : calcule le chi carré pour des classes équiprobables."""
    if len(compteur) < 2:
        raise ValueError("Il faut au moins deux classes.")
    if any(
        isinstance(observe, bool)
        or not isinstance(observe, Real)
        or not isfinite(observe)
        or observe < 0
        for observe in compteur
    ):
        raise ValueError("Les effectifs observés doivent être des nombres finis positifs ou nuls.")
    n = sum(compteur)
    if n == 0:
        raise ValueError("La série ne contient aucune observation.")

    k = len(compteur)
    attendu = n / k
    attendus = [attendu] * k
    return calculer_chi2_general(compteur, attendus)


def calculer_pvalue(chi2, ddl):
    """calculer_pvalue : transforme le chi carré en p-value."""
    verifier_entier("ddl", ddl, minimum=1)
    if isinstance(chi2, bool) or not isinstance(chi2, Real):
        raise ValueError("La statistique du chi carré doit être un nombre fini positif ou nul.")
    if not isfinite(chi2) or chi2 < 0:
        raise ValueError("La statistique du chi carré doit être un nombre fini positif ou nul.")
    return loi_chi2.sf(chi2, ddl)


def fusionner_petites_classes(observes, attendus, seuil=5):
    """fusionner_petites_classes : regroupe les classes trop petites avec une voisine."""
    _verifier_effectifs(observes, attendus)
    _verifier_seuil(seuil)
    observes = list(observes)
    attendus = list(attendus)
    while len(attendus) > 2:
        i = min(range(len(attendus)), key=lambda j: attendus[j])
        if attendus[i] >= seuil:
            break
        if i == 0:
            j = 1
        elif i == len(attendus) - 1:
            j = i - 1
        else:
            j = i - 1 if attendus[i - 1] <= attendus[i + 1] else i + 1
        a, b = min(i, j), max(i, j)
        observes[a] += observes[b]
        attendus[a] += attendus[b]
        del observes[b]
        del attendus[b]
    return observes, attendus


def _verifier_seuil(seuil):
    """_verifier_seuil : vérifie que le seuil d'effectif est un nombre positif."""
    if isinstance(seuil, bool) or not isinstance(seuil, Real):
        raise ValueError("Le seuil doit être un nombre fini strictement positif.")
    if not isfinite(seuil) or seuil <= 0:
        raise ValueError("Le seuil doit être un nombre fini strictement positif.")


def evaluer_classes(observes, attendus, alpha=0.05, fusionner=True, seuil=5):
    """evaluer_classes : compare les effectifs observés et attendus et renvoie la p-value et le verdict."""
    verifier_alpha(alpha)
    _verifier_seuil(seuil)
    if not isinstance(fusionner, bool):
        raise ValueError("fusionner doit être un booléen.")
    _verifier_effectifs(observes, attendus)
    if fusionner:
        observes, attendus = fusionner_petites_classes(observes, attendus, seuil)
    if len(attendus) < 2:
        raise ValueError("Pas assez de classes pour faire le test.")
    if min(attendus) < seuil:
        raise ValueError(
            f"Effectif attendu trop petit ({min(attendus):.2f} < {seuil}) : "
            "la série est trop courte pour ce test."
        )
    chi2 = calculer_chi2_general(observes, attendus)
    k = len(attendus)
    ddl = k - 1
    pvalue = float(calculer_pvalue(chi2, ddl))
    return {
        "statistique": chi2,
        "chi2": chi2,
        "ddl": ddl,
        "pvalue": pvalue,
        "aleatoire": bool(pvalue >= alpha),
        "observes": observes,
        "attendus": attendus,
    }


def analyser_chi2(serie, k=10, alpha=0.05):
    """analyser_chi2 : teste si les valeurs se répartissent également entre k classes."""
    verifier_entier("k", k, minimum=2)
    verifier_alpha(alpha)
    compteur = compter_classes(serie, k)
    if sum(compteur) / k < 5:
        raise ValueError(
            "L'effectif attendu par classe est inférieur à 5 : "
            "la série est trop courte pour l'approximation du chi carré."
        )
    chi2 = calculer_chi2(compteur)
    pvalue = float(calculer_pvalue(chi2, k - 1))
    return {
        "statistique": chi2,
        "compteur": compteur,
        "chi2": chi2,
        "ddl": k - 1,
        "pvalue": pvalue,
        "aleatoire": bool(pvalue >= alpha),
    }
