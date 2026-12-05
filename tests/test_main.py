import importlib.util
from pathlib import Path

import pytest

CHEMIN_MAIN = Path(__file__).resolve().parent.parent / "main.py"
_spec = importlib.util.spec_from_file_location("programme_principal", CHEMIN_MAIN)
programme = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(programme)


def test_lire_serie_accepte_virgule_lignes_vides_et_commentaires(tmp_path):
    fichier = tmp_path / "serie.txt"
    fichier.write_text("# ma série\n0.25\n\n0,5\n  0.75  \n", encoding="utf-8")
    assert programme.lire_serie(fichier) == [0.25, 0.5, 0.75]


def test_lire_serie_signale_la_ligne_fautive(tmp_path):
    fichier = tmp_path / "serie.txt"
    fichier.write_text("0.25\nbonjour\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Ligne 2"):
        programme.lire_serie(fichier)


def test_sauver_puis_relire_donne_la_meme_serie(tmp_path):
    serie = programme.GENERATEURS["python_random"](100, 3)
    fichier = tmp_path / "serie.txt"
    programme.sauver_serie(fichier, serie)
    assert programme.lire_serie(fichier) == serie


def test_bonne_serie_acceptee(capsys):
    assert programme.main(["--generateur", "python_random"]) == 0
    sortie = capsys.readouterr().out
    assert "ACCEPTÉE" in sortie


def test_randu_rejete(capsys):
    assert programme.main(["--generateur", "randu"]) == 0
    sortie = capsys.readouterr().out
    assert "REJETÉE" in sortie and "serial_3d" in sortie


def test_analyse_d_un_fichier_avec_morceaux(tmp_path, capsys):
    fichier = tmp_path / "serie.txt"
    assert programme.main(["--generateur", "courte_periode", "--sauver", str(fichier)]) == 0
    capsys.readouterr()
    assert programme.main([str(fichier), "--blocs", "5"]) == 0
    sortie = capsys.readouterr().out
    assert "Analyse par morceaux (5 morceaux)" in sortie
    assert "REJETÉE" in sortie


def test_fichier_absent_message_clair(capsys):
    assert programme.main(["fichier_qui_n_existe_pas.txt"]) == 1
    assert "Erreur" in capsys.readouterr().err


def test_valeur_hors_intervalle_message_clair(tmp_path, capsys):
    fichier = tmp_path / "serie.txt"
    fichier.write_text("0.5\n1.5\n", encoding="utf-8")
    assert programme.main([str(fichier)]) == 1
    assert "hors de [0, 1[" in capsys.readouterr().err
