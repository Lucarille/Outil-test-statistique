"""generateurs : bons générateurs et générateurs défectueux, appelés avec generateur(n, graine)."""

import random
import secrets as _secrets

import numpy as np

from random_tester.commun import verifier_entier


def _verifier(n, graine):
    """_verifier : vérifie la taille de la série et la graine."""
    verifier_entier("n", n, minimum=1)
    if graine is not None:
        verifier_entier("graine", graine, minimum=0)


# Bons générateurs

def python_random(n, graine=0):
    """python_random : générateur standard de Python (Mersenne Twister)."""
    _verifier(n, graine)
    generateur = random.Random(graine)
    return [generateur.random() for _ in range(n)]


def numpy_pcg64(n, graine=0):
    """numpy_pcg64 : générateur par défaut de NumPy (PCG64)."""
    _verifier(n, graine)
    return np.random.default_rng(graine).random(n).tolist()


def secrets_systeme(n, graine=None):
    """secrets_systeme : générateur de sécurité du système, qui n'accepte pas de graine."""
    _verifier(n, graine)
    generateur = _secrets.SystemRandom()
    return [generateur.random() for _ in range(n)]


# Générateurs défectueux

def _congruentiel(a, c, m, x, n):
    """_congruentiel : calcule x = (a x + c) mod m et ramène chaque valeur entre 0 et 1."""
    valeurs = []
    for _ in range(n):
        x = (a * x + c) % m
        valeurs.append(x / m)
    return valeurs


def randu(n, graine=0):
    """randu : générateur défectueux d'IBM dont les triplets tombent sur 15 plans."""
    _verifier(n, graine)
    return _congruentiel(65539, 0, 2 ** 31, (2 * graine + 1) % 2 ** 31, n)


def congruentiel_courte_periode(n, graine=0):
    """congruentiel_courte_periode : générateur défectueux qui se répète tous les 4096 nombres."""
    _verifier(n, graine)
    return _congruentiel(1229, 1, 4096, graine % 4096, n)


def congruentiel_bits_faibles(n, graine=0):
    """congruentiel_bits_faibles : générateur défectueux qui ne garde que 8 bits et se répète tous les 256 nombres."""
    _verifier(n, graine)
    m = 2 ** 32
    x = graine % m
    valeurs = []
    for _ in range(n):
        x = (1664525 * x + 1013904223) % m
        valeurs.append((x % 256) / 256)
    return valeurs


def carre_du_milieu(n, graine=0):
    """carre_du_milieu : méthode du carré du milieu, qui finit par tourner en rond."""
    _verifier(n, graine)
    x = 100000 + (graine * 104729) % 900000
    valeurs = []
    for _ in range(n):
        x = int(str(x * x).zfill(12)[3:9])
        valeurs.append(x / 10 ** 6)
    return valeurs


BONS = {
    "python_random": python_random,
    "numpy_pcg64": numpy_pcg64,
    "secrets": secrets_systeme,
}

DEFECTUEUX = {
    "randu": randu,
    "courte_periode": congruentiel_courte_periode,
    "bits_faibles": congruentiel_bits_faibles,
    "carre_du_milieu": carre_du_milieu,
}

# Générateurs dont les séries sont reproductibles avec une graine.
REPRODUCTIBLES = {nom: g for nom, g in {**BONS, **DEFECTUEUX}.items() if nom != "secrets"}
