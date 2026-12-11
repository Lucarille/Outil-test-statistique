"""serial : test des séries sur les paires ou les triplets de valeurs successives."""

from random_tester.commun import en_chiffres, verifier_alpha, verifier_entier
from random_tester.tests_stat.chi2 import evaluer_classes


def compter_tuples(chiffres, d, dimension=2):
    """compter_tuples : compte les paires ou les triplets de classes successifs."""
    verifier_entier("d", d, minimum=2)
    verifier_entier("dimension", dimension, minimum=2)
    if any(isinstance(c, bool) or not isinstance(c, int) or not 0 <= c < d for c in chiffres):
        raise ValueError("Chaque chiffre doit être un entier compris entre 0 et d - 1.")
    observes = [0] * (d ** dimension)
    for i in range(0, len(chiffres) - dimension + 1, dimension):
        numero = 0
        for c in chiffres[i:i + dimension]:
            numero = numero * d + c
        observes[numero] += 1
    return observes


def compter_paires(chiffres, d):
    """compter_paires : compte les paires de classes successives."""
    return compter_tuples(chiffres, d, dimension=2)


def analyser_serial(serie, d=8, alpha=0.05, dimension=2):
    """analyser_serial : teste si les paires (ou triplets) de classes sont équiprobables."""
    verifier_entier("d", d, minimum=2)
    verifier_entier("dimension", dimension, minimum=2)
    verifier_alpha(alpha)
    chiffres = en_chiffres(serie, d)
    n_groupes = len(chiffres) // dimension
    if n_groupes == 0:
        raise ValueError("Le test des séries nécessite au moins un groupe complet de valeurs.")
    observes = compter_tuples(chiffres, d, dimension)
    cases = d ** dimension
    attendus = [n_groupes / cases] * cases
    resultat = evaluer_classes(observes, attendus, alpha, fusionner=False)
    resultat["dimension"] = dimension
    return resultat


def analyser_serial_3d(serie, alpha=0.05):
    """analyser_serial_3d : test des séries sur les triplets, qui détecte RANDU."""
    return analyser_serial(serie, d=12, alpha=alpha, dimension=3)
