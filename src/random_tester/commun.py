"""Quelques fonctions partagées par les tests statistiques."""

from math import isfinite
from numbers import Real


def verifier_entier(nom, valeur, minimum=1):
    """Refuse les paramètres entiers qui ne respectent pas la borne minimale."""
    if isinstance(valeur, bool) or not isinstance(valeur, int) or valeur < minimum:
        raise ValueError(f"{nom} doit être un entier supérieur ou égal à {minimum}.")


def verifier_alpha(alpha):
    """Vérifie que le seuil de décision est strictement compris entre 0 et 1."""
    if isinstance(alpha, bool) or not isinstance(alpha, Real):
        raise ValueError("alpha doit être un nombre réel compris strictement entre 0 et 1.")
    if not isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha doit être un nombre réel compris strictement entre 0 et 1.")


def verifier_serie(serie):
    """Vérifie que la série contient des valeurs dans [0, 1[."""
    try:
        taille = len(serie)
    except TypeError as erreur:
        raise ValueError("La série doit être une séquence de valeurs.") from erreur
    if taille == 0:
        raise ValueError("La série est vide.")
    for x in serie:
        if isinstance(x, bool) or not isinstance(x, Real) or not isfinite(x) or not 0 <= x < 1:
            raise ValueError(f"Valeur hors de [0, 1[ : {x}")


def en_chiffres(serie, d):
    """Associe chaque valeur à l'une des d classes."""
    verifier_entier("d", d, minimum=2)
    verifier_serie(serie)
    return [min(int(x * d), d - 1) for x in serie]


def stirling2(n, k):
    """Calcule le nombre de Stirling S(n, k)."""
    verifier_entier("n", n, minimum=0)
    verifier_entier("k", k, minimum=0)
    if n == k:
        return 1
    if k == 0 or k > n:
        return 0
    table = [[0] * (k + 1) for _ in range(n + 1)]
    table[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, min(i, k) + 1):
            table[i][j] = j * table[i - 1][j] + table[i - 1][j - 1]
    return table[n][k]
