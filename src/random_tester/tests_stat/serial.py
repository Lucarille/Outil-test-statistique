from random_tester.commun import en_chiffres, verifier_alpha, verifier_entier
from random_tester.tests_stat.chi2 import evaluer_classes


def compter_tuples(chiffres, d, dimension=2):
    """Compte les groupes successifs de `dimension` classes, sans chevauchement.

    Avec dimension=2, on lit les paires (x0,x1), (x2,x3), ... ; avec dimension=3,
    les triplets (x0,x1,x2), (x3,x4,x5), ... Chaque groupe possible reçoit un
    numéro de 0 à d**dimension - 1. Les valeurs finales qui ne forment pas un
    groupe complet sont ignorées.
    """
    verifier_entier("d", d, minimum=2)
    verifier_entier("dimension", dimension, minimum=2)
    if any(isinstance(c, bool) or not isinstance(c, int) or not 0 <= c < d for c in chiffres):
        raise ValueError("Chaque chiffre doit être un entier compris entre 0 et d - 1.")
    observes = [0] * (d ** dimension)
    for i in range(0, len(chiffres) - dimension + 1, dimension):
        numero = 0
        for c in chiffres[i:i + dimension]:
            numero = numero * d + c
        observes[numero] += 1
    return observes


def compter_paires(chiffres, d):
    """Compte les paires successives, sans réutiliser une valeur."""
    return compter_tuples(chiffres, d, dimension=2)


def analyser_serial(serie, d=8, alpha=0.05, dimension=2):
    """Teste si les groupes successifs de classes (paires, triplets...) sont équiprobables.

    Il faut au moins 5 groupes attendus par case, soit 5 * d**dimension groupes :
    640 valeurs pour les paires avec d = 8, 25 920 valeurs pour les triplets avec d = 12.
    """
    verifier_entier("d", d, minimum=2)
    verifier_entier("dimension", dimension, minimum=2)
    verifier_alpha(alpha)
    chiffres = en_chiffres(serie, d)
    n_groupes = len(chiffres) // dimension
    if n_groupes == 0:
        raise ValueError("Le test des séries nécessite au moins un groupe complet de valeurs.")
    observes = compter_tuples(chiffres, d, dimension)
    cases = d ** dimension
    attendus = [n_groupes / cases] * cases
    resultat = evaluer_classes(observes, attendus, alpha, fusionner=False)
    resultat["dimension"] = dimension
    return resultat


def analyser_serial_3d(serie, alpha=0.05):
    """Test des séries sur les triplets, avec 12 classes par dimension.

    Certains générateurs ont des défauts visibles seulement en trois dimensions :
    les triplets de RANDU tombent tous sur 15 plans parallèles, espacés d'environ
    0,092. Avec 12 classes, les cases (largeur 1/12, environ 0,083) sont plus fines
    que cet espacement et laissent voir les vides entre les plans. Le test demande
    au moins 25 920 valeurs.
    """
    return analyser_serial(serie, d=12, alpha=alpha, dimension=3)
