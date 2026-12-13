# Exercice 8 : génération de réponses avec un LLM

## 1. Dispositif

| Élément | Choix |
|---|---|
| LLM | `qwen2.5:3b` (Qwen 2.5, 3 milliards de paramètres, quantifié Q4), exécuté localement avec **Ollama** sur le GPU (RTX 3050 Ti, 4 Go) |
| Paramètres | température 0, graine 42, contexte 4096 tokens, 300 tokens générés au maximum : réponses reproductibles |
| Recherche | Top-3 de la configuration **E11** (Paragraphes P2 + Multilingual-E5), la meilleure de l'étape 7 |
| Questions | les 20 questions de référence de l'étape 5 |
| Code | [src/generation.py](../src/generation.py) |

Pourquoi un modèle de 3 milliards de paramètres : avec 4 Go de mémoire GPU, un modèle de 7 milliards ne tient pas entièrement sur la carte et devient très lent. `qwen2.5:3b` occupe 2,2 Go, tourne à 100 % sur le GPU (environ 40 tokens/s) et gère bien le français.

### Prompt

Le prompt système impose quatre règles :

```
Tu es un assistant qui répond à des questions sur la santé numérique.
Règles :
1. Réponds UNIQUEMENT à partir des extraits fournis, jamais avec tes connaissances.
2. Après chaque information, indique l'extrait utilisé entre crochets, par exemple [1] ou [2].
3. Si les extraits ne contiennent pas la réponse, réponds exactement :
   « Je ne trouve pas la réponse dans les documents fournis. »
4. Réponds en français, en 1 à 4 phrases, sans introduction ni conclusion.
```

Le message utilisateur contient les 3 chunks numérotés, chacun précédé de sa source (document et section), puis la question :

```
Extraits :

[1] Source : 13_robot_medical — section : Robots Médicaux
<texte du chunk>

[2] Source : ...

Question : Quel a été le premier robot chirurgical et quand a-t-il été utilisé pour la première fois ?
Réponse :
```

### Deux témoins

Pour isoler l'apport de la recherche, le même LLM répond aussi dans deux autres conditions, avec les mêmes paramètres :

- **rag_E10** : Top-3 de la configuration P2 + MiniLM, la plus faible en paragraphes (Recall@5 = 0,633).
- **sans_contexte** : le LLM seul, sans aucun document.

Au total : 20 questions × 3 modes = 60 réponses, toutes dans [generation_exemples.md](generation_exemples.md), avec les chunks utilisés.

## 2. Méthode d'évaluation

**Jugement manuel.** Chaque réponse a été lue et vérifiée dans le texte des chunks fournis. Le jugement complet, avec une note pour chaque cas non trivial, est dans [data/jugement_generation.json](../data/jugement_generation.json).

| Critère | Définition | Équivalent RAGAS |
|---|---|---|
| Correction | 1 = réponse conforme à la réponse attendue ; 0,5 = partielle (élément clé manquant ou vague) ; 0 = fausse, hors sujet ou refus | *answer correctness* |
| Fidélité | 1 = toutes les affirmations s'appuient sur les chunks fournis ; 0 sinon | *faithfulness* |
| Hallucination | 1 = au moins une information fausse ou inventée | |
| Concision | 1 = réponse directe, sans digression | |

**Mesures automatiques**, calculées par le script :

- **contexte_pertinent** : au moins un des 3 chunks contient un passage de référence (définition de l'étape 6). C'est l'équivalent du *context recall* de RAGAS.
- **citation_valide** : la réponse cite au moins une source, et toutes ses citations sont dans [1..3].
- **citation_pertinente** : part des chunks cités qui contiennent un passage de référence.
- **similarite_ref** : cosinus E5 entre la réponse et la réponse attendue (*answer similarity*).
- **support_lexical** : part des mots pleins de la réponse présents dans le contexte.
- **nombres hors contexte** : nombres de la réponse absents du contexte, un indice d'hallucination.

## 3. Résultats

Moyennes sur les 20 questions ([generation_synthese.csv](generation_synthese.csv)) :

| Mesure | RAG E11 (P2 + E5) | RAG E10 (P2 + MiniLM) | Sans contexte |
|---|---:|---:|---:|
| Contexte pertinent (Top-3) | 0,95 | 0,65 | — |
| **Correction** (manuelle) | **0,90** | 0,65 | 0,30 |
| **Fidélité** (manuelle) | 0,85 | 0,85 | — |
| **Hallucinations** | **2 / 20** | 3 / 20 | 7 / 20 |
| Concision | 0,95 | 0,95 | 1,00 |
| Refus « je ne trouve pas » | 0 | 1 | 0 |
| Citation valide | 0,55 | 0,55 | — |
| Citation pertinente | 1,00 | 0,64 | — |
| Support lexical | 0,89 | 0,82 | — |
| Similarité à la réponse attendue (E5) | 0,918 | 0,896 | 0,889 |
| Longueur moyenne (mots) | 41 | 38 | 34 |
| Temps de génération moyen | 4,4 s | 3,8 s | 3,3 s |

Correction par catégorie de question :

| Mode | Définition | Mécanisme | Information précise | Multi-documents |
|---|---:|---:|---:|---:|
| RAG E11 | 1,0 | 0,7 | 1,0 | 0,9 |
| RAG E10 | 0,9 | 0,4 | 0,6 | 0,7 |
| Sans contexte | 0,8 | 0,2 | 0,0 | 0,2 |

Correction selon que la recherche a trouvé un passage pertinent ou non :

| Mode | Contexte pertinent | Contexte non pertinent |
|---|---:|---:|
| RAG E11 | 0,95 (19 questions) | 0,00 (1 question) |
| RAG E10 | 0,88 (13 questions) | 0,21 (7 questions) |

## 4. Analyse

### 4.1 Correction : la qualité de la réponse suit celle de la recherche

Le même LLM passe de 0,30 de correction sans contexte à 0,65 avec la recherche MiniLM, puis à 0,90 avec la recherche E5. La différence entre E10 et E11 vient **uniquement** de la recherche : même LLM, même prompt, mêmes paramètres.

Le tableau par pertinence du contexte le montre directement. Quand un passage de référence figure dans le Top-3, le LLM répond correctement dans 88 à 95 % des cas. Quand il manque, la correction tombe à 0 à 21 %. **Le LLM ne compense pas une mauvaise recherche** : la qualité du RAG est plafonnée par le retrieval, ce qui justifie l'importance donnée aux étapes 2 à 7.

Les questions d'**information précise** sont les plus révélatrices. Sans contexte, le LLM n'en réussit aucune : il ignore qu'Atos héberge Mon espace santé, invente une durée de 5 ans pour le certificat HDS, et ne connaît pas le choix de Scaleway en 2026, postérieur à ses données d'entraînement. Avec E11, il les réussit toutes. C'est exactement l'apport attendu du RAG : des faits précis, récents ou spécialisés que le modèle ne connaît pas.

Les questions de **mécanisme** restent les plus difficiles (0,7 avec E11). Leur réponse est souvent répartie sur plusieurs phrases, ou absente du Top-3 (Q07).

### 4.2 Hallucinations : le contexte les réduit sans les supprimer

Sans contexte, 7 réponses sur 20 contiennent une information inventée, souvent avec assurance :

- Q14 : « Le premier robot chirurgical a été utilisé en **1985** lors d'une opération de débridage de la moelle épinière ». Réponse correcte : l'Arthrobot, 1983, utilisé à Vancouver en 1984.
- Q13 : « Le certificat HDS (**Histoire de Santé**) est délivré pour une durée de **5 ans** ». Réponse correcte : Hébergeur de Données de Santé, 3 ans.
- Q19 : DMP développé en « Données Médicales Personnelles ».

Avec E11, il reste 2 hallucinations. Toutes viennent d'une **mauvaise lecture du contexte** plutôt que d'une invention pure :

- **Q07** : aucun chunk ne décrit la procédure de certification. Au lieu de refuser comme le demande la règle 3, le modèle assemble des faits voisins et les déforme : « la certification se déroule en trois ans ».
- **Q09** : contresens sur le sujet de la phrase. Le contexte dit qu'« un courrier annonce la création » ; le modèle écrit que l'usager s'oppose « en envoyant un courrier ».

Avec E10, le cas typique est Q14. Le chunk dit que le Da Vinci fut « l'un des plus grands avancements » des années 1990, et le modèle en fait **le premier** robot chirurgical. C'est une hallucination *ancrée dans le contexte* : plausible, appuyée sur un vrai passage, donc difficile à détecter sans vérifier la source.

### 4.3 Fidélité et refus

La fidélité est de 0,85 dans les deux modes RAG : le modèle s'appuie bien sur les extraits dans la grande majorité des cas. Le support lexical élevé (0,82 à 0,89) le confirme, et aucun nombre de réponse n'est absent du contexte.

Le point faible est le **refus**. Sur les 8 réponses où le Top-3 ne contenait pas la réponse (1 avec E11, 7 avec E10), le modèle n'a refusé qu'une fois (E10, Q08). Les 7 autres fois, il a produit une réponse : fidèle mais hors sujet (E10, Q07), partielle, ou fausse (Q12, Q14). Un modèle de 3 milliards de paramètres suit mal la consigne « si les extraits ne contiennent pas la réponse ». Il préfère répondre avec ce qu'il a.

### 4.4 Citations

Le modèle ne cite une source que dans **55 %** des réponses, malgré la règle 2. Quand il cite, c'est juste avec E11 : 100 % des chunks cités contiennent un passage de référence. Avec E10, ce taux tombe à 64 %, car il cite parfois un chunk non pertinent. Pour un usage réel, il faudrait afficher systématiquement les sources récupérées sous la réponse plutôt que compter sur le modèle pour les citer.

### 4.5 Concision et temps

Les réponses sont courtes (34 à 41 mots en moyenne) et presque toutes directes ; la règle des 1 à 4 phrases est respectée. Deux réponses sont digressives : E11 Q07, qui énumère des faits hors sujet, et E10 Q04, qui cite Apple et des hôpitaux.

Le contexte allonge un peu la génération : 4,4 s contre 3,3 s, car le modèle doit lire environ 700 tokens de prompt, contre 64 sans contexte. La recherche elle-même (18 ms) est négligeable devant la génération.

### 4.6 Limites des mesures automatiques

La **similarité E5 à la réponse attendue** ne discrimine presque pas les modes : 0,918, 0,896 et 0,889, alors que la correction manuelle va de 0,90 à 0,30. Comme vu à l'étape 3, E5 donne des cosinus élevés à toute paire de phrases du même domaine. Une réponse fausse mais sur le bon sujet (« 5 ans » au lieu de « 3 ans ») obtient presque le même score qu'une réponse juste. C'est pour cette raison que la correction et la fidélité ont été jugées à la main.

Avec plus de questions, on pourrait automatiser ce jugement avec RAGAS, qui fait juger fidélité et correction par un LLM plus grand. Un modèle de 3 milliards de paramètres serait un juge trop peu fiable.

## 5. Conclusion

- **Le RAG transforme le LLM** : de 0,30 à 0,90 de correction, et de 7 à 2 hallucinations sur 20 questions. Le gain est maximal sur les faits précis que le modèle ne connaît pas.
- **La recherche est le facteur limitant** : à LLM identique, passer de MiniLM à E5 fait gagner 0,25 de correction. Un passage pertinent dans le Top-3 est presque une condition nécessaire à une bonne réponse.
- **Les erreurs restantes viennent du petit LLM** : il refuse rarement quand le contexte ne contient pas la réponse, lit parfois le contexte de travers, et oublie souvent de citer ses sources. Un modèle plus grand, ou un affichage systématique des sources, corrigerait la plupart de ces défauts.

**Limite** : 20 questions et un seul évaluateur. Les écarts de quelques points entre E10 et E11 sur la fidélité ou la concision ne sont pas significatifs. Les écarts de correction (0,90 / 0,65 / 0,30) et d'hallucinations sont, eux, nets et cohérents question par question.
