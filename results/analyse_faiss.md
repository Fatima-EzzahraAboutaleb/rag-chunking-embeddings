# Exercice 4 : indexation vectorielle avec FAISS

Code : `src/indexing.py`. Tableau : `results/index_stats.csv`. Exemples complets : `results/recherche_exemples.txt`.

## 1. Création des index (6.1)

- Type d'index : `faiss.IndexFlatIP`, une recherche **exacte** (comparaison avec tous les vecteurs) par produit scalaire. Les vecteurs étant normalisés à l'Exercice 3, ce produit scalaire est une **similarité cosinus**.
- Un index par configuration chunking–embedding : 12 index (E01 à E12), construits à partir des embeddings en cache.
- **Correspondance vecteur → chunk** : le i-ème vecteur ajouté à l'index correspond au i-ème chunk de la liste de la configuration (`cache/chunks/<config>.jsonl`, avec texte, source, sections et positions). FAISS ne renvoie que des positions et des scores : on retrouve le texte et les métadonnées grâce à cette liste (classe `VectorStore`).
- Les index sont aussi sauvegardés sur disque (`cache/index/<modèle>_<config>.faiss`).

| Exp. | Chunking | Embedding | Dim | Nb chunks | Nb vecteurs indexés | Construction | Taille |
|---|---|---|---:|---:|---:|---:|---:|
| E01 | Character (C3) | MiniLM | 384 | 632 | 632 | 1,83 ms | 0,97 Mo |
| E02 | Character (C3) | Multilingual-E5 | 768 | 632 | 632 | 0,56 ms | 1,94 Mo |
| E03 | Character (C3) | BGE-M3 | 1024 | 632 | 632 | 0,89 ms | 2,59 Mo |
| E04 | Word (W3) | MiniLM | 384 | 481 | 481 | 0,21 ms | 0,74 Mo |
| E05 | Word (W3) | Multilingual-E5 | 768 | 481 | 481 | 0,43 ms | 1,48 Mo |
| E06 | Word (W3) | BGE-M3 | 1024 | 481 | 481 | 0,57 ms | 1,97 Mo |
| E07 | Sentence (S3) | MiniLM | 384 | 358 | 358 | 0,12 ms | 0,55 Mo |
| E08 | Sentence (S3) | Multilingual-E5 | 768 | 358 | 358 | 0,43 ms | 1,10 Mo |
| E09 | Sentence (S3) | BGE-M3 | 1024 | 358 | 358 | 0,46 ms | 1,47 Mo |
| E10 | Paragraph (P2) | MiniLM | 384 | 396 | 396 | 0,18 ms | 0,61 Mo |
| E11 | Paragraph (P2) | Multilingual-E5 | 768 | 396 | 396 | 0,58 ms | 1,22 Mo |
| E12 | Paragraph (P2) | BGE-M3 | 1024 | 396 | 396 | 0,73 ms | 1,62 Mo |

**Vérification (6.1.4)** : pour les 12 index, le nombre de vecteurs indexés (`index.ntotal`) est égal au nombre de chunks. Le script le vérifie automatiquement.

La construction d'un `IndexFlatIP` est quasi instantanée (moins de 2 ms) : il se contente de stocker les vecteurs, sans structure d'accélération. Le coût réel se trouve dans **l'encodage** des chunks (Exercice 3).

## 2. Recherche Top-K (6.2), avec K = 5

Pour chaque question, on l'encode avec le **même modèle** que l'index (avec le préfixe `query:` pour E5), on lance `index.search(q, 5)`, puis on affiche le rang, le score, la source, la section et le texte de chaque résultat.

Temps moyens mesurés par question, sur GPU, une fois le modèle chargé :

| | MiniLM | Multilingual-E5 | BGE-M3 |
|---|---:|---:|---:|
| Encodage de la question | ≈ 10 ms | ≈ 20 ms | ≈ 30 à 45 ms |
| Recherche FAISS | < 1 ms | < 1 ms | < 1 ms |

→ **Le temps de réponse est dominé par l'encodage de la question, pas par FAISS.** Avec quelques centaines de vecteurs, la recherche exacte est instantanée.

### Exemples (questions de démonstration)

**Q1 : « Qu'est-ce que le dossier médical partagé ? »** Les 12 configurations placent un chunk de `03_dossier_medical_partage.txt` en 1re position. E5 et BGE-M3 trouvent la section *Introduction*, qui contient la définition. MiniLM trouve la section *Controverses* (C3, W3) ou *Historique* (P2) : c'est le bon document, mais un passage moins adapté à une question de définition.

**Q2 : « Quelle entreprise devait héberger les données du Health Data Hub ? »**
- MiniLM (C3, W3, S3) place en 1re position un chunk de l'article *IA dans la santé*, hors sujet.
- E5 et BGE-M3 remontent les sections *Histoire* et *Protection des données* du Health Data Hub.
- Avec S3, le 1er résultat de BGE-M3 (score 0,689) vient d'un **autre document** (`06_donnees_de_sante.txt`) : « En 2020, les données de santé françaises sont hébergées par Microsoft… ». La réponse peut donc se trouver dans plusieurs documents, ce qu'il faudra prévoir dans les références de l'évaluation.

**Q3 : « Quel est le premier robot chirurgical et en quelle année a-t-il été développé ? »** Les 12 configurations trouvent la section *Robots Médicaux* de `13_robot_medical.txt`, qui contient la réponse (Arthrobot, 1983), sauf MiniLM + P2 qui classe d'abord la section *Limitations*.

**Échelle des scores** : sur ces 3 questions, le score du 1er résultat va de 0,88 à 0,91 pour E5, de 0,65 à 0,73 pour BGE-M3 et de 0,60 à 0,81 pour MiniLM, pour des résultats de qualité comparable. Comme à l'Exercice 3, **les scores ne sont pas comparables d'un modèle à l'autre**.

## 3. Problème détecté grâce à l'inspection des résultats

La première exécution a placé en 1re position, pour MiniLM + P2 et la question sur le DMP, une section *« Notes & références »* du Health Data Hub. Elle ne contenait qu'une ligne : « Cet article est issu de l'article "Dossier médical partagé" ». Le filtre du téléchargement ne retirait que « Notes et références », pas la variante avec « & ».

La section a été retirée du corpus et le filtre corrigé (`download_corpus.py`). Le pipeline a ensuite été entièrement relancé : chunking, embeddings et index. Les embeddings sont désormais associés à une empreinte (SHA-1) du texte des chunks, ce qui force leur recalcul quand le corpus change.

Cet incident illustre directement la question 3.3.3 : **inspecter les textes extraits avant d'indexer**. Ici, du bruit d'une seule phrase suffisait à prendre la 1re place.

## 4. Questions (6.3)

**1. Quel est le rôle de FAISS dans le pipeline ?**
FAISS (*Facebook AI Similarity Search*) est une bibliothèque de **stockage et de recherche de plus proches voisins** dans un espace vectoriel. Il conserve les vecteurs des chunks et, pour le vecteur d'une question, renvoie rapidement les K vecteurs les plus similaires (les positions et les scores). Il fait le lien entre l'embedding et le retrieval. Ici, `IndexFlatIP` fait une recherche exacte. Sur de gros corpus (millions de vecteurs), FAISS propose des index approximatifs (`IVF`, `HNSW`, `PQ`) beaucoup plus rapides et compacts, au prix d'une petite perte de précision.

**2. Pourquoi FAISS ne produit-il pas lui-même les embeddings ?**
FAISS est un moteur de recherche vectorielle **indépendant du modèle** : il ne manipule que des tableaux de nombres et ne « comprend » pas le texte. Produire les embeddings est le rôle d'un modèle de langage (MiniLM, E5, BGE-M3). Séparer les deux permet de changer de modèle sans changer de moteur de recherche, et inversement. C'est exactement ce que fait ce TP avec 3 modèles et le même type d'index. La seule contrainte est d'utiliser **le même modèle** pour les chunks et pour les questions : des vecteurs de modèles différents ne vivent pas dans le même espace et ne sont pas comparables.

**3. Que représente le score ? Est-ce une probabilité ?**
Le score est le **produit scalaire** entre le vecteur de la question et celui du chunk. Les vecteurs étant normalisés, c'est le **cosinus de l'angle** entre eux, compris entre −1 et 1. Ce **n'est pas une probabilité** :
- les scores des K résultats ne somment pas à 1 ;
- leur échelle dépend du modèle (E5 donne environ 0,9 à des passages que BGE-M3 note environ 0,65) ;
- un score élevé ne garantit pas que le passage contient la réponse (MiniLM donne 0,77 à un chunk hors sujet en Q2).

C'est une mesure **relative**, qui sert à classer les chunks pour une question et un modèle donnés.

**4. Pourquoi conserver les chunks et leurs métadonnées en plus de l'index ?**
L'index FAISS ne contient **que des vecteurs** : on ne peut pas retrouver le texte à partir d'un vecteur. Il faut donc garder, aligné sur les positions de l'index :
- le **texte** du chunk, à fournir au LLM comme contexte (Exercice 8) ;
- la **source** (fichier, section), pour citer les sources dans la réponse et permettre à l'utilisateur de vérifier ;
- la **position dans le document** (`start`, `end`), pour **évaluer** le retrieval par rapport aux zones de référence (Exercice 6), sans dépendre des indices de chunks.

Ces métadonnées servent aussi à filtrer (par document ou par date) et à éliminer les doublons.
