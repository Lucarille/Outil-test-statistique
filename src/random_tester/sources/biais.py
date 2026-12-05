"""Défauts ajoutés exprès à une bonne série, avec une intensité réglable.

Chaque biais s'appelle de la même façon, biais(serie, intensite, graine), et renvoie une
nouvelle série (la série d'origine n'est pas modifiée). L'intensité va de 0 à 1 :

    0   : la série est rendue intacte ;
    1   : le défaut touche toutes les valeurs.

Entre les deux, chaque valeur est touchée avec une probabilité égale à l'intensité.
On peut ainsi chercher à partir de quelle intensité chaque test détecte le défaut.
"""

import random
from math import isfinite
from numbers import Real

from random_tester.commun import verifier_entier, verifier_serie


def verifier_intensite(intensite):
    """Vérifie que l'intensité est un nombre réel compris entre 0 et 1."""
    if isinstance(intensite, bool) or not isinstance(intensite, Real):
        raise ValueError("L'intensité doit être un nombre réel compris entre 0 et 1.")
    if not isfinite(intensite) or not 0 <= intensite <= 1:
        raise ValueError("L'intensité doit être un nombre réel compris entre 0 et 1.")


def _preparer(serie, intensite, graine):
    verifier_serie(serie)
    verifier_intensite(intensite)
    verifier_entier("graine", graine, minimum=0)
    return random.Random(graine)


def valeurs_inegales(serie, intensite, graine=0):
    """Rend la moitié basse [0 ; 0,5[ plus probable que la moitié haute.

    Une valeur touchée est divisée par 2 : elle tombe dans la moitié basse. Avec une
    intensité e, la moitié basse reçoit en moyenne (1 + e) / 2 des valeurs au lieu de la
    moitié. Défaut visé par le plan : « valeurs inégalement probables ».
    """
    tirage = _preparer(serie, intensite, graine)
    return [x / 2 if tirage.random() < intensite else x for x in serie]


def repetitions(serie, intensite, graine=0):
    """Répète la valeur précédente au lieu de produire une nouvelle valeur.

    Une valeur touchée est remplacée par la dernière valeur produite. Avec une intensité
    de 1, la série devient constante. Défaut visé par le plan : « répétitions ».
    """
    tirage = _preparer(serie, intensite, graine)
    resultat = [serie[0]]
    for x in serie[1:]:
        resultat.append(resultat[-1] if tirage.random() < intensite else x)
    return resultat


def motif_periodique(serie, intensite, graine=0, periode=10):
    """Fait revenir régulièrement un même motif de `periode` valeurs.

    Le motif est tiré une fois au départ. Une valeur touchée, à la position i, est
    remplacée par la valeur du motif à la position i modulo `periode`. Avec une intensité
    de 1, la série répète le motif sans fin. Défaut visé par le plan : « motifs périodiques ».
    """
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
