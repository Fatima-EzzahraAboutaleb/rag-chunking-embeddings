# Exercice 7 : analyse et interprétation des résultats

Code : `src/analysis.py` (à lancer après `src/evaluation.py`).
Tableaux générés automatiquement : `results/tableaux_resultats.md`, `results/tableau_9_1.csv`, `results/tableau_9_2.csv`.
Figures : `results/figures/fig1_recall_chunking.png` à `fig4_heatmap_recall.png`.

## 9.1 Comparaison des techniques de chunking (embedding fixé : MiniLM)

| Chunking | Config | Precision@5 | Recall@5 | MRR | Nb chunks |
|---|---|---:|---:|---:|---:|
| Character-based | C3 (500 car., overlap 100) | 0,18 | 0,600 | 0,543 | 632 |
| Word-based | W3 (100 mots, overlap 20) | 0,18 | 0,642 | 0,546 | 481 |
| Sentence-based | S3 (5 phrases, overlap 1) | **0,21** | **0,667** | **0,614** | 358 |
| Paragraph-based | P2 (≤ 1000 car.) | 0,17 | 0,633 | 0,487 | 396 |

Le même tableau avec les deux autres modèles montre que **le classement des techniques dépend du modèle** :

| Chunking | Recall@5 MiniLM | Recall@5 E5 | Recall@5 BGE-M3 | MRR MiniLM | MRR E5 | MRR BGE-M3 |
|---|---:|---:|---:|---:|---:|---:|
| Character-based (C3) | 0,600 | 0,817 | 0,858 | 0,543 | 0,842 | 0,817 |
| Word-based (W3) | 0,642 | 0,883 | 0,808 | 0,546 | 0,838 | 0,767 |
| Sentence-based (S3) | **0,667** | 0,858 | 0,817 | **0,614** | 0,842 | 0,746 |
| Paragraph-based (P2) | 0,633 | **0,975** | **0,892** | 0,487 | **0,910** | **0,885** |

## 9.2 Comparaison des modèles d'embedding (chunking fixé : Paragraph-based, P2)

La technique retenue est celle qui a le meilleur Recall@5 moyen sur les 3 modèles : paragraphes 0,833, phrases 0,781, mots 0,778, caractères 0,758.

| Embedding | Precision@5 | Recall@5 | MRR | Temps moyen par question | Encodage du corpus |
|---|---:|---:|---:|---:|---:|
| MiniLM | 0,17 | 0,633 | 0,487 | 11,0 ms | 0,32 s |
| Multilingual-E5 | **0,30** | **0,975** | **0,910** | 18,0 ms | 1,03 s |
| BGE-M3 | 0,27 | 0,892 | 0,885 | 31,4 ms | 3,13 s |

## 9.3 Visualisations

| Figure | Contenu |
|---|---|
| `fig1_recall_chunking.png` | Recall@5 des 4 techniques (configurations retenues), une barre par modèle |
| `fig2_recall_embedding.png` | Recall@5 des 3 modèles, chunking fixé (P2) |
| `fig3_qualite_temps.png` | Recall@5 en fonction (a) du temps moyen par question et (b) du temps d'encodage du corpus, pour E01–E12 (couleur = modèle, forme = technique) |
| `fig4_heatmap_recall.png` | Recall@5 des 15 configurations × 3 modèles |

Chaque modèle garde la même couleur dans toutes les figures. La palette a été vérifiée pour la lisibilité par les personnes daltoniennes, et les valeurs exactes figurent dans les tableaux.

## Interprétation

### 1. Le modèle d'embedding est le facteur dominant

- À technique égale, passer de MiniLM à un modèle multilingue fait gagner de **+0,15 à +0,34 de Recall@5** et de **+0,13 à +0,42 de MRR** (le gain est le plus fort avec les paragraphes).
- Comparaison question par question :
  - E11 contre E10 (P2, E5 contre MiniLM) : meilleur Recall sur 9 questions, moins bon sur **aucune**, meilleur MRR sur 14 questions ;
  - E12 contre E10 (P2, BGE-M3 contre MiniLM) : meilleur Recall sur 8 questions, moins bon sur aucune.
- L'effet est **constant** sur les 4 techniques et les 15 configurations (figure 4 : la colonne MiniLM est nettement plus claire).
- Explication : `all-MiniLM-L6-v2` est entraîné principalement sur de l'anglais. Sur un corpus et des questions en français, il rapproche mal les paraphrases (cos(A,B) = 0,58 à l'Exercice 3), et il tronque à 256 tokens les chunks longs.

### 2. Multilingual-E5 et BGE-M3 sont proches

- En moyenne sur les 15 configurations : Recall 0,856 contre 0,834, MRR 0,823 contre 0,802.
- E5 l'emporte sur P2 (0,975 contre 0,892), mais BGE-M3 l'emporte sur C3, W1, S1 et S4.
- E11 contre E12 : 3 questions mieux retrouvées par E5, aucune par BGE-M3, 17 à égalité. L'écart repose donc sur **3 questions** : c'est une tendance, pas une preuve.
- À qualité comparable, **E5 est environ 1,7 fois plus rapide** que BGE-M3 par question (18 contre 31 ms), **3 fois plus rapide** pour encoder le corpus, et ses vecteurs sont plus petits (768 dimensions contre 1024).

### 3. L'effet du chunking est réel mais secondaire, et dépend du modèle

- **Avec les modèles multilingues**, le découpage par **paragraphes** est le meilleur : il respecte les frontières de sections, et ses chunks sont thématiquement homogènes (0 % à cheval sur deux sections, voir l'Exercice 2). E11 contre les autres techniques avec E5 : 3 à 5 questions gagnées, aucune perdue.
- **Avec MiniLM**, les paragraphes ne sont pas avantagés (MRR 0,487, le plus faible) : 24 % des chunks P2 dépassent 256 tokens et sont tronqués. Avec MiniLM, c'est le découpage **par phrases** qui fait le mieux. **Le choix du chunking doit donc tenir compte de la longueur maximale du modèle.**
- Entre caractères, mots et phrases, les écarts sont faibles : à modèle fixé, deux de ces techniques ne diffèrent jamais sur plus de 3 questions (sur 20), souvent dans les deux sens (par exemple E03 contre E06 : 3 questions pour l'un, 2 pour l'autre). Ils ne sont pas significatifs avec ce jeu de questions.

### 4. Taille et chevauchement

- Dans chaque technique, la **plus grande taille** obtient souvent le meilleur Recall@5 : C4 = W4 = 0,942 avec E5, et S4 = 0,892 avec BGE-M3 (figure 4). Mais à K fixé, de plus gros chunks apportent **plus de texte** dans le Top-5 (5 × 1 000 contre 5 × 500 caractères). Le gain vient en partie de cette quantité de contexte, au prix de plus de bruit pour le LLM.
- L'overlap n'améliore pas **systématiquement** les résultats :
  - C2 → C3 : +0,10 avec BGE-M3, mais +0,01 avec E5 ;
  - W2 → W3 : +0,05 avec E5, mais −0,02 avec MiniLM ;
  - S2 → S3 : −0,02 avec E5.

  Ses effets restent dans la marge de quelques questions. Cela répond empiriquement à la question 4.6.3.

### 5. Ce qui reste difficile

- **Questions multi-documents** : c'est la catégorie la plus faible (Recall de 0,33 à 0,90). Avec K = 5, les résultats se concentrent sur le document le plus proche de la question. Seul E11 dépasse 0,85.
- **Bon document, mauvais passage** : pour Q08 (sécurité d'accès au DMP) et Q12 (lancement du quantified self), le 1er résultat vient du bon document, mais le passage qui contient la réponse n'est pas dans le Top-5. Seul E11 retrouve Q08.

### 6. Qualité et temps d'exécution (figure 3)

- Le temps de **recherche FAISS** est négligeable (moins de 1 ms). Le temps par question dépend uniquement du modèle : environ 11 ms pour MiniLM, 18 ms pour E5 et 31 ms pour BGE-M3, quelle que soit la technique.
- L'encodage du corpus prend 0,3 à 4 s sur GPU. Il est fait une seule fois (puis mis en cache) et dépend surtout du modèle.
- Le **meilleur compromis** est **E11 (paragraphes + E5)** : la meilleure qualité des 12 configurations, pour un temps intermédiaire. BGE-M3 coûte environ 1,7 fois plus de temps par requête sans gain de qualité sur ce corpus. MiniLM est le plus rapide, mais sa perte de qualité (−0,15 à −0,34 de Recall selon la technique) est bien trop importante pour un corpus français.

## Réponse à la problématique

> *Comment le choix de la technique de chunking et du modèle d'embedding influence-t-il la pertinence des passages récupérés ?*

1. **Le modèle d'embedding a l'effet le plus fort.** Sur ce corpus en français, un modèle multilingue (E5, BGE-M3) améliore le Recall@5 de 0,15 à 0,34 et le MRR de 0,13 à 0,42 par rapport à un modèle anglophone (MiniLM), pour toutes les techniques de chunking.
2. **Le chunking a un effet plus modeste, qui interagit avec le modèle.** Un découpage qui respecte la structure (paragraphes et sections) donne les meilleurs résultats, **à condition que le modèle accepte des entrées assez longues**. Avec un modèle limité à 256 tokens, des unités plus courtes (phrases) fonctionnent mieux.
3. **La taille des chunks et le chevauchement** ont des effets plus faibles et moins réguliers que le choix du modèle. Ils doivent être fixés en fonction de la longueur maximale du modèle et de la quantité de contexte acceptable pour le LLM.
4. **Configuration recommandée** pour ce corpus : **Paragraph-based (≤ 1000 caractères) + Multilingual-E5** (E11), avec Recall@5 = 0,975 et MRR = 0,91 pour 18 ms par question.

**Limite** : ces conclusions reposent sur 20 questions et un corpus de 17 documents. Seuls les écarts constants (l'effet du modèle) sont robustes ; les écarts de 1 à 3 questions entre techniques sont des tendances à confirmer sur un jeu de questions plus large.
