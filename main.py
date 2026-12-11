"""main : analyse une série (fichier ou générateur) avec les 9 tests et affiche le verdict."""

import argparse
import sys
from pathlib import Path

try:
    import random_tester
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from random_tester.banc import analyser_par_blocs, appliquer_tests, verdict_global
from random_tester.sources import BONS, DEFECTUEUX
from random_tester.tests_stat import TESTS

GENERATEURS = {**BONS, **DEFECTUEUX}


def lire_serie(chemin):
    """lire_serie : lit un fichier texte contenant un nombre par ligne."""
    serie = []
    with open(chemin, encoding="utf-8") as fichier:
        for numero, ligne in enumerate(fichier, start=1):
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#"):
                continue
            try:
                serie.append(float(ligne.replace(",", ".")))
            except ValueError:
                raise ValueError(f"Ligne {numero} : « {ligne} » n'est pas un nombre.") from None
    return serie


def sauver_serie(chemin, serie):
    """sauver_serie : enregistre une série dans un fichier texte, un nombre par ligne."""
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.writelines(f"{x!r}\n" for x in serie)


def afficher(serie, alpha, nb_blocs=None):
    """afficher : lance les tests sur la série et affiche les verdicts."""
    print(f"Série de {len(serie)} nombres, seuil de chaque test : {100 * alpha:g} %\n")
    resultats = appliquer_tests(serie, alpha=alpha)
    print(f"{'Test':18} {'p-value':>10}   Verdict")
    print("-" * 46)
    for nom, r in resultats.items():
        if r["erreur"]:
            print(f"{nom:18} {'-':>10}   non applicable ({r['erreur']})")
        else:
            verdict = "rien de suspect" if r["aleatoire"] else "SUSPECT"
            print(f"{nom:18} {r['pvalue']:>10.4f}   {verdict}")

    if nb_blocs:
        print(f"\nAnalyse par morceaux ({nb_blocs} morceaux) :")
        for nom, analyser in TESTS.items():
            try:
                b = analyser_par_blocs(serie, analyser, nb_blocs, alpha)
                verdict = "rien de suspect" if b["aleatoire"] else "SUSPECT"
                print(f"  {nom:16} {b['statistique']:>2} morceau(x) rejeté(s) sur {nb_blocs}   {verdict}")
            except ValueError:
                print(f"  {nom:16} non applicable (morceaux trop courts)")

    sans = verdict_global(resultats, alpha, "aucune")
    avec = verdict_global(resultats, alpha, "bonferroni")
    print(f"\nVerdict global (correction de Bonferroni, seuil {100 * avec['seuil']:.2f} % par test) :")
    if avec["aleatoire"]:
        print("  ACCEPTÉE : aucun test ne trouve de défaut significatif.")
    else:
        print(f"  REJETÉE par : {', '.join(avec['rejete_par'])}")
    if sans["aleatoire"] != avec["aleatoire"]:
        print(f"  (Sans correction, la série aurait été rejetée par : {', '.join(sans['rejete_par'])})")
    return avec


def main(arguments=None):
    """main : lit les options de la ligne de commande et lance l'analyse."""
    lecteur = argparse.ArgumentParser(description="Analyse une série de nombres entre 0 et 1.")
    source = lecteur.add_mutually_exclusive_group(required=True)
    source.add_argument("fichier", nargs="?", help="fichier texte, un nombre par ligne")
    source.add_argument("--generateur", choices=sorted(GENERATEURS), help="analyser une série produite par ce générateur")
    lecteur.add_argument("-n", type=int, default=30000, help="taille de la série générée (défaut : 30000)")
    lecteur.add_argument("--graine", type=int, default=1, help="graine du générateur (défaut : 1)")
    lecteur.add_argument("--sauver", help="enregistrer la série générée dans ce fichier")
    lecteur.add_argument("--alpha", type=float, default=0.05, help="seuil de chaque test (défaut : 0.05)")
    lecteur.add_argument("--blocs", type=int, help="ajouter l'analyse par morceaux, avec ce nombre de morceaux")
    options = lecteur.parse_args(arguments)

    try:
        if options.generateur:
            serie = GENERATEURS[options.generateur](options.n, options.graine)
            print(f"Générateur : {options.generateur} (graine {options.graine})")
            if options.sauver:
                sauver_serie(options.sauver, serie)
                print(f"Série enregistrée dans {options.sauver}")
        else:
            serie = lire_serie(options.fichier)
        afficher(serie, options.alpha, options.blocs)
    except (OSError, ValueError) as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
