from random_tester.commun import en_chiffres, verifier_alpha, verifier_entier
from random_tester.tests_stat.chi2 import evaluer_classes


def compter_paires(chiffres, d):
    """Compte les paires successives, sans réutiliser une valeur."""
    verifier_entier("d", d, minimum=2)
    if any(isinstance(c, bool) or not isinstance(c, int) or not 0 <= c < d for c in chiffres):
        raise ValueError("Chaque chiffre doit être un entier compris entre 0 et d - 1.")
    observes = [0] * (d * d)
    for i in range(0, len(chiffres) - 1, 2):
        observes[chiffres[i] * d + chiffres[i + 1]] += 1
    return observes


def analyser_serial(serie, d=8, alpha=0.05):
    """Teste si les paires successives de classes sont équiprobables."""
    verifier_entier("d", d, minimum=2)
    verifier_alpha(alpha)
    chiffres = en_chiffres(serie, d)
    if len(chiffres) < 2:
        raise ValueError("Le test des séries nécessite au moins une paire de valeurs.")
    observes = compter_paires(chiffres, d)
    n_paires = len(chiffres) // 2
    attendus = [n_paires / (d * d)] * (d * d)
    return evaluer_classes(observes, attendus, alpha, fusionner=False)
