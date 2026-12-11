"""export : enregistre les résultats en tableaux CSV et en graphiques."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # dessine dans des fichiers, sans ouvrir de fenêtre
import matplotlib.pyplot as plt
from scipy.stats import binom

GLOBAL = {"aucune": "global, sans correction", "bonferroni": "global, Bonferroni"}

NOMS_TESTS = {
    "chi2": "χ²",
    "ks": "Kolmogorov-Smirnov",
    "equidistribution": "Équidistribution",
    "serial": "Séries (paires)",
    "serial_3d": "Séries 3D (triplets)",
    "poker": "Poker",
    "ecarts": "Écarts",
    "courses": "Courses",
    "coupons": "Coupons",
}

NOMS_SOURCES = {
    "python_random": "Python (Mersenne Twister)",
    "numpy_pcg64": "NumPy (PCG64)",
    "secrets": "secrets (système)",
    "randu": "RANDU",
    "courte_periode": "Congruentiel, période 4096",
    "bits_faibles": "Congruentiel, bits faibles",
    "carre_du_milieu": "Carré du milieu",
    "valeurs_inegales": "Valeurs inégales",
    "repetitions": "Répétitions",
    "motif_periodique": "Motif périodique",
}


def _lignes_mesure(prefixe, mesure):
    """_lignes_mesure : prépare les lignes d'un tableau de résultats."""
    for nom, c in mesure["par_test"].items():
        yield [*prefixe, nom, c["rejets"], c["appliques"], c["taux"]]
    for correction, libelle in GLOBAL.items():
        g = mesure["global"][correction]
        yield [*prefixe, libelle, g["rejets"], mesure["repetitions"], g["taux"]]


def _ecrire_csv(chemin, entete, lignes):
    """_ecrire_csv : écrit un tableau dans un fichier CSV."""
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(entete)
        for ligne in lignes:
            ecrivain.writerow(["" if v is None else (f"{v:.4f}" if isinstance(v, float) else v) for v in ligne])


def ecrire_csv(dossier, faux, defectueux, puissance, matrice, minimale):
    """ecrire_csv : écrit les cinq tableaux de résultats."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    entete = ["test", "rejets", "series", "taux"]
    _ecrire_csv(
        dossier / "faux_positifs.csv",
        ["generateur", *entete],
        (l for nom, m in faux.items() for l in _lignes_mesure([nom], m)),
    )
    _ecrire_csv(
        dossier / "generateurs_defectueux.csv",
        ["generateur", *entete],
        (l for nom, m in defectueux.items() for l in _lignes_mesure([nom], m)),
    )
    _ecrire_csv(
        dossier / "puissance.csv",
        ["biais", "intensite", *entete],
        (
            l
            for nom, par_e in puissance.items()
            for e, m in par_e.items()
            for l in _lignes_mesure([nom, e], m)
        ),
    )
    tests = list(next(iter(matrice.values())))
    _ecrire_csv(
        dossier / "matrice_test_biais.csv",
        ["biais", *tests],
        ([nom, *(ligne[t] for t in tests)] for nom, ligne in matrice.items()),
    )
    _ecrire_csv(
        dossier / "intensite_minimale.csv",
        ["biais", *tests],
        ([nom, *(ligne[t] for t in tests)] for nom, ligne in minimale.items()),
    )


def graphique_faux_positifs(chemin, faux, alpha=0.05):
    """graphique_faux_positifs : dessine le taux de fausses alarmes de chaque test."""
    premiere = next(iter(faux.values()))
    tests = list(premiere["par_test"])
    repetitions = premiere["repetitions"]
    bas, haut = (binom.ppf(q, repetitions, alpha) / repetitions for q in (0.025, 0.975))

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.axvspan(100 * bas, 100 * haut, color="#e8e8e8", label="variation normale due au hasard")
    ax.axvline(100 * alpha, color="#888", linestyle="--", linewidth=1, label=f"attendu : {100 * alpha:g} %")
    marqueurs = ["o", "s", "^"]
    for i, (nom, mesure) in enumerate(faux.items()):
        taux = [100 * mesure["par_test"][t]["taux"] for t in tests]
        ax.plot(taux, range(len(tests)), marqueurs[i % 3], markersize=7, label=NOMS_SOURCES.get(nom, nom))
    ax.set_yticks(range(len(tests)), [NOMS_TESTS.get(t, t) for t in tests])
    ax.invert_yaxis()
    ax.set_xlim(0, max(12, 100 * haut + 2))
    ax.set_xlabel("Bonnes séries rejetées à tort (%)")
    textes = [
        f"{NOMS_SOURCES.get(nom, nom)} : {100 * m['global']['aucune']['taux']:.1f} % sans correction, "
        f"{100 * m['global']['bonferroni']['taux']:.1f} % avec Bonferroni"
        for nom, m in faux.items()
    ]
    ax.set_title(
        f"Chaque test rejette environ {100 * alpha:g} % des bonnes séries\n"
        f"({repetitions} séries par générateur)",
        loc="left", fontsize=12,
    )
    fig.text(0.01, 0.01, "Verdict global (rejet par au moins un test) — " + " ; ".join(textes),
             fontsize=8, color="#444", wrap=True)
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(axis="x", color="#eee")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(chemin, dpi=150)
    plt.close(fig)


def graphique_puissance(chemin, puissance):
    """graphique_puissance : dessine les courbes de détection selon l'intensité du biais."""
    noms_biais = list(puissance)
    fig, axes = plt.subplots(1, len(noms_biais), figsize=(5 * len(noms_biais), 4.6), sharey=True)
    if len(noms_biais) == 1:
        axes = [axes]
    for ax, nom in zip(axes, noms_biais):
        intensites = sorted(puissance[nom])
        positions = range(len(intensites))
        tests = list(puissance[nom][intensites[0]]["par_test"])
        for t in tests:
            taux = [100 * (puissance[nom][e]["par_test"][t]["taux"] or 0) for e in intensites]
            libelle = NOMS_TESTS.get(t, t)
            if t == "chi2" and "equidistribution" in tests:
                libelle += " (cachée sous Équidistribution : même calcul)"
            ax.plot(positions, taux, marker="o", markersize=3.5, linewidth=1.3, label=libelle)
        globaux = [100 * puissance[nom][e]["global"]["bonferroni"]["taux"] for e in intensites]
        ax.plot(positions, globaux, color="black", linestyle="--", linewidth=2, label="verdict global (Bonferroni)")
        ax.set_xticks(list(positions), [f"{100 * e:g} %" for e in intensites], rotation=45)
        ax.set_title(NOMS_SOURCES.get(nom, nom), fontsize=11)
        ax.set_xlabel("Intensité du biais (part des valeurs touchées)")
        ax.set_ylim(-3, 103)
        ax.grid(color="#eee")
    axes[0].set_ylabel("Séries détectées (%)")
    axes[-1].legend(fontsize=7.5, loc="center left", bbox_to_anchor=(1.02, 0.5))
    fig.suptitle("Plus le biais est fort, plus il est détecté — mais pas par les mêmes tests",
                 x=0.01, ha="left", fontsize=12)
    fig.tight_layout()
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)


def graphique_matrice(chemin, matrice, defectueux, intensite):
    """graphique_matrice : dessine le tableau coloré « quel test détecte quel défaut »."""
    tests = list(next(iter(matrice.values())))
    lignes, valeurs = [], []
    for nom, ligne in matrice.items():
        lignes.append(f"{NOMS_SOURCES.get(nom, nom)} ({100 * intensite:g} %)")
        valeurs.append([ligne[t] for t in tests])
    for nom, m in defectueux.items():
        lignes.append(NOMS_SOURCES.get(nom, nom))
        valeurs.append([m["par_test"][t]["taux"] for t in tests])

    fig, ax = plt.subplots(figsize=(11, 0.55 * len(lignes) + 2))
    grille = [[(v if v is not None else float("nan")) for v in ligne] for ligne in valeurs]
    image = ax.imshow(grille, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i, ligne in enumerate(valeurs):
        for j, v in enumerate(ligne):
            texte = "n/a" if v is None else f"{100 * v:.0f}"
            couleur = "white" if v is not None and v > 0.6 else "black"
            ax.text(j, i, texte, ha="center", va="center", fontsize=9, color=couleur)
    ax.set_xticks(range(len(tests)), [NOMS_TESTS.get(t, t) for t in tests], rotation=35, ha="right")
    ax.set_yticks(range(len(lignes)), lignes)
    ax.axhline(len(matrice) - 0.5, color="black", linewidth=1.5)
    ax.set_title("Quel test détecte quel défaut ? (% de séries détectées)", loc="left", fontsize=12)
    fig.colorbar(image, ax=ax, fraction=0.025, pad=0.02, format=lambda v, _: f"{100 * v:.0f} %")
    fig.tight_layout()
    fig.savefig(chemin, dpi=150)
    plt.close(fig)
