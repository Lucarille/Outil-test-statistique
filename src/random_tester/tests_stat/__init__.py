"""Registre des tests statistiques de la bibliothèque.

Toutes les fonctions du registre s'appellent de la même façon,
TESTS[nom](serie, alpha=0.05), et renvoient un dictionnaire contenant au moins :

    statistique : la valeur calculée par le test (None si elle n'existe pas)
    pvalue      : la p-value du test
    aleatoire   : True si le test ne rejette pas la série au seuil alpha

Pour ajouter un test, il suffit d'écrire sa fonction d'analyse et de l'ajouter ici.
"""

from random_tester.tests_stat.chi2 import analyser_chi2
from random_tester.tests_stat.coupons import analyser_coupons
from random_tester.tests_stat.courses import analyser_courses
from random_tester.tests_stat.ecarts import analyser_ecarts
from random_tester.tests_stat.equidistribution import analyser_equidistribution
from random_tester.tests_stat.ks import analyser_ks
from random_tester.tests_stat.poker import analyser_poker
from random_tester.tests_stat.serial import analyser_serial, analyser_serial_3d

TESTS = {
    "chi2": analyser_chi2,
    "ks": analyser_ks,
    "equidistribution": analyser_equidistribution,
    "serial": analyser_serial,
    "serial_3d": analyser_serial_3d,
    "poker": analyser_poker,
    "ecarts": analyser_ecarts,
    "courses": analyser_courses,
    "coupons": analyser_coupons,
}
