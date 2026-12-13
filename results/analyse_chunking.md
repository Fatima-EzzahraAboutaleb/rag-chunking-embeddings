# Exercice 2 : comparaison des techniques de chunking

Corpus : 17 documents, 250 591 caractères, 717 paragraphes, 1 427 phrases.
Code : `src/chunking.py`. Tableau complet : `results/chunking_stats.csv`. Figure : `results/figures/chunking_stats.png`.

## 1. Choix d'implémentation (communs aux 4 techniques)

- Chaque document est reconstitué en un texte unique et **toutes les techniques s'appliquent au même texte**.
- Chaque chunk conserve ses métadonnées (`doc_id`, `source`, sections couvertes) et sa **position `[start, end)`** dans le document. Ces positions serviront à l'évaluation (Exercice 6), sans dépendre des indices de chunks.
- Caractères, mots et phrases : **fenêtre glissante**, avec un pas égal à `taille − overlap`.
- Phrases : tokenizer Punkt (NLTK, français), complété d'abréviations (`Dr.`, `p. ex.`, `art.`, `cf.`, `et al.`…). Les phrases sont détectées **à l'intérieur de chaque paragraphe**, pour qu'un élément de liste sans point final ne fusionne pas avec le suivant.
- Paragraphes : regroupement glouton de paragraphes consécutifs **d'une même section** jusqu'à `max_chars` (P1 = 500, P2 = 1000, P3 = 1500). **Règle de subdivision** : un paragraphe plus long que `max_chars` est redécoupé en phrases, regroupées jusqu'à `max_chars`. Si une phrase seule dépasse encore la limite, elle est coupée par groupes de mots.

## 2. Résultats

| Config | Paramètres | Nb chunks | Car. moy (min–max) | Mots moy (min–max) | % mot coupé | % fin de phrase | % multi-sections |
|---|---|---:|---|---|---:|---:|---:|
| C1 | 200 car., overlap 0 | 1262 | 198 (21–200) | 31 (3–42) | 87,2 | 2,8 | 14,7 |
| C2 | 500 car., overlap 0 | 510 | 491 (19–500) | 76 (3–94) | 84,7 | 4,1 | 32,9 |
| C3 | 500 car., overlap 100 | 632 | 494 (103–500) | 76 (14–94) | 83,4 | 4,0 | 33,5 |
| C4 | 1000 car., overlap 200 | 319 | 975 (221–1000) | 149 (35–175) | 85,6 | 5,6 | 57,7 |
| W1 | 50 mots, overlap 0 | 773 | 323 (11–411) | 49 (1–50) | 0 | 6,1 | 23,7 |
| W2 | 100 mots, overlap 0 | 389 | 643 (11–789) | 98 (1–100) | 0 | 8,5 | 41,4 |
| W3 | 100 mots, overlap 20 | 481 | 647 (149–779) | 99 (23–100) | 0 | 7,7 | 42,4 |
| W4 | 200 mots, overlap 40 | 240 | 1286 (301–1515) | 196 (50–200) | 0 | 12,5 | 66,2 |
| S1 | 3 phrases, overlap 0 | 483 | 517 (36–1637) | 79 (3–233) | 0 | 97,9 | 24,2 |
| S2 | 5 phrases, overlap 0 | 292 | 857 (69–2311) | 131 (5–337) | 0 | 97,6 | 46,2 |
| S3 | 5 phrases, overlap 1 | 358 | 867 (69–2276) | 132 (5–355) | 0 | 98,6 | 46,4 |
| S4 | 8 phrases, overlap 2 | 238 | 1380 (260–3258) | 210 (43–486) | 0 | 97,1 | 66,8 |
| P1 | ≤ 500 car. | 721 | 346 (13–500) | 53 (2–91) | 0 | 95,3 | 0 |
| P2 | ≤ 1000 car. | 396 | 631 (71–997) | 96 (9–169) | 0 | 98,5 | 0 |
| P3 | ≤ 1500 car. | 298 | 839 (84–1499) | 128 (9–247) | 0 | 98,7 | 0 |

Indicateurs de cohérence :
- **% mot coupé** : part des chunks qui commencent ou finissent au milieu d'un mot.
- **% fin de phrase** : part des chunks qui se terminent par une ponctuation forte.
- **% multi-sections** : part des chunks à cheval sur plusieurs sections, donc sur plusieurs thèmes.

## 3. Observations

- **Nombre de chunks** : il diminue quand la taille augmente, et l'overlap l'augmente (C2 → C3 : +24 % ; W2 → W3 : +24 % ; S2 → S3 : +23 %). L'overlap a aussi un coût d'indexation : le texte total indexé passe d'environ 250 k à 312 k caractères pour C3.
- **Régularité de la taille** : par caractères, la taille est quasi constante, tandis que par phrases elle varie fortement (S2 : de 69 à 2 311 caractères). Une phrase du corpus peut dépasser 500 caractères (26 cas). À l'inverse, 5 éléments de liste ne font que 69 caractères (chunk S3-D13-0010 : « Électrophysiologie ⏎ Gynécologie ⏎ … »).
- **Derniers chunks** : la fin d'un document produit des chunks résiduels très courts (W1 et W2 : 1 mot ; C2 : 19 caractères), peu informatifs mais indexés comme les autres.
- **Frontières sémantiques** : seule la technique par paragraphes ne mélange jamais deux sections (0 %). Pour les autres, plus la fenêtre est grande, plus elle chevauche plusieurs sections (jusqu'à 66 à 67 % pour W4 et S4).

## 4. Avantages et limites par technique

| Technique | Avantages | Limites |
|---|---|---|
| **Caractères** | Simple, rapide, taille parfaitement contrôlée (utile face à la limite de tokens du modèle) | Coupe des mots dans environ 85 % des chunks (ex. « rité et la disponibilité… »), ignore phrases et sections |
| **Mots** | Ne coupe jamais un mot ; taille en mots proche de la notion de token | Coupe toujours des phrases (seulement 6 à 12 % des chunks finissent par une fin de phrase) ; mélange les sections |
| **Phrases** | Unités de sens complètes (plus de 97 % finissent par une fin de phrase) | Taille très variable ; dépend de la qualité du tokenizer (abréviations, listes, sigles) ; une phrase isolée peut manquer de contexte (« Il… », « Cette méthode… ») |
| **Paragraphes** | Respecte la structure de l'auteur (0 % multi-sections), chunks thématiquement homogènes | Nécessite une règle pour les paragraphes longs (25 > 1000 car.) ; petits chunks isolés pour les sections courtes (min 13 car. en P1) ; dépend de la qualité de l'extraction (PDF) |

## 5. Questions d'analyse (§4.6)

**1. Chunks trop petits ou trop grands ?**
- **Trop petits** (C1, W1, P1) : le chunk manque de contexte. Par exemple, « Les cartes vitale 1 ter et 2 contiennent des volets E128, E112 et E111. » ne dit pas de quoi parlent ces volets. Le nombre de vecteurs augmente (1 262 pour C1), et une réponse répartie sur plusieurs chunks est mal retrouvée avec K = 5.
- **Trop grands** (C4, W4, S4) : le chunk mélange plusieurs thèmes (67 % multi-sections pour S4), son embedding est une « moyenne » moins discriminante, et le LLM reçoit plus de bruit. De plus, **les modèles tronquent les entrées trop longues** : MiniLM est limité à 256 tokens, E5 à 512 tokens et BGE-M3 à 8 192 tokens. Sur notre corpus, on mesure environ **3,3 caractères par token** avec le tokenizer de MiniLM, donc 256 tokens correspondent à environ 850 caractères. La part de chunks tronqués par MiniLM est la suivante :

| Config | Tokens moy (max) | % tronqués par MiniLM |
|---|---|---:|
| C1 / C2 / C3 | 62 / 150 / 151 (max 179) | 0 |
| C4 | 295 (341) | 95,0 |
| W1 / W2 / W3 | 99 / 195 / 196 (max 242) | 0 |
| W4 | 387 (462) | 97,5 |
| S1 | 157 (468) | 8,7 |
| S2 / S3 | 259 / 262 (max 680) | 40,4 / 43,0 |
| S4 | 415 (922) | 89,9 |
| P1 | 106 (172) | 0 |
| P2 | 191 (320) | 24,5 |
| P3 | 253 (468) | 47,0 |

Pour les configurations C4, W4 et S4, la fin de presque tous les chunks est **invisible pour MiniLM** : l'information est indexée en texte mais absente du vecteur. C'est un biais à garder en tête lors de la comparaison des embeddings, car BGE-M3 n'a pas ce problème.

**2. Intérêt du chevauchement ?**
Il évite qu'une information coupée à la frontière entre deux chunks soit perdue : la fin d'un chunk est répétée au début du suivant. Sur le corpus, il supprime aussi les chunks résiduels minuscules (C2 min 19 car., contre 103 pour C3 ; W2 min 1 mot, contre 23 pour W3).

**3. Le chevauchement améliore-t-il systématiquement les résultats ?**
Non. Il augmente le nombre de chunks (+23 à 24 %), donc le temps d'encodage, la taille de l'index et la redondance : plusieurs chunks quasi identiques peuvent occuper le Top-5 et en réduire la diversité. Son gain est surtout utile pour les techniques qui coupent arbitrairement (caractères, mots). Il est moins utile avec les paragraphes. *Ce point est à confirmer avec les métriques de l'Exercice 7, en comparant C2/C3, W2/W3 et S2/S3.*

**4. Le découpage par mots est-il plus cohérent que par caractères ?**
Oui au niveau lexical : 0 % de mots coupés, contre environ 85 %. Un mot coupé (« rité », « nté ») produit des tokens absurdes pour le modèle. En revanche, les deux techniques coupent les phrases : seuls 6 à 12 % des chunks par mots finissent par une fin de phrase. La cohérence sémantique reste donc limitée.

**5. Le découpage par phrases préserve-t-il toujours une information cohérente ?**
Non :
- Le tokenizer se trompe sur les abréviations (« Dr. », « p. ex. »). Il a fallu les ajouter manuellement.
- Les listes produisent des « phrases » sans verbe (« Gynécologie »).
- Les pronoms et références (« Il », « Cette technologie ») dépendent de la phrase précédente, qui peut se trouver dans un autre chunk.
- Grouper N phrases peut réunir deux sections différentes (46 % des chunks en S2/S3).
- La taille devient imprévisible (jusqu'à 3 258 caractères), ce qui entraîne une troncature par le modèle.

**6. Difficultés du découpage par paragraphes ?**
- **Paragraphes trop longs** : 25 dépassent 1 000 caractères (max 1 578). Il faut une règle de subdivision (ici : phrases, puis mots).
- **Paragraphes très courts** : titres et phrases isolées donnent des chunks pauvres (min 13 car.).
- **Listes** : chaque élément devient un paragraphe. Elles sont regroupées jusqu'à `max_chars`, mais peuvent être séparées de leur phrase d'introduction (« Il existe trois types : »).
- **Tableaux** : leur structure en lignes et colonnes est perdue lors de l'extraction en texte brut.
- **Dépendance à l'extraction** : avec des PDF, les paragraphes doivent être reconstruits par heuristique (voir `loader.py`), avec des erreurs possibles. Ici, le corpus TXT les fournit directement.

## 6. Configurations retenues pour la matrice E01–E12

Choix **provisoire** : une configuration intermédiaire par technique, avec overlap quand la technique le permet.

| Technique | Config | Car. moy | Nb chunks | % tronqués MiniLM |
|---|---|---:|---:|---:|
| Character-based | **C3** (500 / 100) | 494 | 632 | 0 |
| Word-based | **W3** (100 / 20) | 647 | 481 | 0 |
| Sentence-based | **S3** (5 / 1) | 867 | 358 | 43,0 |
| Paragraph-based | **P2** (≤ 1000) | 631 | 396 | 24,5 |

⚠️ S3 et P2 sont partiellement tronqués par MiniLM, ce qui les désavantage face à C3 et W3. Encoder un corpus de cette taille avec MiniLM ne prend que quelques secondes. La décision finale sera donc prise **à l'Exercice 7, en évaluant les 15 configurations avec MiniLM**, puis en retenant la meilleure configuration de chaque technique pour la matrice E01–E12. Ce choix fondé sur les données est plus défendable qu'un choix a priori.
