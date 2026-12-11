"""ecarts : test des écarts."""

from math import isfinite
from numbers import Real

from random_tester.commun import verifier_alpha, verifier_entier, verifier_serie
from random_tester.tests_stat.chi2 import evaluer_classes


def calculer_ecarts(serie, borne_basse=0.0, borne_haute=0.5):
    """calculer_ecarts : compte les valeurs hors de l'intervalle entre deux passages dedans."""
    verifier_serie(serie)
    _verifier_bornes(borne_basse, borne_haute)
    ecarts = []
    longueur = 0
    a_deja_atteint_intervalle = False
    for x in serie:
        if borne_basse <= x < borne_haute:
            if a_deja_atteint_intervalle:
                ecarts.append(longueur)
            else:
                a_deja_atteint_intervalle = True
            longueur = 0
        else:
            longueur += 1
    return ecarts


def _verifier_bornes(borne_basse, borne_haute):
    """_verifier_bornes : vérifie que l'intervalle choisi est compris dans [0, 1]."""
    if (
        isinstance(borne_basse, bool)
        or isinstance(borne_haute, bool)
        or not isinstance(borne_basse, Real)
        or not isinstance(borne_haute, Real)
        or not isfinite(borne_basse)
        or not isfinite(borne_haute)
        or not 0 <= borne_basse < borne_haute <= 1
    ):
        raise ValueError("Les bornes doivent vérifier 0 <= borne_basse < borne_haute <= 1.")


def analyser_ecarts(serie, borne_basse=0.0, borne_haute=0.5, t=20, alpha=0.05):
    """analyser_ecarts : teste la longueur des écarts entre deux passages dans l'intervalle."""
    verifier_serie(serie)
    verifier_alpha(alpha)
    verifier_entier("t", t)
    _verifier_bornes(borne_basse, borne_haute)
    p = borne_haute - borne_basse
    if not 0 < p < 1:
        raise ValueError("L'intervalle doit avoir une largeur strictement entre 0 et 1.")
    ecarts = calculer_ecarts(serie, borne_basse, borne_haute)
    n = len(ecarts)
    if n == 0:
        raise ValueError("Aucune valeur dans l'intervalle choisi.")

    observes = [0] * (t + 1)  # Les écarts d'au moins t sont regroupés.
    for r in ecarts:
        observes[min(r, t)] += 1
    attendus = [n * p * (1 - p) ** r for r in range(t)]
    attendus.append(n * (1 - p) ** t)
    return evaluer_classes(observes, attendus, alpha)
