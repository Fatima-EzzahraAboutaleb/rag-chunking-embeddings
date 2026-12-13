# Exercice 5 : protocole expérimental

Fichiers : `data/questions.json` (questions et références), `src/questions.py` (validation),
`results/questions.csv`, `src/indexing.py` (matrice `EXPERIMENTS`).

## 1. Matrice des expériences (7.1)

Une configuration par technique de chunking (voir `analyse_chunking.md`, §6) × 3 modèles d'embedding :

| ID | Chunking | Config | Embedding |
|---|---|---|---|
| E01 | Character-based | C3 (500 car., overlap 100) | MiniLM |
| E02 | Character-based | C3 | Multilingual-E5 |
| E03 | Character-based | C3 | BGE-M3 |
| E04 | Word-based | W3 (100 mots, overlap 20) | MiniLM |
| E05 | Word-based | W3 | Multilingual-E5 |
| E06 | Word-based | W3 | BGE-M3 |
| E07 | Sentence-based | S3 (5 phrases, overlap 1) | MiniLM |
| E08 | Sentence-based | S3 | Multilingual-E5 |
| E09 | Sentence-based | S3 | BGE-M3 |
| E10 | Paragraph-based | P2 (≤ 1000 car.) | MiniLM |
| E11 | Paragraph-based | P2 | Multilingual-E5 |
| E12 | Paragraph-based | P2 | BGE-M3 |

En complément, les 15 configurations de chunking (C1 à P3) seront évaluées avec les 3 modèles, pour étudier l'effet de la taille et du chevauchement à l'intérieur de chaque technique.

## 2. Règles de contrôle (7.2)

| Règle | Mise en œuvre |
|---|---|
| Même corpus | 17 fichiers figés dans `data/corpus/` (révisions Wikipédia listées dans `sources.csv`), même nettoyage pour toutes les configurations |
| Même ensemble de questions | `data/questions.json`, utilisé tel quel par toutes les configurations |
| Même K | K = 5 pour toutes les comparaisons principales (K = 3 pour la génération, Exercice 8) |
| Mêmes paramètres de recherche | `IndexFlatIP` (recherche exacte) sur vecteurs normalisés pour les 12 index ; même batch et même précision (fp16) pour l'encodage |
| Comparer les chunkings à embedding fixé | tableau 9.1 : 4 techniques avec MiniLM (puis avec les 2 autres modèles) |
| Comparer les embeddings à chunking fixé | tableau 9.2 : 3 modèles avec la meilleure technique |
| Même traitement requête / passages | même modèle pour l'index et la question ; préfixes E5 `passage:` / `query:` appliqués automatiquement |

## 3. Jeu de questions de référence (7.3)

20 questions, 5 par catégorie, réparties sur 15 des 17 documents :

| ID | Cat. | Question | Docs |
|---|---|---|---|
| Q01 | Définition | Qu'est-ce que la télémédecine ? | D02 |
| Q02 | Définition | Que désigne le terme mHealth ? | D11 |
| Q03 | Définition | Qu'est-ce que le quantified self ? | D12 |
| Q04 | Définition | Qu'est-ce que FHIR ? | D16 |
| Q05 | Définition | Qu'est-ce qu'un robot médical ? | D13 |
| Q06 | Mécanisme | Comment fonctionne l'imagerie par résonance magnétique ? | D14 |
| Q07 | Mécanisme | Comment se déroule la procédure de certification d'un hébergeur de données de santé ? | D08 (2 réf.) |
| Q08 | Mécanisme | Comment l'accès du patient à son dossier médical partagé est-il sécurisé ? | D03 |
| Q09 | Mécanisme | Comment un compte Mon espace santé est-il créé et comment peut-on s'y opposer ? | D04 (2 réf.) |
| Q10 | Mécanisme | En quoi consiste la télésurveillance médicale ? | D02 |
| Q11 | Info. précise | Quelle société héberge les données de Mon espace santé ? | D04 |
| Q12 | Info. précise | Quand et par qui le mouvement quantified self a-t-il été lancé ? | D12 |
| Q13 | Info. précise | Pour combien de temps le certificat HDS est-il délivré ? | D08 |
| Q14 | Info. précise | Quel a été le premier robot chirurgical et quand a-t-il été utilisé pour la première fois ? | D13 |
| Q15 | Info. précise | Quelle entreprise a été sélectionnée en 2026 pour héberger la Plateforme des données de santé à la place de Microsoft Azure ? | D07 |
| Q16 | Multi-docs | Quel est le lien entre le dossier médical partagé et Mon espace santé ? | D03, D04, D05 |
| Q17 | Multi-docs | Quel est le lien entre HL7 et FHIR ? | D16, D17 |
| Q18 | Multi-docs | Pourquoi l'hébergement des données de santé françaises par Microsoft pose-t-il un problème de souveraineté ? | D06, D07 |
| Q19 | Multi-docs | Quelles cartes à puce sécurisent l'accès au DMP, et à quoi sert la carte Vitale ? | D03, D09 |
| Q20 | Multi-docs | Quelles sont les composantes de l'e-santé et comment la télémédecine et la santé mobile s'y rattachent-elles ? | D01, D02, D11 |

Au total : 29 références (informations nécessaires) et 35 passages localisés.

**Choix de conception**
- Les questions sont **formulées différemment du texte source** : par exemple « Que désigne le terme mHealth ? » pour un texte qui dit « La mHealth (également appelée m-health…) est l'abréviation… ». La recherche doit donc être sémantique et pas seulement lexicale.
- Certaines questions utilisent un **sigle** (FHIR, HDS, DMP) alors que le texte utilise parfois la forme longue, et inversement.
- Les questions « information précise » portent sur un **détail** (un nom, une date, une durée) noyé dans un paragraphe sur un autre sujet. C'est là que la taille des chunks devrait le plus compter.
- Les documents D10 (*IA dans la santé*, le plus long du corpus) et D15 (*Médecine personnalisée*) ne sont la référence d'aucune question. Ils jouent le rôle de **distracteurs** : beaucoup de vocabulaire « santé et données » sans être la bonne source.

## 4. Annotations de référence

Pour chaque question, on identifie **à l'avance** les passages qui contiennent l'information :

```json
{"id": "Q17", "categorie": "multi_documents",
 "question": "Quel est le lien entre HL7 et FHIR ?",
 "references": [
   {"source": "17_health_level_7.txt", "evidence": ["Health Level 7 (HL7) est une organisation qui définit ..."]},
   {"source": "16_fast_healthcare_interoperability_resources.txt",
    "evidence": ["Le standard a été développé par Health Level Seven International (HL7), ...",
                 "FHIR a été construit sur les modèles précédents de format de données standards issu du HL7, ..."]}]}
```

- **Une référence = une information nécessaire.** Q17 en a deux : « HL7 est une organisation de standards » et « FHIR est développé par HL7 ».
- **Variantes** : si l'information figure à deux endroits équivalents, la référence liste les deux phrases, et en retrouver une seule suffit. Exemples : les deux définitions de la télémédecine (Q01), les deux listes des composantes de l'e-santé (Q20).
- **Localisation indépendante du découpage** : `src/questions.py` retrouve chaque phrase dans le texte du document et la convertit en zone `[start, end)` (en caractères). Le script vérifie que chaque phrase est trouvée **exactement une fois**. Ces zones ne dépendent d'aucun chunking, ce qui répond au point de vigilance de l'Exercice 6.

## 5. Règle de pertinence (utilisée à l'Exercice 6)

Un chunk récupéré est jugé **pertinent pour une référence** s'il couvre **au moins 50 % des caractères** de l'une de ses zones (variantes). Le seuil de 50 % accepte un chunk qui coupe la phrase de référence (fréquent avec C3 et W3), à condition qu'il en contienne la majeure partie.

- **Precision@5** = (nombre de chunks du Top-5 pertinents pour au moins une référence) / 5
- **Recall@5** = (nombre de références couvertes par au moins un chunk du Top-5) / (nombre de références de la question)
- **Reciprocal Rank** = 1 / rang du premier chunk pertinent (0 si aucun dans le Top-5) ; MRR = moyenne sur les 20 questions.

**Révision** : après la 1re évaluation, les références de Q07 (2e référence : délai de trois mois) et Q19 (variante : « justifier les droits ») ont été complétées pour correspondre aux réponses attendues ; voir `analyse_evaluation.md` §1.

**Limite connue** : pour une question à une seule référence, au mieux 1 ou 2 chunks du Top-5 peuvent être pertinents (2 si l'overlap duplique la phrase). La Precision@5 est donc **plafonnée** (environ 0,2 à 0,4) : c'est normal, et c'est la même pour toutes les configurations. Le Recall@5 et le MRR seront les indicateurs les plus parlants.
