# Exercice 3 : comparaison des modèles d'embedding

Code : `src/embeddings.py`. Tableaux : `results/embeddings_stats.csv`, `results/similarite_ABC.csv`.
Figure : `results/figures/similarite_ABC.png`.
Matériel : GPU NVIDIA RTX 3050 Ti Laptop (4 Go), demi-précision (fp16) pour les 3 modèles, batch de 32.

## 1. Configuration de chaque modèle

| Modèle | Identifiant | Dimension | Longueur max (tokens) | Préfixe passage | Préfixe requête |
|---|---|---:|---:|---|---|
| MiniLM | `sentence-transformers/all-MiniLM-L6-v2` | 384 | 256 | aucun | aucun |
| Multilingual-E5 | `intfloat/multilingual-e5-base` | 768 | 512 | `passage: ` | `query: ` |
| BGE-M3 | `BAAI/bge-m3` | 1024 | 8192 | aucun | aucun |

**Compatibilité entre documents et requêtes (5.2.5)** : la même fonction `encode()` sert à l'indexation et à la recherche. Seul le paramètre `kind` (`passage` ou `query`) change, et il choisit automatiquement le bon préfixe. Tous les vecteurs sont normalisés (norme L2 = 1), si bien que le produit scalaire de FAISS `IndexFlatIP` correspond exactement à la similarité cosinus. Le script vérifie, pour chaque modèle et chaque configuration, que les requêtes et les passages ont la même dimension et que les vecteurs sont bien normalisés.

## 2. Encodage des chunks (5.2)

Les 15 configurations de chunking représentent 7 392 chunks par modèle.

| Modèle | Dimension | Temps total | ms / chunk | Taille totale des vecteurs |
|---|---:|---:|---:|---:|
| MiniLM | 384 | 5,4 s | 0,79 | 11,4 Mo |
| Multilingual-E5 | 768 | 17,3 s | 2,87 | 22,7 Mo |
| BGE-M3 | 1024 | 51,5 s | 8,67 | 30,3 Mo |

Configurations retenues :

| Config | MiniLM | Multilingual-E5 | BGE-M3 |
|---|---|---|---|
| C3 (632 chunks) | 0,44 s / 0,97 Mo | 1,30 s / 1,94 Mo | 3,75 s / 2,59 Mo |
| W3 (481 chunks) | 0,40 s / 0,74 Mo | 1,27 s / 1,48 Mo | 3,72 s / 1,97 Mo |
| S3 (358 chunks) | 0,33 s / 0,55 Mo | 1,30 s / 1,10 Mo | 3,94 s / 1,47 Mo |
| P2 (396 chunks) | 0,32 s / 0,61 Mo | 1,03 s / 1,22 Mo | 3,13 s / 1,62 Mo |

**Taille des représentations** : taille = nombre de chunks × dimension × 4 octets (float32). Un vecteur pèse 1,5 Ko avec MiniLM, 3 Ko avec E5 et 4 Ko avec BGE-M3. À nombre de chunks égal, BGE-M3 occupe donc 2,7 fois plus de place que MiniLM.

**Temps** : BGE-M3 est environ 11 fois plus lent que MiniLM par chunk, et E5 environ 3,6 fois plus lent. Cela s'explique par la taille des modèles : 22 M paramètres pour MiniLM (6 couches), 278 M pour E5 (12 couches) et 568 M pour BGE-M3 (24 couches). BGE-M3 lit aussi les chunks en entier (jusqu'à 8 192 tokens), alors que MiniLM s'arrête à 256 tokens, ce qui fait moins de calcul pour MiniLM sur les chunks longs.

Remarques :
- Le chargement initial (téléchargement compris) n'est pas compté : seul l'encodage est mesuré.
- Sur GPU, les durées sont courtes et en partie fixes (transferts, regroupement par batch). Le classement entre modèles est fiable, mais une différence de quelques dixièmes de seconde entre configurations ne l'est pas.

## 3. Expérience de similarité sémantique (5.3)

- A : « Le machine learning permet aux machines d'apprendre à partir des données. »
- B : « L'apprentissage automatique utilise des données pour apprendre des modèles. »
- C : « La température du four doit être réglée à 180 degrés. »

| Modèle | cos(A,B) | cos(A,C) | cos(B,C) | Écart A-B vs C |
|---|---:|---:|---:|---:|
| MiniLM | 0,579 | 0,266 | 0,214 | 0,313 |
| Multilingual-E5 (`query:`) | **0,947** | 0,803 | 0,803 | 0,145 |
| Multilingual-E5 (sans préfixe) | 0,932 | 0,784 | 0,779 | 0,148 |
| BGE-M3 | 0,816 | 0,422 | 0,361 | **0,394** |

Écart = cos(A,B) − max(cos(A,C), cos(B,C)) : plus il est grand, plus le modèle sépare nettement ce qui est lié de ce qui ne l'est pas.

Pour E5, la tâche est symétrique (phrase contre phrase). On utilise donc `query: ` des deux côtés, comme le recommande la documentation du modèle.

**Interprétation**
1. **Les trois modèles classent correctement** : cos(A,B) est toujours le plus grand. A et B sont des paraphrases, et C n'a aucun rapport.
2. **MiniLM** : A-B ne vaut que 0,58. Ce modèle est entraîné surtout sur de l'anglais : il rapproche mal « machine learning » et « apprentissage automatique », et s'appuie surtout sur le mot commun « données ». C'est un handicap prévisible sur notre corpus français.
3. **Multilingual-E5** : il donne le score A-B le plus élevé (0,95), mais aussi 0,80 entre A et C, qui n'ont aucun rapport. Ses scores occupent une plage étroite, environ 0,7 à 1 : c'est un effet de son entraînement contrastif avec une faible température. **La valeur absolue d'un score E5 ne veut donc rien dire** : seul l'ordre des scores compte. On ne peut pas fixer de seuil commun aux 3 modèles, du type « pertinent si le score dépasse 0,6 ».
4. **BGE-M3** : il offre la meilleure séparation (écart 0,39), avec un A-B élevé (0,82) et un A-C faible (0,42). C'est le modèle le plus discriminant sur ce test, ce qui est cohérent avec son entraînement multilingue et sa taille.
5. **Effet du préfixe E5** : sur ce test symétrique, l'enlever change peu les scores (environ 0,02). Son rôle est surtout important pour la **recherche asymétrique** : une question courte d'un côté, un passage long de l'autre. Il est appliqué de façon cohérente à l'indexation (`passage:`) et à la recherche (`query:`).

⚠️ Trois phrases ne suffisent pas à conclure. Ce test illustre le comportement des scores, mais la vraie comparaison est celle du Retrieval sur nos 20 questions (Exercices 5 à 7).
