from math import factorial

from random_tester.commun import verifier_alpha, verifier_entier, verifier_serie
from random_tester.tests_stat.chi2 import evaluer_classes


def probabilite_course(longueur):
    """Renvoie la probabilité théorique d'une course de longueur exacte."""
    verifier_entier("longueur", longueur)
    return 1 / factorial(longueur) - 1 / factorial(longueur + 1)


def _longueurs_courses(serie, direction):
    verifier_serie(serie)
    if direction not in ("croissante", "decroissante"):
        raise ValueError("direction doit être 'croissante' ou 'decroissante'.")

    longueurs = []
    position = 0
    while position < len(serie):
        debut = position
        while position + 1 < len(serie):
            if direction == "croissante":
                continue_course = serie[position + 1] > serie[position]
            else:
                continue_course = serie[position + 1] < serie[position]
            if not continue_course:
                break
            position += 1

        longueurs.append(position - debut + 1)
        if position == len(serie) - 1:
            break
        position += 2

    return longueurs


def compter_courses(serie, direction="croissante"):
    """Compte les courses après le rejet du premier élément des nouvelles courses."""
    longueurs = _longueurs_courses(serie, direction)
    comptes = [0] * max(longueurs)
    for longueur in longueurs:
        comptes[longueur - 1] += 1
    return comptes


def _analyser_direction(serie, direction, alpha):
    longueurs = _longueurs_courses(serie, direction)
    nombre_courses = len(longueurs)

    seuil_queue = 2
    while nombre_courses / factorial(seuil_queue + 1) >= 5:
        seuil_queue += 1

    observes = [
        sum(longueur == r for longueur in longueurs)
        for r in range(1, seuil_queue)
    ]
    observes.append(sum(longueur >= seuil_queue for longueur in longueurs))
    probas = [
        probabilite_course(r)
        for r in range(1, seuil_queue)
    ]
    probas.append(1 / factorial(seuil_queue))
    attendus = [nombre_courses * probabilite for probabilite in probas]

    resultat = evaluer_classes(observes, attendus, alpha)
    resultat["nombre_courses"] = nombre_courses
    resultat["longueurs_comptees"] = compter_courses(serie, direction)
    return resultat


def analyser_courses(serie, alpha=0.05):
    """Teste séparément les longueurs des courses croissantes et décroissantes.

    Chaque direction a sa propre p-value et sa propre décision au seuil alpha.
    Pour la décision globale, on fait deux tests : rejeter dès que l'un échoue
    doublerait presque le risque de fausse alarme. On applique donc la correction
    de Bonferroni : la p-value globale vaut deux fois la plus petite des deux
    (au plus 1), ce qui ramène le risque global à alpha au maximum.
    """
    verifier_serie(serie)
    verifier_alpha(alpha)

    croissantes = _analyser_direction(serie, "croissante", alpha)
    decroissantes = _analyser_direction(serie, "decroissante", alpha)

    if croissantes["pvalue"] <= decroissantes["pvalue"]:
        retenue = "croissantes"
    else:
        retenue = "decroissantes"
    plus_petite = min(croissantes["pvalue"], decroissantes["pvalue"])
    pvalue = min(1.0, 2 * plus_petite)
    return {
        "statistique": croissantes["chi2"] if retenue == "croissantes" else decroissantes["chi2"],
        "pvalue": pvalue,
        "aleatoire": bool(pvalue >= alpha),
        "direction_retenue": retenue,
        "croissantes": croissantes,
        "decroissantes": decroissantes,
    }
