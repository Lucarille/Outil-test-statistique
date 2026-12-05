"""Lancer toutes les campagnes du banc de test.

Utilisation, depuis la racine du projet :

    python -m random_tester.banc                 # campagnes complètes (quelques minutes)
    python -m random_tester.banc --rapide        # petite version pour essayer (moins d'une minute)
    python -m random_tester.banc --sortie mes_resultats

Les tableaux (CSV) et les graphiques (PNG) sont écrits dans le dossier de sortie.
"""

import argparse
import time
from pathlib import Path

from random_tester.banc import campagnes, export


def main(arguments=None):
    lecteur = argparse.ArgumentParser(description="Lance les campagnes du banc de test.")
    lecteur.add_argument("--sortie", default="resultats", help="dossier des résultats (défaut : resultats)")
    lecteur.add_argument("--rapide", action="store_true", help="petites campagnes, pour essayer")
    lecteur.add_argument("--alpha", type=float, default=0.05, help="seuil de chaque test (défaut : 0.05)")
    lecteur.add_argument("--secrets", action="store_true", help="ajouter le générateur secrets (non reproductible)")
    options = lecteur.parse_args(arguments)

    if options.rapide:
        reps_fp, reps_def, reps_puis, intensites = 30, 3, 10, (0.0, 0.01, 0.05, 0.2)
    else:
        reps_fp, reps_def, reps_puis, intensites = 300, 20, 100, campagnes.INTENSITES
    intensite_matrice = campagnes.INTENSITE_MATRICE
    sortie = Path(options.sortie)
    debut = time.time()

    print(f"1/3 Faux positifs ({reps_fp} séries par bon générateur)...")
    faux = campagnes.faux_positifs(repetitions=reps_fp, alpha=options.alpha, inclure_secrets=options.secrets)
    for nom, m in faux.items():
        print(f"    {nom:15} rejeté à tort : {100 * m['global']['aucune']['taux']:.1f} % sans correction, "
              f"{100 * m['global']['bonferroni']['taux']:.1f} % avec Bonferroni")

    print(f"2/3 Générateurs défectueux ({reps_def} graines chacun)...")
    defectueux = campagnes.generateurs_defectueux(repetitions=reps_def, alpha=options.alpha)
    for nom, m in defectueux.items():
        print(f"    {nom:15} détecté : {100 * m['global']['bonferroni']['taux']:.0f} % (Bonferroni)")

    print(f"3/3 Puissance ({reps_puis} séries par biais et par intensité)...")
    puissance = campagnes.puissance(repetitions=reps_puis, alpha=options.alpha, intensites=intensites)
    if intensite_matrice not in intensites:
        intensite_matrice = max(intensites)
    matrice = campagnes.matrice(puissance, intensite_matrice)
    minimale = campagnes.intensite_minimale(puissance)

    export.ecrire_csv(sortie, faux, defectueux, puissance, matrice, minimale)
    export.graphique_faux_positifs(sortie / "faux_positifs.png", faux, options.alpha)
    export.graphique_puissance(sortie / "courbes_puissance.png", puissance)
    export.graphique_matrice(sortie / "matrice_test_biais.png", matrice, defectueux, intensite_matrice)
    print(f"Terminé en {time.time() - debut:.0f} s. Résultats dans : {sortie.resolve()}")


if __name__ == "__main__":
    main()
