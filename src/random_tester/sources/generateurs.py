"""Générateurs de séries : de bons générateurs et des générateurs connus pour être défectueux.

Chaque générateur s'appelle de la même façon, generateur(n, graine), et renvoie une
liste de n nombres réels dans [0, 1[. Avec la même graine, il renvoie toujours la même
série : les expériences sont donc reproductibles (sauf pour `secrets`, voir plus bas).
"""

import random
import secrets as _secrets

import numpy as np

from random_tester.commun import verifier_entier


def _verifier(n, graine):
    verifier_entier("n", n, minimum=1)
    if graine is not None:
        verifier_entier("graine", graine, minimum=0)


# --------------------------------------------------------------------------- #
# Bons générateurs                                                            #
# --------------------------------------------------------------------------- #

def python_random(n, graine=0):
    """Générateur standard de Python (Mersenne Twister), très étudié et fiable."""
    _verifier(n, graine)
    generateur = random.Random(graine)
    return [generateur.random() for _ in range(n)]


def numpy_pcg64(n, graine=0):
    """Générateur moderne de NumPy (PCG64), utilisé par défaut depuis NumPy 1.17."""
    _verifier(n, graine)
    return np.random.default_rng(graine).random(n).tolist()


def secrets_systeme(n, graine=None):
    """Générateur du système d'exploitation, conçu pour la sécurité (module `secrets`).

    Il puise dans l'aléa du système : on ne peut pas lui imposer de graine, donc ses
    séries ne sont pas reproductibles. Le paramètre `graine` est accepté pour garder la
    même façon d'appeler tous les générateurs, mais il est ignoré.
    """
    _verifier(n, graine)
    generateur = _secrets.SystemRandom()
    return [generateur.random() for _ in range(n)]


# --------------------------------------------------------------------------- #
# Générateurs défectueux                                                      #
# --------------------------------------------------------------------------- #

def _congruentiel(a, c, m, x, n):
    """Générateur congruentiel linéaire : x(k+1) = (a x(k) + c) mod m, ramené dans [0, 1[."""
    valeurs = []
    for _ in range(n):
        x = (a * x + c) % m
        valeurs.append(x / m)
    return valeurs


def randu(n, graine=0):
    """RANDU (IBM, années 1960) : x(k+1) = 65539 x(k) mod 2^31.

    Vus trois par trois, ses nombres tombent sur 15 plans parallèles. La graine doit être
    impaire : on utilise 2 x graine + 1.
    """
    _verifier(n, graine)
    return _congruentiel(65539, 0, 2 ** 31, (2 * graine + 1) % 2 ** 31, n)


def congruentiel_courte_periode(n, graine=0):
    """Générateur congruentiel modulo 4096 : il repasse par les mêmes valeurs tous les 4096 nombres.

    Sur une période complète, ses valeurs sont parfaitement réparties ; c'est leur ordre,
    qui se répète, qui le trahit.
    """
    _verifier(n, graine)
    return _congruentiel(1229, 1, 4096, graine % 4096, n)


def congruentiel_bits_faibles(n, graine=0):
    """Générateur congruentiel modulo 2^32 dont on ne garde que les 8 bits de poids faible.

    Les bits de poids faible d'un tel générateur ont une période très courte (ici 256) :
    c'est une erreur classique d'utilisation.
    """
    _verifier(n, graine)
    m = 2 ** 32
    x = graine % m
    valeurs = []
    for _ in range(n):
        x = (1664525 * x + 1013904223) % m
        valeurs.append((x % 256) / 256)
    return valeurs


def carre_du_milieu(n, graine=0):
    """Méthode du carré du milieu (von Neumann, 1946), avec des nombres de 6 chiffres.

    On élève le nombre au carré et on garde les 6 chiffres du milieu. La suite finit
    toujours par tomber dans un petit cycle ou se bloquer sur une valeur (par exemple 0).
    """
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
