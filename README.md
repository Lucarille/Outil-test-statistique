# Outil de tests statistiques pour séries aléatoires

## Présentation du projet

Ce projet consiste à développer une bibliothèque Python permettant de vérifier certaines propriétés statistiques d'une série de nombres aléatoires. Pour cela, plusieurs tests sont utilisés, notamment le chi carré, le test de Kolmogorov-Smirnov et les six tests empiriques de Knuth.

La bibliothèque est organisée en plusieurs modules. Chaque module contient les fonctions nécessaires pour effectuer un test ou un calcul particulier. Un registre appelé `TESTS` permet également de retrouver les différentes fonctions d'analyse et de les exécuter de la même manière.

## Organisation des fichiers

```text
.
├── README.md
├── pyproject.toml
├── main.py
├── src/
│   └── random_tester/
│       ├── __init__.py
│       ├── commun.py
│       └── tests_stat/
│           ├── __init__.py
│           ├── chi2.py
│           ├── equidistribution.py
│           ├── ks.py
│           ├── serial.py
│           ├── poker.py
│           ├── ecarts.py
│           ├── courses.py
│           └── coupons.py
└── tests/
```

Le code de la bibliothèque se trouve dans `src/random_tester/`. Le dossier `tests/` contient les tests automatisés qui permettent de vérifier les résultats des fonctions.

Le fichier `commun.py` regroupe les vérifications et les calculs utilisés dans plusieurs modules. Le dossier `tests_stat/` contient les différents tests statistiques. Chaque test peut être utilisé directement depuis son module, mais il est aussi possible de passer par le registre `TESTS`.

Le fichier `pyproject.toml` contient les informations nécessaires à l'installation du projet, ses dépendances et la configuration de pytest. Le fichier `main.py` est présent dans le projet, mais il n'est pas utilisé par la bibliothèque.

## Installation et utilisation

Pour installer le projet, il faut ouvrir un terminal à la racine du dépôt et exécuter la commande suivante :

```powershell
python -m pip install -e ".[dev]"
```

Cette commande installe la bibliothèque en mode développement ainsi que les dépendances nécessaires.

### Utiliser un test directement

Les fonctions d'analyse prennent en entrée une série de nombres réels compris entre 0 inclus et 1 exclu.

Par exemple, pour tester l'équidistribution et utiliser le test de Kolmogorov-Smirnov, on peut écrire :

```python
from random_tester.tests_stat.ks import analyser_ks
from random_tester.tests_stat.equidistribution import analyser_equidistribution

serie = [0.12, 0.83, 0.41, 0.07, 0.69] * 100

print(analyser_ks(serie))
print(analyser_equidistribution(serie))
```

Les deux fonctions analysent la même série, mais elles ne vérifient pas la même propriété. Le test KS compare la distribution observée à la loi uniforme continue, tandis que le test d'équidistribution vérifie la répartition des valeurs entre plusieurs classes.

### Utiliser le registre `TESTS`

Le registre permet d'exécuter les analyses sans avoir à importer chaque fonction séparément.

Voici un exemple avec une série générée à l'aide du module `random` :

```python
import random

from random_tester import TESTS

generateur = random.Random(1)
serie = [generateur.random() for _ in range(30000)]

for nom, analyser in TESTS.items():
    resultat = analyser(serie, alpha=0.05)
    print(nom, resultat["pvalue"], resultat["aleatoire"])
```

Dans cet exemple, le générateur produit 30 000 valeurs. Chaque fonction enregistrée dans `TESTS` reçoit la même série et utilise un seuil de 5 %.

Le résultat affiche le nom du test, sa p-value et la décision obtenue. Selon les paramètres d'un test, une série peut toutefois être trop courte pour permettre son exécution.

### Lire une série depuis un fichier

Il est aussi possible de charger les valeurs depuis un fichier texte contenant un nombre par ligne.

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

Le fichier `sequence.txt` doit contenir des nombres valides. La fonction d'analyse vérifie ensuite les données avant d'effectuer les calculs.

Pour le moment, la bibliothèque ne génère pas elle-même les séries à tester et ne lance pas encore tous les tests dans un banc d'essai commun. Il faut donc fournir les données avant de commencer l'analyse.

## Règles générales

### Données en entrée

Les fonctions utilisent une série non vide de nombres réels finis compris dans l'intervalle `[0, 1[`. Les booléens ne sont pas acceptés comme nombres.

Les paramètres `alpha` représentent le seuil de signification. Ils doivent être strictement compris entre 0 et 1. La valeur utilisée par défaut est `0.05`.

Les fonctions de validation signalent les entrées incorrectes avec une exception `ValueError`.

### Résultats des analyses

Chaque fonction d'analyse renvoie au minimum trois informations :

- `statistique` : la valeur calculée par le test ;
- `pvalue` : la p-value obtenue ;
- `aleatoire` : la décision prise à partir du seuil de signification.

La clé `aleatoire` vaut `True` lorsque la p-value est supérieure ou égale à `alpha`. Dans ce cas, le test ne rejette pas l'hypothèse étudiée. Cela ne signifie pas que la série est forcément aléatoire.

D'autres informations peuvent être renvoyées selon le test, comme le chi carré, les degrés de liberté, les effectifs observés ou la valeur de la statistique KS.

### Conditions d'utilisation du chi carré

L'approximation par la loi du chi carré nécessite des effectifs attendus suffisamment grands.

Pour `analyser_chi2` et `analyser_equidistribution`, chaque classe doit avoir un effectif attendu d'au moins 5.

Dans les tests `serial`, `poker`, `ecarts` et `coupons`, les classes ayant de faibles effectifs attendus sont regroupées par défaut. Il faut ensuite conserver au moins deux classes, chacune avec un effectif attendu d'au moins 5. Si ces conditions ne peuvent pas être respectées, la fonction lève une exception `ValueError`.

Les fonctions de comptage et les fonctions de calcul peuvent aussi être utilisées séparément. Elles appliquent leurs propres règles de validation, décrites dans les sections suivantes.

## Description des modules

### 1. Module `random_tester.commun`

Ce module contient les fonctions communes aux différents tests. Il permet notamment de vérifier les paramètres et de réaliser quelques calculs mathématiques utilisés à plusieurs endroits.

**`verifier_entier(nom, valeur, minimum=1)`**

Vérifie que la valeur est un entier Python et qu'elle respecte la limite minimale demandée. Les booléens ne sont pas acceptés, même si Python les considère comme un type d'entier.

**`verifier_alpha(alpha)`**

Vérifie que le seuil de signification est un nombre réel fini strictement compris entre 0 et 1.

**`verifier_serie(serie)`**

Vérifie que la série est valide : elle doit être non vide et contenir uniquement des nombres réels finis de l'intervalle `[0, 1[`. Une erreur est signalée si les données ne respectent pas ces conditions.

**`en_chiffres(serie, d)`**

Transforme les valeurs de la série en classes entières. Le paramètre `d` indique le nombre de classes.

Chaque valeur `x` est convertie avec la formule :
int(x * d)


Les classes obtenues vont de `0` à `d-1`. Le paramètre `d` doit être un entier supérieur ou égal à 2.

**`stirling2(n, k)`**

Calcule le nombre de Stirling de seconde espèce \(S(n,k)\). Ce nombre représente le nombre de façons de répartir `n` éléments dans `k` groupes non vides.

Le calcul utilise la récurrence suivante :

\[
S(n,k)=kS(n-1,k)+S(n-1,k-1)
\]

La fonction utilise la programmation dynamique pour éviter de refaire plusieurs fois les mêmes calculs. Les paramètres `n` et `k` doivent être des entiers non négatifs. Les cas où `k > n` ou `k = 0` sont également traités.

### 2. Module `random_tester.tests_stat.chi2`

Ce module regroupe les calculs liés au test du chi carré. Il sert aussi aux autres tests qui utilisent cette statistique pour comparer les effectifs observés aux effectifs théoriques.

**`calculer_chi2_general(observes, attendus)`**

Calcule la statistique du chi carré à partir des effectifs observés et attendus.
Cette fonction accepte des effectifs attendus différents selon les classes. Elle vérifie également que les sommes des effectifs observés et attendus sont égales.

**`compter_classes(serie, k)`**

Répartit les valeurs dans `k` intervalles de même largeur sur `[0, 1[` et compte le nombre de valeurs présentes dans chaque intervalle. La série et le paramètre `k` sont validés avant le comptage.

**`calculer_chi2(compteur)`**

Calcule le chi carré dans le cas où toutes les classes ont la même probabilité.
Le calcul est ensuite effectué par `calculer_chi2_general`.

**`calculer_pvalue(chi2, ddl)`**

Calcule la p-value associée à une statistique du chi carré. La fonction utilise `scipy.stats.chi2.sf` pour obtenir la probabilité de queue supérieure.

Les degrés de liberté `ddl` doivent être un entier positif. La statistique doit être finie et supérieure ou égale à zéro.

**`fusionner_petites_classes(observes, attendus, seuil=5)`**

Certaines classes peuvent avoir des effectifs attendus trop faibles pour appliquer correctement l'approximation du chi carré. Cette fonction les regroupe avec une classe voisine.

Le regroupement commence par la classe ayant le plus petit effectif attendu. Les classes voisines sont fusionnées tout en conservant leur ordre. L'opération continue tant que cela est possible, jusqu'à ce que les classes respectent le seuil ou qu'il ne reste que deux classes.

**`evaluer_classes(observes, attendus, alpha=0.05, fusionner=True, seuil=5)`**

Évalue les effectifs observés à partir des effectifs attendus. Par défaut, les petites classes sont regroupées avant le calcul.

La fonction calcule ensuite la statistique du chi carré, les degrés de liberté et la p-value. Elle renvoie également les effectifs observés et attendus après regroupement.

**`analyser_chi2(serie, k=10, alpha=0.05)`**

C'est la fonction d'analyse complète du chi carré. Elle compte les valeurs dans les classes, calcule la statistique et détermine la p-value.

Le nombre de classes est fixé par `k`, qui vaut 10 par défaut. Le test exige au moins 5 observations attendues par classe.

Le résultat contient notamment `statistique`, `compteur`, `chi2`, `ddl`, `pvalue` et `aleatoire`.

### 3. Module `random_tester.tests_stat.equidistribution`

Ce module contient le test d'équidistribution. Il permet de vérifier si les valeurs d'une série sont réparties de manière uniforme entre plusieurs classes.

**`analyser_equidistribution(serie, d=10, alpha=0.05)`**

La série est découpée en `d` classes de même largeur, puis les effectifs observés sont comparés aux effectifs attendus à l'aide du chi carré.

Le paramètre `d` vaut 10 par défaut. Comme pour le test général du chi carré, chaque classe doit avoir un effectif attendu d'au moins 5.

La fonction renvoie `statistique`, `compteur`, `chi2`, `ddl`, `pvalue` et `aleatoire`.

Ce test s'intéresse uniquement au nombre de valeurs dans chaque classe, sans tenir compte de leur ordre dans la série. Il correspond à la forme du test d'équidistribution de Knuth utilisée dans ce projet. Son calcul est le même que celui de `analyser_chi2` lorsque `k=d`.

### 4. Module `random_tester.tests_stat.ks`

Ce module implémente le test de Kolmogorov-Smirnov à un échantillon. Il sert à comparer la distribution observée à une loi uniforme continue sur `[0, 1[`.

**`calculer_ks(serie)`**

La fonction vérifie la série, trie les valeurs et calcule la plus grande différence entre la fonction de répartition empirique et la fonction de répartition théorique uniforme.

Le calcul tient compte des deux côtés de chaque observation afin d'obtenir la statistique maximale.

**`calculer_pvalue_ks(d, n)`**

Calcule la p-value associée à la statistique KS. Le calcul utilise `scipy.stats.kstwo.sf`, qui fournit la probabilité de queue supérieure de la loi de Kolmogorov-Smirnov pour un échantillon de taille `n`.

La statistique `d` doit être comprise entre 0 et 1 et `n` doit être un entier positif.

**`analyser_ks(serie, alpha=0.05)`**

Effectue le test complet : calcul de \(D\), calcul de la p-value et comparaison avec le seuil choisi.

Le résultat contient `statistique`, `d`, `pvalue` et `aleatoire`. La valeur de `statistique` correspond à \(D\).

### 5. Module `random_tester.tests_stat.serial`

Le test des séries étudie la répartition des groupes de valeurs qui se suivent. Il permet notamment de repérer certains défauts qui ne sont pas visibles lorsqu'on examine uniquement les fréquences individuelles.

Dans ce projet, le test est réalisé sur des paires ou des triplets de classes successives.

**`compter_tuples(chiffres, d, dimension=2)`**

Compte les groupes non chevauchants de `dimension` valeurs.

Pour les paires, les groupes sont formés de cette manière :

```text
(x0, x1), (x2, x3), (x4, x5), ...
```

Pour les triplets, chaque groupe contient trois valeurs successives. Les valeurs restantes à la fin de la série sont ignorées si elles ne permettent pas de former un groupe complet.

La fonction vérifie également que les classes utilisées appartiennent à l'intervalle valide.

**`compter_paires(chiffres, d)`**

Cette fonction simplifie l'utilisation de `compter_tuples` lorsqu'on souhaite compter uniquement les paires. Elle appelle le comptage avec une dimension égale à 2.

**`analyser_serial(serie, d=8, alpha=0.05, dimension=2)`**

La série est d'abord convertie en classes, puis les groupes sont comptés. Les effectifs observés sont comparés à ceux d'une distribution uniforme sur toutes les combinaisons possibles.

Le regroupement des classes étant désactivé dans ce test, chaque combinaison doit avoir un effectif attendu d'au moins 5. Par exemple, avec `d=8` et des paires, il faut au moins 640 valeurs pour atteindre ce minimum.

**`analyser_serial_3d(serie, alpha=0.05)`**

Cette fonction applique le test aux triplets en utilisant 12 classes par dimension. Elle nécessite au moins 25 920 valeurs pour obtenir un effectif attendu de 5 dans chaque combinaison.

Ce test permet notamment d'étudier des défauts qui apparaissent lorsque les nombres sont considérés en trois dimensions. C'est le cas du générateur RANDU, dont les triplets présentent une structure géométrique particulière : les points se trouvent sur 15 plans parallèles espacés d'environ 0,092.

Avec 12 classes par dimension, la largeur des cases est d'environ 0,083. Cette résolution permet de faire apparaître les espaces entre les plans. Dans les essais prévus par le projet, ce test rejette RANDU, contrairement aux huit autres tests, qui ne détectent pas ce défaut de manière fiable.

### 6. Module `random_tester.tests_stat.poker`

Le test du poker consiste à découper la série en mains de plusieurs valeurs, puis à compter le nombre de valeurs distinctes dans chaque main.

Par exemple, une main de cinq valeurs converties en classes peut contenir une, deux, trois, quatre ou cinq classes différentes. La fréquence de ces catégories est ensuite comparée à la distribution théorique.

**`classer_mains(chiffres, taille_main=5)`**

Parcourt la série par groupes non chevauchants de `taille_main` valeurs et classe chaque main selon le nombre de classes distinctes qu'elle contient.

Les valeurs qui ne forment pas une main complète à la fin de la série sont ignorées.

**`probabilites_poker(d, taille_main=5)`**

Calcule les probabilités théoriques des différentes catégories de mains.

Le calcul utilise les arrangements possibles des `d` classes ainsi que les nombres de Stirling de seconde espèce pour déterminer le nombre de répartitions correspondant à chaque nombre de valeurs distinctes.

**`analyser_poker(serie, d=10, taille_main=5, alpha=0.05)`**

Convertit la série en classes, classe les mains et calcule les effectifs attendus à partir des probabilités théoriques. Les résultats sont ensuite évalués avec le chi carré.

Les classes ayant de faibles effectifs attendus sont regroupées. Les mains incomplètes en fin de série ne sont pas prises en compte.

Le nombre de mains nécessaires dépend des probabilités théoriques et du regroupement effectué. Une série peut donc être refusée même si elle contient plusieurs mains complètes.

Les paramètres `d` et `taille_main` doivent être des entiers positifs, et `d` doit être supérieur ou égal à 2. Il faut suffisamment de mains pour obtenir des effectifs attendus acceptables.

### 7. Module `random_tester.tests_stat.ecarts`

Le test des écarts examine le nombre de valeurs situées en dehors d'un intervalle avant que la série y retourne.

L'idée est de mesurer les distances entre les passages dans cet intervalle, puis de comparer les résultats à ceux attendus si les valeurs sont indépendantes et uniformes.

**`calculer_ecarts(serie, borne_basse=0.0, borne_haute=0.5)`**

La fonction vérifie la série et les bornes de l'intervalle `[borne_basse, borne_haute[`. Elle compte ensuite les valeurs situées en dehors de cet intervalle entre deux passages à l'intérieur.

Les valeurs avant le premier passage et l'écart qui reste incomplet à la fin de la série sont ignorés.

**`analyser_ecarts(serie, borne_basse=0.0, borne_haute=0.5, t=20, alpha=0.05)`**

Calcule les écarts, puis compare leur distribution à une loi géométrique dont la probabilité de retour dans l'intervalle.


Les écarts de longueur supérieure ou égale à `t` sont regroupés dans une même catégorie avant l'évaluation par le chi carré.

Le paramètre `t` doit être un entier positif. Le test n'accepte pas un intervalle couvrant tout `[0, 1[`, puisque la probabilité de retour serait alors égale à 1.

### 8. Module `random_tester.tests_stat.courses`

Le test des courses étudie les suites de valeurs strictement croissantes ou décroissantes. Il permet de vérifier si les longueurs observées correspondent à celles attendues pour une série uniforme et indépendante.

Le calcul suit la méthode décrite dans la section 6.6 des notes de cours fournies. Le premier élément de chaque nouvelle course est ignoré dans le comptage.

**`probabilite_course(longueur)`**

Calcule la probabilité théorique associée à une longueur exacte de course.

**`compter_courses(serie, direction="croissante")`**

Compte les courses dans la direction choisie, soit croissante, soit décroissante.

Les comparaisons sont strictes : lorsqu'une égalité apparaît, la course en cours se termine. Le premier élément de chaque nouvelle course n'est pas compté, conformément à la méthode des notes de cours.

**`analyser_courses(serie, alpha=0.05)`**

Analyse séparément les courses croissantes et décroissantes. Pour chaque direction, les longueurs observées sont comparées aux probabilités théoriques à l'aide du chi carré. Les catégories ayant de faibles effectifs attendus sont regroupées.

Le résultat contient les informations des deux analyses, notamment les statistiques, les degrés de liberté, les p-values, les effectifs observés et les effectifs attendus.

Cette correction tient compte du fait que deux tests sont effectués. Sans elle, le risque de rejeter à tort une série serait plus élevé que le seuil de 5 % lorsqu'on retient un échec dans l'une ou l'autre direction.

La clé `aleatoire` est déterminée à partir de la p-value globale. La clé `statistique` correspond au chi carré de la direction retenue, indiquée dans `direction_retenue`.

Cette méthode de combinaison a été choisie pour le programme, car les notes de cours ne précisent pas de règle pour réunir les deux résultats.

### 9. Module `random_tester.tests_stat.coupons`

Le test des coupons mesure le nombre de valeurs nécessaires pour observer toutes les classes possibles.

Par exemple, si cinq classes sont utilisées, un segment se termine dès que les cinq classes ont été observées. Un nouveau segment commence ensuite.

**`longueurs_segments(chiffres, d)`**

Parcourt les classes et renvoie la longueur de chaque segment complet. Un segment incomplet à la fin de la série est ignoré s'il manque encore une ou plusieurs classes.

**`probabilite_segment(d, r)`**

Calcule la probabilité théorique qu'un segment complet ait exactement `r` valeurs.

Le calcul utilise le nombre de Stirling de seconde espèce pour compter les répartitions possibles.

**`analyser_coupons(serie, d=5, t=None, alpha=0.05)`**

Convertit la série en classes, calcule les longueurs des segments complets et compare les effectifs observés aux effectifs attendus à l'aide du chi carré.

Le paramètre `t` permet de regrouper les segments dont la longueur est supérieure ou égale à une valeur donnée. Lorsqu'il est utilisé, `t` doit être supérieur à `d`.

Si aucun segment complet n'est observé, la fonction estime une borne supérieure de probabilité pour déterminer si cette situation reste plausible. Si l'absence de segment complet peut s'expliquer par une série trop courte, une exception `ValueError` est levée.

Si cette absence conduit au rejet de l'hypothèse testée, la fonction renvoie un résultat indiquant le rejet, avec `statistique`, `chi2` et `ddl` à `None`. Dans ce cas, la clé `pvalue` contient une borne conservatrice et non une p-value exacte.

## Exécuter les tests automatisés

Les tests automatisés servent à vérifier que les fonctions donnent les résultats attendus et réagissent correctement aux différentes entrées.

Pour les exécuter, il faut se placer à la racine du projet et lancer :

```powershell
python -m pytest -q
```

La suite de tests vérifie notamment :

- les résultats de certains calculs réalisés à la main ;
- la concordance de certains résultats avec ceux de SciPy ;
- la détection de biais introduits volontairement dans des séries ;
- le comportement des fonctions sur des séries pseudo-aléatoires ;
- les erreurs provoquées par des paramètres ou des données invalides.

Ces tests permettent de vérifier plusieurs aspects de l'implémentation. Ils ne suffisent cependant pas à garantir que toutes les fonctions sont correctes dans toutes les situations ni qu'un générateur est réellement aléatoire.

## Limites du projet

Les tests statistiques permettent de repérer certains défauts dans une série de nombres, mais ils ne prouvent pas qu'un générateur est parfaitement aléatoire ou qu'il convient à un usage cryptographique.

Les tests KS et plusieurs tests de Knuth supposent que les observations sont indépendantes et suivent une loi uniforme. Si les données proviennent d'une autre distribution, les résultats ne s'interprètent pas de la même façon.

Pour les tests utilisant le chi carré, les effectifs attendus doivent être suffisamment élevés. Le seuil de 5 utilisé dans le programme est une règle pratique pour l'approximation, mais il ne garantit pas une précision parfaite dans tous les cas.

Le test KS utilise la loi continue exacte fournie par SciPy. Si les données contiennent beaucoup de valeurs identiques, l'hypothèse de continuité n'est plus respectée exactement.

Le test des courses suit la méthode des notes de cours. Les égalités terminent une course, mais leur traitement statistique n'est pas étudié séparément. Les résultats doivent donc être interprétés avec prudence lorsque la série contient beaucoup de valeurs répétées.

Une p-value supérieure ou égale au seuil signifie que le test ne rejette pas l'hypothèse étudiée. Elle ne prouve pas que cette hypothèse est vraie. À l'inverse, une p-value faible indique un écart statistique, sans expliquer à elle seule son origine.

L'utilisation de plusieurs tests augmente aussi le risque de faux rejet. Dans les essais réalisés sur 1 000 séries de 10 000 valeurs, environ 34,6 % des séries pseudo-aléatoires ont été rejetées par au moins un des huit tests du plan. Ce résultat dépend des conditions de l'expérience et ne constitue pas une valeur universelle.

Une règle de décision globale, comme une correction de Bonferroni appliquée à l'ensemble des tests, pourrait être étudiée pour mieux contrôler ce risque.

Enfin, les tests des écarts et des coupons ignorent respectivement les écarts et les segments incomplets à la fin de la série. Une série qui se termine sur une valeur répétée pourrait donc échapper à ces deux tests, même si les autres tests permettent de repérer le problème.

Pour le moment, le projet fournit les fonctions d'analyse statistique, mais il ne comprend pas encore de générateur de nombres, de module permettant d'introduire automatiquement des biais, de rapport de campagne ni d'interface pour lancer tous les tests en une seule opération.

Ces éléments pourraient être ajoutés par la suite afin de faciliter les essais et de comparer les résultats obtenus avec différents générateurs.
