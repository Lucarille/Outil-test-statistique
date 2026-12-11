"""biais : ajoute exprès un défaut à une bonne série, avec une intensité de 0 à 1."""

import random
from math import isfinite
from numbers import Real

from random_tester.commun import verifier_entier, verifier_serie


def verifier_intensite(intensite):
    """verifier_intensite : vérifie que l'intensité est un nombre entre 0 et 1."""
    if isinstance(intensite, bool) or not isinstance(intensite, Real):
        raise ValueError("L'intensité doit être un nombre réel compris entre 0 et 1.")
    if not isfinite(intensite) or not 0 <= intensite <= 1:
        raise ValueError("L'intensité doit être un nombre réel compris entre 0 et 1.")


def _preparer(serie, intensite, graine):
    """_preparer : vérifie les paramètres et crée le tirage au sort."""
    verifier_serie(serie)
    verifier_intensite(intensite)
    verifier_entier("graine", graine, minimum=0)
    return random.Random(graine)


def valeurs_inegales(serie, intensite, graine=0):
    """valeurs_inegales : divise certaines valeurs par 2 pour rendre la moitié basse plus fréquente."""
    tirage = _preparer(serie, intensite, graine)
    return [x / 2 if tirage.random() < intensite else x for x in serie]


def repetitions(serie, intensite, graine=0):
    """repetitions : remplace certaines valeurs par la valeur précédente."""
    tirage = _preparer(serie, intensite, graine)
    resultat = [serie[0]]
    for x in serie[1:]:
        resultat.append(resultat[-1] if tirage.random() < intensite else x)
    return resultat


def motif_periodique(serie, intensite, graine=0, periode=10):
    """motif_periodique : remplace certaines valeurs par un motif qui revient régulièrement."""
    tirage = _preparer(serie, intensite, graine)
    verifier_entier("periode", periode, minimum=2)
    motif = [tirage.random() for _ in range(periode)]
    return [
        motif[i % periode] if tirage.random() < intensite else x
        for i, x in enumerate(serie)
    ]


BIAIS = {
    "valeurs_inegales": valeurs_inegales,
    "repetitions": repetitions,
    "motif_periodique": motif_periodique,
}
