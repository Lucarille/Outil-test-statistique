# Outil de tests statistiques pour séries aléatoires



## Contenu du projet

```text
.
├── README.md
├── pyproject.toml
├── main.py                         # Fichier vide, non utilisé par la bibliothèque
├── src/
│   └── random_tester/
│       ├── __init__.py
│       ├── commun.py                # Validation et outils mathématiques partagés
│       └── tests_stat/
│           ├── __init__.py
│           ├── chi2.py              # Calculs généraux du chi carré
│           ├── equidistribution.py  # Répartition des valeurs en classes
│           ├── ks.py                # Kolmogorov-Smirnov
│           ├── serial.py            # Paires successives
│           ├── poker.py             # Nombre de valeurs distinctes par main
│           ├── ecarts.py            # Écarts entre valeurs d'un intervalle
│           ├── courses.py           # Longueurs des courses croissantes et décroissantes
│           └── coupons.py           # Longueur pour observer toutes les classes
└── tests/                            # Tests automatisés pytest
```

Le code source est sous `src/random_tester/`. Les tests pytest sont séparés dans `tests/`. `pyproject.toml` déclare SciPy et indique à pytest d'ajouter `src` au chemin d'importation. Les fichiers `__init__.py` sont présents mais ne réexportent pas les fonctions : il faut les importer depuis leur module.

## Installation et utilisation

Depuis la racine du dépôt, installez les dépendances :

```powershell
python -m pip install -e . pytest
```

Les fonctions d'analyse reçoivent une séquence de nombres réels dans l'intervalle `[0, 1[`. Exemple avec une liste déjà chargée en mémoire :

```python
from random_tester.tests_stat.ks import analyser_ks
from random_tester.tests_stat.equidistribution import analyser_equidistribution

serie = [0.12, 0.83, 0.41, 0.07, 0.69] * 100

print(analyser_ks(serie))
print(analyser_equidistribution(serie))
```

Une série enregistrée dans un fichier texte (un nombre par ligne) peut être lue ainsi :

```python
from pathlib import Path

from random_tester.tests_stat.courses import analyser_courses

serie = [
    float(ligne)
    for ligne in Path("sequence.txt").read_text(encoding="utf-8").splitlines()
    if ligne.strip()
]
resultat = analyser_courses(serie)
print(resultat)
```

Le projet fournit les analyses, mais ne collecte pas lui-même les données et ne lance pas encore les huit analyses depuis un banc de test commun. L'utilisateur doit fournir la séquence.

## Conventions d'entrée et de sortie

- Une série doit être non vide et contenir des nombres réels finis dans `[0, 1[`.
- Les booléens ne sont pas acceptés comme nombres.
- Les paramètres `alpha` doivent être strictement compris entre 0 et 1. Par défaut, `alpha=0.05`.
- Les fonctions d'analyse renvoient une p-value et une décision `aleatoire`; le test des courses fournit les deux p-values séparément dans ses résultats croissant et décroissant, sans p-value combinée.
- `aleatoire` est un booléen qui vaut `True` quand la p-value est supérieure ou égale à `alpha`. Cela veut dire « le test ne rejette pas l'hypothèse testée », pas « la série est prouvée aléatoire ».
- `analyser_chi2` et `analyser_equidistribution` exigent au moins 5 observations attendues par classe, condition d'utilisation usuelle de l'approximation par le chi carré.
- Les tests du chi carré utilisés par `serial`, `poker`, `ecarts` et `coupons` regroupent par défaut les classes ayant de faibles effectifs attendus. Ils exigent au moins deux classes et un effectif attendu d'au moins 5 après regroupement. Si cette condition ne peut pas être remplie, ils lèvent `ValueError`.
- Les petits modules utilitaires sont aussi appelables directement. Les paramètres décrits ci-dessous s'appliquent même lorsqu'on utilise une fonction de comptage ou de calcul seule.

Les erreurs d'entrée sont signalées par `ValueError`. Les valeurs tolérées par les fonctions de comptage sont en général les mêmes que celles des fonctions d'analyse ; voir les précisions par module, notamment pour les données regroupées par paires ou par mains.

## Modules et fonctions

### `random_tester.commun`

Outils partagés par les tests. Ce module ne dépend pas des modules statistiques.

- `verifier_entier(nom, valeur, minimum=1)` — Vérifie qu'un paramètre est un entier Python (un booléen ne compte pas comme un entier ici) et respecte sa borne minimale. Lève `ValueError` sinon.
- `verifier_alpha(alpha)` — Vérifie que le seuil est un nombre réel fini strictement entre 0 et 1.
- `verifier_serie(serie)` — Vérifie que l'entrée est une séquence non vide et que chaque valeur est un nombre réel fini de `[0, 1[`. Elle lève `ValueError` en cas de séquence non prise en charge ou de valeur invalide.
- `en_chiffres(serie, d)` — Valide la série, puis transforme chaque valeur `x` en classe `int(x * d)`, donc en un entier de `0` à `d-1`. `d` doit être un entier au moins égal à 2.
- `stirling2(n, k)` — Calcule le nombre de Stirling de seconde espèce `S(n, k)` par programmation dynamique, avec la récurrence `S(n,k) = k*S(n-1,k) + S(n-1,k-1)`. `n` et `k` doivent être des entiers non négatifs ; les cas `k > n` et `k = 0` sont traités.

### `random_tester.tests_stat.chi2`

Contient le calcul de référence utilisé par le test du chi carré et par plusieurs tests de Knuth.

- `_verifier_effectifs(observes, attendus)` — Vérifie l'alignement des listes, leur longueur minimale et la validité des effectifs (observés finis et positifs ou nuls ; attendus finis et strictement positifs). Fonction interne de validation.
- `_verifier_seuil(seuil)` — Vérifie que le seuil d'effectif est fini et strictement positif. Fonction interne de validation.
- `calculer_chi2_general(observes, attendus)` — Calcule `Σ (observé - attendu)² / attendu`. Cette version accepte un effectif attendu différent dans chaque classe et exige que les sommes observée et attendue soient égales.
- `compter_classes(serie, k)` — Valide la série et `k`, puis compte les valeurs dans `k` intervalles de même largeur sur `[0, 1[`.
- `calculer_chi2(compteur)` — Calcule le chi carré d'équiprobabilité. L'effectif attendu est `n / k` pour chaque classe et le calcul est délégué à `calculer_chi2_general`.
- `calculer_pvalue(chi2, ddl)` — Calcule la probabilité de queue supérieure de la loi du chi carré de SciPy. `ddl` doit être un entier positif ; la statistique doit être finie et positive ou nulle.
- `fusionner_petites_classes(observes, attendus, seuil=5)` — Regroupe la classe dont l'effectif attendu est le plus faible avec une classe voisine, puis recommence tant que possible. Les classes sont conservées dans leur ordre. Le regroupement s'arrête quand toutes les classes atteignent le seuil ou qu'il ne reste que deux classes.
- `evaluer_classes(observes, attendus, alpha=0.05, fusionner=True, seuil=5)` — Valide et, par défaut, regroupe les classes trop petites. Calcule ensuite la statistique, les degrés de liberté (`nombre de classes - 1`) et la p-value. Renvoie aussi les effectifs finaux sous `observes` et `attendus`.
- `analyser_chi2(serie, k=10, alpha=0.05)` — Enchaîne le comptage des classes équiprobables, le chi carré et sa p-value. Exige au moins 5 observations attendues par classe. Renvoie `compteur`, `chi2`, `ddl`, `pvalue` et `aleatoire`.

### `random_tester.tests_stat.equidistribution`

- `analyser_equidistribution(serie, d=10, alpha=0.05)` — Découpe la série en `d` classes de même largeur et teste leur équiprobabilité avec le calcul de chi carré partagé. Exige au moins 5 observations attendues par classe. Renvoie `compteur`, `chi2`, `ddl`, `pvalue` et `aleatoire`. Ce test regarde les fréquences, pas l'ordre des valeurs.

### `random_tester.tests_stat.ks`

Teste l'adéquation à la loi uniforme continue sur `[0, 1[` avec le test à un échantillon de Kolmogorov-Smirnov.

- `calculer_ks(serie)` — Valide et trie la série, puis calcule l'écart maximal entre sa fonction de répartition empirique et la fonction uniforme. Les deux côtés de chaque observation sont considérés dans le calcul de `D`.
- `calculer_pvalue_ks(d, n)` — Calcule la p-value avec `scipy.stats.kstwo.sf`, pour une statistique `D` entre 0 et 1 et une taille d'échantillon entière positive.
- `analyser_ks(serie, alpha=0.05)` — Calcule `D`, puis sa p-value et la décision au seuil choisi. Renvoie `d`, `pvalue` et `aleatoire`.

### `random_tester.tests_stat.serial`

Teste les fréquences des paires de classes successives.

- `compter_paires(chiffres, d)` — Compte les paires non chevauchantes `(x0,x1), (x2,x3), ...` parmi les classes `0` à `d-1`. Si le nombre de valeurs est impair, la dernière valeur est ignorée. La fonction vérifie la plage des classes.
- `analyser_serial(serie, d=8, alpha=0.05)` — Convertit la série en classes, compte les paires non chevauchantes, puis compare les `d²` paires possibles à une distribution uniforme. La dernière valeur est ignorée en cas de longueur impaire. Comme le regroupement des classes est désactivé, il faut au moins `5 × d²` paires, soit 640 valeurs pour `d=8`, pour avoir 5 observations attendues par catégorie ; sinon le test échoue explicitement.

### `random_tester.tests_stat.poker`

Découpe les valeurs converties en classes en mains successives, puis examine le nombre de valeurs distinctes dans chaque main.

- `classer_mains(chiffres, taille_main=5)` — Parcourt des mains non chevauchantes et incrémente la catégorie correspondant au nombre de valeurs distinctes. Les valeurs finales ne formant pas une main complète sont ignorées.
- `probabilites_poker(d, taille_main=5)` — Calcule la probabilité théorique de chaque nombre possible de valeurs distinctes. Le calcul utilise les arrangements de `d` classes et les nombres de Stirling pour compter les partitions d'une main.
- `analyser_poker(serie, d=10, taille_main=5, alpha=0.05)` — Convertit la série en classes, compte les catégories de mains, calcule leurs effectifs attendus et les évalue avec le chi carré. Les classes trop petites sont regroupées ; les mains incomplètes à la fin de la série sont ignorées. Le nombre de mains nécessaire dépend des probabilités des catégories et du regroupement ; une séquence courte peut donc être refusée même si elle contient des mains complètes.

`d` et `taille_main` doivent être des entiers positifs, et `d` doit être au moins 2. Il faut suffisamment de mains pour obtenir des effectifs attendus acceptables.

### `random_tester.tests_stat.ecarts`

Étudie le nombre de valeurs hors d'un intervalle avant le prochain retour dans cet intervalle.

- `calculer_ecarts(serie, borne_basse=0.0, borne_haute=0.5)` — Valide la série et les bornes, puis renvoie les nombres de valeurs hors de `[borne_basse, borne_haute[` observées entre deux passages dans l'intervalle. Les valeurs avant le premier passage et l'écart non terminé après le dernier passage sont ignorés.
- `analyser_ecarts(serie, borne_basse=0.0, borne_haute=0.5, t=20, alpha=0.05)` — Calcule les écarts, construit les effectifs attendus selon une loi géométrique de probabilité de succès `p = borne_haute - borne_basse`, puis applique le chi carré. Les écarts d'au moins `t` sont rassemblés dans une catégorie. Les bornes doivent vérifier `0 <= borne_basse < borne_haute <= 1`; `t` est un entier positif. Un intervalle couvrant tout `[0, 1[` n'est pas accepté par le test, car il ne définit pas de probabilité de retour inférieure à 1.

### `random_tester.tests_stat.courses`

L'extrait de notes de cours fourni, section 6.6, demande de compter séparément les courses croissantes et décroissantes, en ignorant le premier élément de chaque nouvelle course. La probabilité d'une longueur exacte `r` est `1/r! - 1/(r+1)!`. Les longueurs observées sont évaluées par un chi carré ; les catégories à faible effectif attendu sont regroupées conformément aux indications générales du chapitre.

- `probabilite_course(longueur)` — Calcule la probabilité théorique d'une course de longueur exacte.
- `compter_courses(serie, direction="croissante")` — Compte les courses dans la direction demandée après avoir ignoré le premier élément de chaque nouvelle course. Les comparaisons sont linéaires ; une égalité termine une course.
- `analyser_courses(serie, alpha=0.05)` — Évalue indépendamment les distributions de longueurs croissantes et décroissantes. Renvoie deux résultats, `croissantes` et `decroissantes`, chacun avec la statistique du chi carré, ses degrés de liberté, la p-value, les effectifs observés et attendus, et une décision au seuil `alpha`. Le résultat supérieur `aleatoire` vaut `True` uniquement si les deux analyses ne rejettent pas leur hypothèse. Ce verdict global n'est pas calibré à un taux de faux rejet de `alpha`, car les notes ne donnent pas de règle de combinaison ou de correction pour les deux tests.

### `random_tester.tests_stat.coupons`

Examine la longueur d'un segment nécessaire pour observer toutes les `d` classes. Dès qu'elles ont toutes été vues, un nouveau segment commence.

- `longueurs_segments(chiffres, d)` — Renvoie la longueur de chaque segment complet. Un segment final qui n'a pas encore vu toutes les classes est ignoré.
- `probabilite_segment(d, r)` — Calcule la probabilité théorique qu'un segment complet ait exactement `r` valeurs, à l'aide de `d! / dʳ * S(r-1, d-1)`.
- `analyser_coupons(serie, d=5, t=None, alpha=0.05)` — Convertit la série en classes, mesure les segments complets et compare leurs longueurs attendues et observées avec un chi carré. `t` regroupe toutes les longueurs au moins égales à cette valeur et doit être supérieur à `d`. Si aucun segment complet n'apparaît, une borne supérieure de probabilité est utilisée : si l'absence reste plausible, une erreur indique que la série est trop courte ; sinon le résultat signale le rejet, avec `chi2` et `ddl` à `None`. Dans ce cas, `pvalue` contient cette borne conservatrice, pas une p-value exacte.

## Exécuter les tests automatisés

À la racine du projet :

```powershell
python -m pytest -q
```

La suite vérifie des résultats calculés à la main, compare certains calculs à SciPy, vérifie la détection de biais construits et estime le taux de rejet sur des séries pseudo-aléatoires. Elle teste aussi les entrées invalides. Ces vérifications valident l'implémentation et quelques comportements ; elles ne certifient pas un générateur pour tous les usages.

## Limites d'interprétation

- L'ensemble ne prouve pas qu'un générateur est aléatoire ou sûr pour la cryptographie. Les tests statistiques cherchent des anomalies observables dans une séquence finie.
- Le test KS et plusieurs tests de Knuth supposent des observations uniformes et indépendantes. Une série issue d'une autre distribution n'est pas évaluée selon la bonne hypothèse.
- Les tests qui utilisent une approximation du chi carré exigent des effectifs attendus suffisants (au moins 5 après regroupement, ou par classe pour `analyser_chi2` et `analyser_equidistribution`). Cela reste une règle pratique d'approximation, pas une garantie de précision pour tout jeu de données.
- Le calcul de la p-value KS utilise la loi continue exacte (`kstwo`). Les données discrètes comportant beaucoup d'égalités ne respectent pas exactement cette hypothèse.
- Le test des courses suit la méthode décrite dans la section 6.6 des notes fournies. Une égalité interrompt la course stricte ; les notes ne précisent pas séparément un traitement statistique des égalités, ce qui limite l'interprétation de séquences discrètes qui en contiennent souvent.
- Réussir un test signifie ne pas rejeter son hypothèse au seuil choisi. Échouer un test signale un écart statistique, pas nécessairement la cause de cet écart.
- Appliquer plusieurs tests augmente le risque global de faux rejet. La dépendance entre ces tests et une règle de décision globale devront être évaluées dans le futur banc d'essai.
- Aucun générateur de nombres, module d'injection de biais, rapport de campagne ou interface de lancement groupé n'est encore fourni.
