# Exercice 6 : évaluation de la qualité du Retrieval

Code : `src/evaluation.py`. Résultats : `results/eval_resultats.csv` (une ligne par configuration × modèle),
`results/eval_par_question.csv` (une ligne par configuration × modèle × question).
Protocole et règle de pertinence : `results/protocole.md`.

## 1. Implémentation (8.5)

```python
def evaluate_retrieval(retrieved_ids, relevant_ids, k=5):
    """retrieved_ids : identifiants des passages récupérés (dans l'ordre)
       relevant_ids  : {passage de référence -> identifiants des passages qui le contiennent}"""
    top = retrieved_ids[:k]
    all_relevant = set().union(*relevant_ids.values())
    hits = [cid in all_relevant for cid in top]
    precision = sum(hits) / k
    recall = sum(1 for ids in relevant_ids.values() if ids & set(top)) / len(relevant_ids)
    rr = 1 / (premier rang i tel que hits[i]) ou 0
    return precision, recall, rr

MRR = moyenne des rr sur les 20 questions
```

Les identifiants pertinents sont **recalculés pour chaque configuration** à partir des zones de référence `[start, end)` : un chunk est pertinent s'il couvre au moins 50 % d'une zone de référence. Les références ne dépendent donc d'aucun découpage, conformément au point de vigilance.

Vérifications :
- la fonction a été testée sur un cas calculé à la main (P = 0,4, R = 0,5, RR = 0,5) ;
- pour les 45 configurations, chaque référence est couverte à au moins 50 % par au moins un chunk. Le Recall maximal atteignable vaut donc 1,0 partout, et aucune configuration n'est désavantagée par construction.

**Révision des annotations** : après la première exécution, l'examen des résultats a montré que deux réponses attendues contenaient une information absente des références :
- Q07 : le « délai de trois mois » pour corriger les non-conformités, ajouté comme 2e référence ;
- Q19 : la carte Vitale « permet de justifier les droits du titulaire », ajouté comme variante.

La correction est faite pour rendre les références cohérentes avec les réponses attendues écrites avant l'évaluation, et elle s'applique à l'identique aux 45 configurations. Elle n'a modifié aucune moyenne : les phrases ajoutées sont adjacentes aux références existantes, et se trouvent donc dans les mêmes chunks.

## 2. Résultats : matrice principale E01–E12 (K = 5, 20 questions)

| Exp. | Chunking | Embedding | Precision@5 | Recall@5 | MRR | Hit@5* |
|---|---|---|---:|---:|---:|---:|
| E01 | Character (C3) | MiniLM | 0,18 | 0,600 | 0,543 | 0,70 |
| E02 | Character (C3) | Multilingual-E5 | 0,27 | 0,817 | 0,842 | 0,90 |
| E03 | Character (C3) | BGE-M3 | 0,30 | 0,858 | 0,817 | 0,90 |
| E04 | Word (W3) | MiniLM | 0,18 | 0,642 | 0,546 | 0,75 |
| E05 | Word (W3) | Multilingual-E5 | 0,29 | 0,883 | 0,838 | 0,95 |
| E06 | Word (W3) | BGE-M3 | 0,27 | 0,808 | 0,767 | 0,85 |
| E07 | Sentence (S3) | MiniLM | 0,21 | 0,667 | 0,614 | 0,75 |
| E08 | Sentence (S3) | Multilingual-E5 | 0,30 | 0,858 | 0,842 | 0,90 |
| E09 | Sentence (S3) | BGE-M3 | 0,28 | 0,817 | 0,746 | 0,90 |
| E10 | Paragraph (P2) | MiniLM | 0,17 | 0,633 | 0,487 | 0,75 |
| **E11** | **Paragraph (P2)** | **Multilingual-E5** | **0,30** | **0,975** | **0,910** | **1,00** |
| E12 | Paragraph (P2) | BGE-M3 | 0,27 | 0,892 | 0,885 | 0,95 |

*Hit@5 : proportion de questions pour lesquelles au moins un passage pertinent figure dans le Top-5.

## 3. Temps d'exécution (8.4)

| Exp. | Nb chunks | Génération des embeddings | Construction de l'index | Temps moyen par question |
|---|---:|---:|---:|---:|
| E01 | 632 | 0,44 s | 0,17 ms | 10,9 ms |
| E02 | 632 | 1,30 s | 0,54 ms | 18,2 ms |
| E03 | 632 | 3,75 s | 0,71 ms | 31,3 ms |
| E04 | 481 | 0,40 s | 0,24 ms | 10,6 ms |
| E05 | 481 | 1,27 s | 0,45 ms | 18,4 ms |
| E06 | 481 | 3,72 s | 0,63 ms | 31,5 ms |
| E07 | 358 | 0,33 s | 0,13 ms | 10,6 ms |
| E08 | 358 | 1,30 s | 0,38 ms | 17,9 ms |
| E09 | 358 | 3,94 s | 0,48 ms | 31,0 ms |
| E10 | 396 | 0,32 s | 0,14 ms | 11,0 ms |
| E11 | 396 | 1,03 s | 0,33 ms | 18,0 ms |
| E12 | 396 | 3,13 s | 0,48 ms | 31,4 ms |

Le temps par question est la médiane de 5 mesures, après 3 requêtes d'échauffement. Il comprend l'encodage de la question et la recherche FAISS. La recherche FAISS seule prend moins de 1 ms, la quasi-totalité du temps vient de l'encodage. Le temps dépend du **modèle** (environ 11, 18 et 31 ms), pas de la technique de chunking. Matériel : GPU RTX 3050 Ti, fp16.

## 4. Grille complète : 15 configurations × 3 modèles

| Config | R@5 MiniLM | R@5 E5 | R@5 BGE-M3 | MRR MiniLM | MRR E5 | MRR BGE-M3 |
|---|---:|---:|---:|---:|---:|---:|
| C1 (200, 0) | 0,600 | 0,808 | 0,758 | 0,482 | 0,693 | 0,692 |
| C2 (500, 0) | 0,525 | 0,808 | 0,758 | 0,562 | 0,727 | 0,713 |
| C3 (500, 100) | 0,600 | 0,817 | 0,858 | 0,543 | 0,842 | 0,817 |
| C4 (1000, 200) | 0,742 | 0,942 | 0,892 | 0,685 | 0,904 | 0,925 |
| W1 (50, 0) | 0,533 | 0,692 | 0,767 | 0,489 | 0,700 | 0,685 |
| W2 (100, 0) | 0,658 | 0,833 | 0,792 | 0,554 | 0,779 | 0,767 |
| W3 (100, 20) | 0,642 | 0,883 | 0,808 | 0,546 | 0,838 | 0,767 |
| W4 (200, 40) | 0,742 | 0,942 | 0,892 | 0,667 | 0,938 | 0,925 |
| S1 (3, 0) | 0,575 | 0,742 | 0,800 | 0,482 | 0,800 | 0,775 |
| S2 (5, 0) | 0,675 | 0,875 | 0,808 | 0,477 | 0,796 | 0,792 |
| S3 (5, 1) | 0,667 | 0,858 | 0,817 | 0,614 | 0,842 | 0,746 |
| S4 (8, 2) | 0,742 | 0,842 | 0,892 | 0,618 | 0,842 | 0,892 |
| P1 (500) | 0,583 | 0,908 | 0,892 | 0,466 | 0,860 | 0,860 |
| P2 (1000) | 0,633 | 0,975 | 0,892 | 0,487 | 0,910 | 0,885 |
| P3 (1500) | 0,608 | 0,908 | 0,892 | 0,567 | 0,877 | 0,793 |


## 5. Observations

**Effet du modèle d'embedding (le facteur le plus important)**
- En moyenne sur les 15 configurations, le Recall@5 vaut 0,635 pour MiniLM, 0,856 pour E5 et 0,834 pour BGE-M3, et le MRR 0,549, 0,823 et 0,802.
- L'écart MiniLM → modèles multilingues est d'environ **+0,2 de Recall et +0,27 de MRR**, quelle que soit la technique de chunking. C'est cohérent avec le test A/B/C de l'Exercice 3 : MiniLM est entraîné surtout sur de l'anglais.
- E5 et BGE-M3 sont proches (écart d'environ 0,02 en moyenne), et l'un ou l'autre domine selon la configuration.

**Effet de la technique de chunking (plus faible)**
- En moyenne sur les 3 modèles et toutes les tailles, le Recall@5 vaut 0,759 pour les caractères, 0,765 pour les mots, 0,774 pour les phrases et **0,810 pour les paragraphes**.
- Le découpage par paragraphes est le meilleur avec les modèles multilingues (P2 + E5 = 0,975). Avec MiniLM, il n'est pas meilleur que les autres : 24 % des chunks P2 sont tronqués à 256 tokens (voir `analyse_chunking.md`).

**Effet de la taille**
- Dans chaque technique, la configuration **la plus grande** (C4, W4, S4) donne souvent le meilleur Recall.
- Attention : avec K fixé à 5, des chunks plus grands donnent plus de texte au total (5 × 1 000 caractères contre 5 × 200). Comparer des tailles différentes avec le même K n'est donc pas une comparaison « à quantité de contexte égale ». Pour un LLM, des chunks plus longs signifient plus de bruit dans le prompt.

**Par catégorie de questions** (`eval_par_question.csv`)
- Définitions et informations précises : presque toujours retrouvées par E5 et BGE-M3 (Recall de 1,0 sur la plupart des configurations).
- **Questions multi-documents** : la catégorie la plus difficile (Recall de 0,33 à 0,90). Le Top-5 se remplit souvent de chunks du document le plus proche de la question, au détriment du 2e document.
- Questions qui échouent souvent alors que le **bon document est en 1re position** :
  - Q08 (sécurité d'accès au DMP) : seule E11 trouve le passage ;
  - Q07 (procédure HDS) ;
  - Q12 (lancement du quantified self).

  La recherche trouve le bon **document**, mais pas le **passage** qui contient la réponse. C'est précisément ce qu'une évaluation au niveau du passage permet de détecter.

**Precision@5**
Elle reste entre 0,17 et 0,30. La plupart des questions n'ont qu'une référence, contenue dans 1 ou 2 chunks : la Precision@5 est donc plafonnée par construction (voir `protocole.md` §5). Elle varie surtout avec le modèle, de la même façon que le Recall.

## 6. Limites de l'évaluation

- **20 questions seulement** : pour une question à une référence, un échec fait perdre 0,05 de Recall moyen. Des écarts inférieurs à environ 0,05 à 0,1 entre deux configurations ne sont pas significatifs. Seul l'écart MiniLM / modèles multilingues est net et constant.
- **Annotation par une seule personne**, avec une phrase de référence par information : un chunk peut contenir une information utile sans être compté pertinent, par exemple une reformulation ailleurs dans le document.
- **Seuil de 50 %** arbitraire : un seuil plus strict pénaliserait les petits chunks (C1, W1), un seuil plus faible favoriserait les chunks qui ne contiennent qu'un fragment de la phrase.
